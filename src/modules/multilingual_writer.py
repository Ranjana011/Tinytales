"""Module 8 — Multilingual Writer

Translation via Meta's NLLB-200 (distilled), run fully locally.
Also used for word/phrase-level "click to translate" lookups.
"""

import os
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

MODEL_NAME = os.environ.get("NLLB_MODEL", "facebook/nllb-200-distilled-600M")

LANGUAGE_CODES = {
    "english": "eng_Latn",
    "tamil": "tam_Taml",
    "hindi": "hin_Deva",
    "spanish": "spa_Latn",
    "french": "fra_Latn",
}


class MultilingualWriter:
    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
        self.model.eval()

    def _translate_chunk(self, text: str, target_code: str, max_new_tokens: int = 400) -> str:
        inputs = self.tokenizer(text, return_tensors="pt")
        forced_bos_token_id = self.tokenizer.convert_tokens_to_ids(target_code)
        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs, forced_bos_token_id=forced_bos_token_id, max_new_tokens=max_new_tokens
            )
        return self.tokenizer.decode(output_ids[0], skip_special_tokens=True)

    def translate(self, text: str, target_language: str) -> str:
        target_code = LANGUAGE_CODES.get(target_language.lower())
        if not target_code:
            raise ValueError(
                f"Unsupported language '{target_language}'. Supported: {', '.join(LANGUAGE_CODES)}"
            )
        paragraphs = [p for p in text.split("\n") if p.strip()]
        return "\n".join(self._translate_chunk(p, target_code) for p in paragraphs)

    def translate_word(self, word: str, target_language: str) -> str:
        """Single word/phrase lookup, used by the click-to-translate feature."""
        target_code = LANGUAGE_CODES.get(target_language.lower())
        if not target_code:
            raise ValueError(
                f"Unsupported language '{target_language}'. Supported: {', '.join(LANGUAGE_CODES)}"
            )
        return self._translate_chunk(word.strip(), target_code, max_new_tokens=20)