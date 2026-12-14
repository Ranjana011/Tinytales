"""
Shared local LLM client used by every generative module in the pipeline
(except the custom Character Name Generator, which is our own trained model).

This replaces the Gemini API client entirely: no network call, no API key.
A small open-source instruction-tuned model is downloaded once from
Hugging Face (cached locally afterward) and run directly on your machine
with the `transformers` library.

All 14 modules still call through this ONE wrapper, via the same
generate() / generate_json() interface as before, so no module code
needed to change.
"""

import os
import re
import json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Small enough to run on a CPU-only laptop; override with a bigger model
# via HF_MODEL if you have a GPU (see README for suggestions).
DEFAULT_MODEL = os.environ.get("HF_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")


def _pick_device():
    if os.environ.get("HF_DEVICE"):
        return os.environ["HF_DEVICE"]
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


class LocalLLMClient:
    """
    Loads the model once (this is the slow part — can take from a few
    seconds up to a couple of minutes on first run while the weights
    download and cache under ~/.cache/huggingface).
    """

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.device = _pick_device()
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float32 if self.device == "cpu" else "auto",
        ).to(self.device)
        self.model.eval()

    def _run(self, system: str, user: str, max_tokens: int, temperature: float) -> str:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        prompt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                do_sample=temperature > 0,
                temperature=max(temperature, 0.01),
                top_p=0.9,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        # Only decode the newly generated tokens, not the echoed prompt.
        new_tokens = output_ids[0][inputs["input_ids"].shape[1]:]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

    def generate(self, system: str, user: str, max_tokens: int = 1024,
                 temperature: float = 0.9) -> str:
        """Plain text generation — used by Story Writer, Poem Writer, etc."""
        return self._run(system, user, max_tokens, temperature)

    def generate_json(self, system: str, user: str, max_tokens: int = 1024,
                       temperature: float = 0.5) -> dict:
        """
        Structured generation — used by Story Quiz, Interactive Story, etc.
        Small local models are less reliable than large hosted ones at
        producing clean JSON, so this extracts the first balanced {...}
        block from the output rather than assuming the whole response
        is valid JSON.
        """
        json_system = (
            system
            + "\n\nRespond with ONLY a single valid JSON object. No markdown "
              "fences, no preamble, no explanation, no text after the JSON."
        )
        raw = self._run(json_system, user, max_tokens, temperature)
        candidate = self._extract_json_block(raw)
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            repaired = self._repair_json(candidate)
            try:
                return json.loads(repaired)
            except json.JSONDecodeError as e:
                raise ValueError(
                    f"Local model did not return valid JSON: {e}\nRaw output:\n{raw}"
                )

    @staticmethod
    def _extract_json_block(text: str) -> str:
        """Find the first balanced {...} substring in the text."""
        start = text.find("{")
        if start == -1:
            return text
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        return text[start:]  # unbalanced — let json.loads raise a clear error

    @staticmethod
    def _repair_json(text: str) -> str:
        """Fix the most common small-model JSON mistakes."""
        text = re.sub(r",\s*([}\]])", r"\1", text)  # trailing commas
        text = text.replace("'", '"')  # single -> double quotes
        return text
