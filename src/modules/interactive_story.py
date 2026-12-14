"""Module 3 — Interactive Story
Conversational NLP: pauses the story at decision points and lets the child
choose what happens next, keeping story state across turns.
"""

SYSTEM = (
    "You are narrating an interactive children's story. You will be given "
    "the story so far and (optionally) the child's latest choice. Continue "
    "the story for one short beat (2-3 sentences), then STOP at a natural "
    "decision point and offer exactly 2 short options for what happens next. "
    "After 3-4 beats, instead write a warm conclusion and no options."
)


class InteractiveStory:
    def __init__(self, client):
        self.client = client
        self.history = []

    def start(self, opening_context: str) -> dict:
        self.history = [opening_context]
        return self._advance(child_choice=None)

    def choose(self, child_choice: str) -> dict:
        return self._advance(child_choice=child_choice)

    def _advance(self, child_choice: str = None) -> dict:
        story_so_far = "\n".join(self.history)
        user = f"Story so far:\n{story_so_far}\n"
        if child_choice:
            user += f"\nThe child chose: {child_choice}\n"
        user += (
            "\nContinue the story. Return JSON with keys: "
            '"beat" (the next story text), "options" (list of 0 or 2 '
            'short choice strings), "is_ending" (true/false).'
        )
        result = self.client.generate_json(SYSTEM, user, max_tokens=300)
        self.history.append(result.get("beat", ""))
        return result
