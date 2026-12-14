"""
Train TinyTales' custom Character Name Generator.

This is the one model in the project trained from scratch (a char-level
LSTM), rather than a pretrained model used off the shelf. Run this once
to produce the checkpoint used by src/modules/name_generator.py:

    python train_name_generator.py

Training data: data/names.txt (one name per line). Takes well under a
minute on a CPU for ~5,000 names.
"""

import os
import json
import random
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

from src.name_model.model import NameLSTM, CharVocab, START, END

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "names.txt")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
CHECKPOINT_PATH = os.path.join(MODEL_DIR, "name_generator.pt")
VOCAB_PATH = os.path.join(MODEL_DIR, "name_vocab.json")

SEQ_PAD_IDX = 0  # index of START token doubles as pad for simplicity here


class NameDataset(Dataset):
    def __init__(self, names, vocab: CharVocab, max_len):
        self.samples = []
        for name in names:
            seq = [vocab.char_to_idx[START]] + vocab.encode(name) + [vocab.char_to_idx[END]]
            seq = seq[: max_len + 1]
            pad_len = (max_len + 1) - len(seq)
            seq = seq + [vocab.char_to_idx[END]] * pad_len
            self.samples.append(seq)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, i):
        seq = self.samples[i]
        x = torch.tensor(seq[:-1], dtype=torch.long)
        y = torch.tensor(seq[1:], dtype=torch.long)
        return x, y


def main(epochs=15, batch_size=64, lr=0.003, max_len=14, seed=42):
    random.seed(seed)
    torch.manual_seed(seed)

    with open(DATA_PATH, encoding="utf-8") as f:
        names = [line.strip() for line in f if line.strip()]
    random.shuffle(names)
    print(f"Loaded {len(names)} training names from {DATA_PATH}")

    vocab = CharVocab(names)
    print(f"Vocabulary size: {vocab.size} characters")

    dataset = NameDataset(names, vocab, max_len)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    model = NameLSTM(vocab_size=vocab.size)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.CrossEntropyLoss()

    model.train()
    for epoch in range(1, epochs + 1):
        total_loss = 0.0
        for x, y in loader:
            optimizer.zero_grad()
            logits, _ = model(x)
            loss = criterion(logits.reshape(-1, vocab.size), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        avg_loss = total_loss / len(loader)
        print(f"Epoch {epoch}/{epochs} — loss: {avg_loss:.4f}")

    os.makedirs(MODEL_DIR, exist_ok=True)
    torch.save(model.state_dict(), CHECKPOINT_PATH)
    with open(VOCAB_PATH, "w", encoding="utf-8") as f:
        json.dump(vocab.to_dict(), f)
    print(f"\nSaved model to {CHECKPOINT_PATH}")
    print(f"Saved vocabulary to {VOCAB_PATH}")

    print("\nSample generated names:")
    model.eval()
    for _ in range(10):
        print(" -", model.sample(vocab, temperature=0.8))


if __name__ == "__main__":
    main()
