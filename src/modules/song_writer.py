"""Module 5 — Song / Lullaby Writer"""

SYSTEM = (
    "You write simple, singable children's songs and lullabies with a "
    "repeating chorus and gentle, easy-to-remember lyrics."
)


class SongWriter:
    def __init__(self, client):
        self.client = client

    def write(self, topic: str, style: str = "lullaby",
              personalization_fragment: str = "") -> str:
        user = (
            f"Topic: {topic}\n"
            f"Style: {style} (e.g. lullaby, playful sing-along, counting song)\n"
            f"{personalization_fragment}\n\n"
            "Write the lyrics with a labeled [Verse] / [Chorus] structure."
        )
        return self.client.generate(SYSTEM, user, max_tokens=300)
