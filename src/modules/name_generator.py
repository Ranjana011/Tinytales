"""Module 6 (partial) — Character Name Generator

Unlike every other module in TinyTales, this one is NOT calling a
pretrained model. It's a char-level LSTM we trained ourselves from
scratch on a list of names (see train_name_generator.py). It supplies
just the character's NAME; the personality/description text is still
written by the general local LLM in character_creator.py.
"""

import os
import json
import hashlib
import torch

from src.name_model.model import NameLSTM, CharVocab

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models")
CHECKPOINT_PATH = os.path.join(MODEL_DIR, "name_generator.pt")
VOCAB_PATH = os.path.join(MODEL_DIR, "name_vocab.json")


class NameGenerator:
    def __init__(self):
        if not os.path.exists(CHECKPOINT_PATH) or not os.path.exists(VOCAB_PATH):
            raise FileNotFoundError(
                "Custom name-generator model not found. Run "
                "`python train_name_generator.py` from the project root first."
            )
        with open(VOCAB_PATH, encoding="utf-8") as f:
            self.vocab = CharVocab.from_dict(json.load(f))
        self.model = NameLSTM(vocab_size=self.vocab.size)
        self.model.load_state_dict(torch.load(CHECKPOINT_PATH, map_location="cpu"))
        self.model.eval()

    def generate(self, seed_text: str = "", temperature: float = 0.85) -> str:
        """
        Generate one invented name. `seed_text` (e.g. the story topic) is
        used to deterministically pick a starting letter, so the same topic
        tends to produce a thematically-anchored but still varied name.
        """
        start_char = None
        if seed_text:
            digit = int(hashlib.md5(seed_text.encode()).hexdigest(), 16)
            letters = [c for c in self.vocab.chars if c.isalpha()]
            if letters:
                start_char = letters[digit % len(letters)]
        return self.model.sample(self.vocab, temperature=temperature, start_char=start_char)
