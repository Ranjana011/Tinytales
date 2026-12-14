"""Module 2 — Storyteller

Text-to-speech using Meta's MMS-TTS models, run fully locally via
`transformers`. Each language uses its own small (~100-150MB) checkpoint,
downloaded once and cached.

Also provides `sing()` for Poem/Song "sing it" mode: the same spoken
narration, layered over a rule-based background melody
(src/modules/melody_generator.py) built from plain sine waves.
"""

import torch
import scipy.io.wavfile
from transformers import VitsModel, AutoTokenizer

from src.modules.melody_generator import mix_with_speech

LANGUAGE_MODELS = {
    "english": "facebook/mms-tts-eng",
    "tamil": "facebook/mms-tts-tam",
    "hindi": "facebook/mms-tts-hin",
    "spanish": "facebook/mms-tts-spa",
    "french": "facebook/mms-tts-fra",
}


class Storyteller:
    def __init__(self):
        self._cache = {}

    def _load(self, language: str):
        language = language.lower()
        if language not in self._cache:
            model_name = LANGUAGE_MODELS.get(language, LANGUAGE_MODELS["english"])
            model = VitsModel.from_pretrained(model_name)
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model.eval()
            self._cache[language] = (model, tokenizer)
        return self._cache[language]

    def _synthesize_speech(self, text: str, language: str):
        """Returns (waveform, sample_rate) without writing to disk."""
        model, tokenizer = self._load(language)
        inputs = tokenizer(text, return_tensors="pt")
        with torch.no_grad():
            output = model(**inputs).waveform
        waveform = output.squeeze().cpu().numpy()
        return waveform, model.config.sampling_rate

    def narrate(self, text: str, language: str = "english",
                output_path: str = "story_audio.wav") -> str:
        """Plain spoken narration, used for the Full Story Journey."""
        waveform, sample_rate = self._synthesize_speech(text, language)
        scipy.io.wavfile.write(output_path, rate=sample_rate, data=waveform)
        return output_path

    def sing(self, text: str, language: str = "english",
             output_path: str = "song_audio.wav", melody_volume: float = 0.12) -> str:
        """Spoken lyrics layered over a generated background melody."""
        waveform, sample_rate = self._synthesize_speech(text, language)
        mixed = mix_with_speech(waveform, sample_rate, melody_volume=melody_volume)
        scipy.io.wavfile.write(output_path, rate=sample_rate, data=mixed)
        return output_path