"""Module 11 — Emotion / Tone
Doesn't call any model. Converts a chosen tone into instruction text that
other generator modules (Story, Poem, Song, Folktale) inject into their
own prompts.
"""

TONE_GUIDES = {
    "funny": "Make it silly and funny, with playful jokes kids will giggle at.",
    "happy": "Make it cheerful, upbeat, and warm-hearted.",
    "adventure": "Make it exciting, with a sense of exploration and mild suspense "
                 "appropriate for children (nothing scary or violent).",
    "bedtime": "Make it slow, soothing, and calm, with gentle pacing suited for "
                "winding down before sleep.",
    "curious": "Make it wonder-filled, encouraging questions and discovery.",
    "brave": "Make it about courage and standing up for what's right, gently.",
}


class EmotionTone:
    @staticmethod
    def instruction(tone: str) -> str:
        tone = (tone or "happy").lower().strip()
        return TONE_GUIDES.get(
            tone,
            f"Write in a {tone} tone appropriate for young children.",
        )

    @staticmethod
    def available_tones():
        return list(TONE_GUIDES.keys())
