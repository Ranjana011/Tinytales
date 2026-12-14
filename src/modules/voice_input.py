"""Module 9 — Voice Input

Speech-to-text using OpenAI's Whisper model, run fully locally via
`transformers` (not the OpenAI API — the model weights are downloaded once
and cached, then run on your machine with no network calls).

whisper-tiny is used by default (~150MB) for speed on CPU-only machines;
override with WHISPER_MODEL for a larger/more accurate checkpoint.
"""

import os
from transformers import pipeline

MODEL_NAME = os.environ.get("WHISPER_MODEL", "openai/whisper-tiny")


class VoiceInput:
    def __init__(self):
        self.asr = pipeline("automatic-speech-recognition", model=MODEL_NAME)

    def from_audio_file(self, filepath: str) -> str:
        result = self.asr(filepath)
        return result.get("text", "").strip()

    def from_microphone(self, duration_seconds: int = 5, sample_rate: int = 16000) -> str:
        """Records from the default microphone using `sounddevice`."""
        import sounddevice as sd
        import numpy as np

        recording = sd.rec(
            int(duration_seconds * sample_rate), samplerate=sample_rate,
            channels=1, dtype="float32",
        )
        sd.wait()
        audio = np.squeeze(recording)
        result = self.asr({"array": audio, "sampling_rate": sample_rate})
        return result.get("text", "").strip()
