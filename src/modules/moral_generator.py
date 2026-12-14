"""Module 7 — Moral Generator
Summarization task: reads the finished story and distills a one-sentence
moral/lesson.
"""

SYSTEM = (
    "You read children's stories and extract ONE short, clear moral or life "
    "lesson from them, in a single warm sentence a child can understand."
)


class MoralGenerator:
    def __init__(self, client):
        self.client = client

    def extract(self, story_text: str) -> str:
        user = f"Story:\n{story_text}\n\nWhat is the moral of this story?"
        return self.client.generate(SYSTEM, user, max_tokens=60, temperature=0.3)
