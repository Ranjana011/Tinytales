"""
TinyTales — Melody Generator (for Poem/Song "sing it" mode)

This is NOT AI singing synthesis (see project notes on why that's out of
scope for a local, CPU-friendly, multilingual project). Instead, it
synthesizes a simple background melody with plain sine waves — a
rule-based, deterministic signal-generation technique, not a model —
and TinyTales' Storyteller module layers the spoken lyrics over it.

No new dependencies: only numpy, already required by torch/transformers.
"""

import numpy as np

# A pentatonic scale (in Hz) — no "wrong notes" possible, so any random
# walk through it still sounds pleasant, which is why lullaby/kids' music
# boxes commonly use pentatonic scales.
PENTATONIC_HZ = [261.63, 293.66, 329.63, 392.00, 440.00]  # C4 D4 E4 G4 A4

# A simple repeating motif (indices into PENTATONIC_HZ) — gives the
# background a gentle, cyclical, lullaby-like feel rather than random notes.
MOTIF = [0, 1, 2, 1, 3, 2, 4, 3, 2, 1, 0, 0]

NOTE_DURATION_SEC = 0.45


def _note_wave(freq: float, duration: float, sample_rate: int) -> np.ndarray:
    """One note as a sine wave with a soft attack/decay envelope (avoids clicks)."""
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    wave = np.sin(2 * np.pi * freq * t)
    envelope = np.ones_like(wave)
    fade_len = int(sample_rate * 0.05)
    if fade_len > 0 and fade_len * 2 < len(wave):
        envelope[:fade_len] = np.linspace(0, 1, fade_len)
        envelope[-fade_len:] = np.linspace(1, 0, fade_len)
    return wave * envelope


def generate_melody(duration_seconds: float, sample_rate: int) -> np.ndarray:
    """
    Generates a looping pentatonic melody long enough to cover
    `duration_seconds`, then trims it to exactly that length.
    """
    notes = []
    total = 0.0
    i = 0
    while total < duration_seconds:
        note_idx = MOTIF[i % len(MOTIF)]
        notes.append(_note_wave(PENTATONIC_HZ[note_idx], NOTE_DURATION_SEC, sample_rate))
        total += NOTE_DURATION_SEC
        i += 1
    melody = np.concatenate(notes)
    target_len = int(duration_seconds * sample_rate)
    return melody[:target_len]


def mix_with_speech(speech: np.ndarray, sample_rate: int, melody_volume: float = 0.12) -> np.ndarray:
    """
    Overlays a generated background melody under a speech waveform.
    Speech stays at full volume (intelligible); the melody sits quietly
    behind it, similar to how a music box plays under a lullaby reading.
    """
    duration = len(speech) / sample_rate
    melody = generate_melody(duration, sample_rate)
    if len(melody) < len(speech):
        melody = np.pad(melody, (0, len(speech) - len(melody)))
    mixed = speech + melody[: len(speech)] * melody_volume
    # Prevent clipping
    peak = np.max(np.abs(mixed))
    if peak > 1.0:
        mixed = mixed / peak
    return mixed.astype(np.float32)