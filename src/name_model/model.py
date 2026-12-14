"""
TinyTales — Custom Name Generator Model (character-level LSTM)

This is the ONE model in TinyTales that we train ourselves from scratch,
rather than using a pretrained model. It learns the letter-by-letter
patterns of names (which letters follow which, typical lengths, common
endings) from a training list, then generates brand-new names one
character at a time.

Architecture: Embedding -> 2-layer LSTM -> Linear (next-character logits).
Small and fast enough to train on a CPU in well under a minute.
"""

import torch
import torch.nn as nn

START = "^"   # marks the start of a name during training/sampling
END = "$"     # marks the end of a name


class CharVocab:
    """Maps characters <-> integer ids, built from the training names."""

    def __init__(self, names):
        chars = sorted(set("".join(names)))
        self.chars = [START, END] + chars
        self.char_to_idx = {c: i for i, c in enumerate(self.chars)}
        self.idx_to_char = {i: c for i, c in enumerate(self.chars)}

    @property
    def size(self):
        return len(self.chars)

    def encode(self, text):
        return [self.char_to_idx[c] for c in text]

    def decode(self, indices):
        return "".join(self.idx_to_char[i] for i in indices)

    def to_dict(self):
        return {"chars": self.chars}

    @classmethod
    def from_dict(cls, d):
        vocab = cls.__new__(cls)
        vocab.chars = d["chars"]
        vocab.char_to_idx = {c: i for i, c in enumerate(vocab.chars)}
        vocab.idx_to_char = {i: c for i, c in enumerate(vocab.chars)}
        return vocab


class NameLSTM(nn.Module):
    def __init__(self, vocab_size, embed_dim=32, hidden_dim=128, num_layers=2):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, embed_dim)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, num_layers=num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, vocab_size)

    def forward(self, x, hidden=None):
        x = self.embed(x)
        out, hidden = self.lstm(x, hidden)
        logits = self.fc(out)
        return logits, hidden

    @torch.no_grad()
    def sample(self, vocab: CharVocab, max_len=12, temperature=0.8, start_char=None, device="cpu"):
        """Generate one name, one character at a time."""
        self.eval()
        idx = vocab.char_to_idx[START]
        input_seq = [idx]
        if start_char:
            input_seq.append(vocab.char_to_idx.get(start_char.capitalize(), idx))
        x = torch.tensor([input_seq], dtype=torch.long, device=device)
        hidden = None
        generated = [] if not start_char else [start_char.capitalize()]

        for _ in range(max_len):
            logits, hidden = self.forward(x, hidden)
            next_logits = logits[0, -1] / temperature
            probs = torch.softmax(next_logits, dim=-1)
            next_idx = torch.multinomial(probs, 1).item()
            next_char = vocab.idx_to_char[next_idx]
            if next_char == END:
                break
            generated.append(next_char)
            x = torch.tensor([[next_idx]], dtype=torch.long, device=device)

        name = "".join(generated)
        return name if name else "Nova"
