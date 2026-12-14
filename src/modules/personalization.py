"""Module 12 — Personalized Stories
Holds the child's profile and turns it into a prompt fragment that
Story/Poem/Song Writer modules include. Pure data + prompt-building,
no model call.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class ChildProfile:
    name: str = "friend"
    age: int = 6
    interests: List[str] = field(default_factory=list)
    preferred_language: str = "English"

    def as_prompt_fragment(self) -> str:
        parts = [f"The child's name is {self.name}, age {self.age}."]
        if self.interests:
            parts.append(f"They love: {', '.join(self.interests)}.")
        parts.append(
            f"Personalize the story by naming the child '{self.name}' as the "
            f"hero or a companion character where it fits naturally."
        )
        return " ".join(parts)
