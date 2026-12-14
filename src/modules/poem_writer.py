"""Module 4 — Poem Writer"""

SYSTEM = (
    "You write short, rhythmic, rhyming children's poems. Keep language "
    "simple, playful, and age-appropriate."
)


class PoemWriter:
    def __init__(self, client):
        self.client = client

    def write(self, topic: str, tone_instruction: str = "",
              personalization_fragment: str = "") -> str:
        user = (
            f"Topic: {topic}\n{tone_instruction}\n{personalization_fragment}\n\n"
            "Write a poem of 4 to 6 short rhyming stanzas."
        )
        return self.client.generate(SYSTEM, user, max_tokens=300)
