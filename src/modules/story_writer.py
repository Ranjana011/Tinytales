"""Module 1 — Story Writer
Core text generation module. Combines topic + character + tone +
personalization into one children's story. Runs on the local LLM.
"""

SYSTEM = (
    "You are a gifted children's story author. You write short, imaginative, "
    "age-appropriate stories (roughly 200-350 words) with a clear beginning, "
    "middle, and end. Content must always be safe, kind, and suitable for "
    "children — no violence, fear, or mature themes."
)


class StoryWriter:
    def __init__(self, client):
        self.client = client

    def write(self, topic: str, character: dict = None,
              tone_instruction: str = "", personalization_fragment: str = "") -> str:
        char_line = ""
        if character:
            char_line = (
                f"Main character: {character.get('name')} — "
                f"{character.get('description', '')} "
                f"({character.get('personality', '')})\n"
            )
        user = (
            f"Topic: {topic}\n"
            f"{char_line}"
            f"{tone_instruction}\n"
            f"{personalization_fragment}\n\n"
            "Write the full story now."
        )
        return self.client.generate(SYSTEM, user, max_tokens=500)
