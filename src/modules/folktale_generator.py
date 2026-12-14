"""Module 14 — Folktale Generator
Creates stories in the style of traditional/cultural folktales.
"""

SYSTEM = (
    "You write original children's stories inspired by the STYLE and "
    "STRUCTURE of traditional folktales (e.g. a wise animal, a simple "
    "village setting, a repeated refrain, a clear lesson at the end). Do not "
    "copy any specific existing copyrighted folktale — create an original "
    "tale in that spirit."
)


class FolktaleGenerator:
    def __init__(self, client):
        self.client = client

    def write(self, culture_or_theme: str, tone_instruction: str = "") -> str:
        user = (
            f"Cultural theme/region inspiration: {culture_or_theme}\n"
            f"{tone_instruction}\n\n"
            "Write an original folktale-style story (250-350 words)."
        )
        return self.client.generate(SYSTEM, user, max_tokens=500)
