"""Module 13 — Educational Stories
Weaves a factual educational nugget related to the story's topic into a
short teachable explanation for the child.
"""

SYSTEM = (
    "You are a friendly children's educator. Given a story topic and a "
    "subject area, give ONE short, fascinating, age-appropriate fact or "
    "explanation (3-5 sentences) that teaches the child something real and "
    "true related to the story."
)


class EducationalStories:
    def __init__(self, client):
        self.client = client

    def explain(self, story_topic: str, subject: str = "science") -> str:
        user = (
            f"Story topic: {story_topic}\n"
            f"Subject area: {subject}\n\n"
            "Give the educational explanation now."
        )
        return self.client.generate(SYSTEM, user, max_tokens=150, temperature=0.5)
