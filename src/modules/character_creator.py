"""Module 6 — Character Creator

Two models work together here, which is worth calling out for the report:
- The NAME comes from our own custom-trained char-level LSTM
  (src/modules/name_generator.py) — the one model in TinyTales trained
  from scratch, not a pretrained model.
- The personality and physical description are written by the local
  pretrained instruct LLM, given that name.
"""

SYSTEM = (
    "You write short children's-story character sketches. Given a "
    "character's NAME and a topic, invent a short personality description "
    "and a one-line physical description that fits the name and topic. "
    "Keep it warm, age-appropriate, and imaginative."
)


class CharacterCreator:
    def __init__(self, client, name_generator=None):
        self.client = client
        self.name_generator = name_generator

    def create(self, topic: str, age: int = 6) -> dict:
        name = (
            self.name_generator.generate(seed_text=topic)
            if self.name_generator
            else "Nova"
        )
        user = (
            f"Character name: {name}\n"
            f"Topic/prompt: {topic}\n"
            f"Target audience age: {age}\n\n"
            "Return JSON with keys: name, personality, description. "
            f"Use exactly \"{name}\" as the name."
        )
        result = self.client.generate_json(SYSTEM, user)
        result["name"] = name  # guarantee our trained model's name is used verbatim
        return result
