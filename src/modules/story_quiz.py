"""Module 10 — Story Quiz

Question generation: builds multiple-choice comprehension questions from the
story. Small local models are unreliable at strict JSON, so this asks for a
simple plain-text format, parses it with regular expressions, fills any gaps
with single-question requests, and never raises: a quiz problem must not
break the whole story.
"""

import random
import re

SYSTEM = (
    "You create simple reading-comprehension quizzes for children based on a "
    "story they just heard. Questions should check understanding, not trick "
    "the child. Write in the same language as the story."
)

FORMAT = (
    "Use EXACTLY this format and nothing else:\n"
    "Question: <the question>\n"
    "A) <option>\n"
    "B) <option>\n"
    "C) <option>\n"
    "Answer: <A, B or C>"
)

BLOCK_SPLIT = re.compile(r"(?im)^\s*\**question\s*\d*\**\s*[:.)\-]\s*")
OPTION_RE = re.compile(r"^\**\(?([ABC])[\).:\-]\s*(.+)$", re.I)
ANSWER_RE = re.compile(r"^\**answer\**\s*[:\-]\s*\**\s*\(?([ABC])", re.I)


class StoryQuiz:
    def __init__(self, client):
        self.client = client

    @staticmethod
    def parse(text: str) -> list:
        """Turn the model's plain text into question dicts; skips broken blocks."""
        questions = []
        for part in BLOCK_SPLIT.split(text or ""):
            lines = [l.strip() for l in part.strip().splitlines() if l.strip()]
            if len(lines) < 5:
                continue
            question = lines[0].strip("* ").strip()
            options, answer = {}, None
            for line in lines[1:]:
                m = OPTION_RE.match(line)
                if m:
                    options[m.group(1).upper()] = m.group(2).strip().strip("*").strip()
                    continue
                a = ANSWER_RE.match(line)
                if a:
                    answer = a.group(1).upper()
            if question and len(options) == 3 and answer in options:
                opts = [options["A"], options["B"], options["C"]]
                if len(set(o.lower() for o in opts)) == 3:
                    correct = options[answer]
                    random.shuffle(opts)  # models love putting the answer in the same slot
                    questions.append({"question": question, "options": opts, "correct_answer": correct})
        return questions

    def _ask(self, prompt: str, max_tokens: int) -> list:
        try:
            raw = self.client.generate(SYSTEM, prompt, max_tokens=max_tokens, temperature=0.4)
        except Exception:
            return []
        return self.parse(raw)

    def generate(self, story_text: str, num_questions: int = 5) -> list:
        questions = []

        # Fast path: ask for all questions in one go.
        bulk = (
            f"Story:\n{story_text}\n\n"
            f"Write {num_questions} different multiple-choice questions about this story. "
            "Each has exactly 3 options and one correct answer. Separate questions with a blank line.\n"
            + FORMAT
        )
        questions.extend(self._ask(bulk, max_tokens=170 * num_questions))

        # Fill any gaps one question at a time (a short output is easy for a small model).
        attempts = 0
        while len(questions) < num_questions and attempts < num_questions + 2:
            attempts += 1
            asked = "; ".join(q["question"] for q in questions)
            avoid = f"Ask about a different detail than these questions: {asked}\n" if asked else ""
            single = (
                f"Story:\n{story_text}\n\n"
                f"Write ONE multiple-choice question about this story with exactly 3 options.\n{avoid}"
                + FORMAT
            )
            for q in self._ask(single, max_tokens=170):
                if q["question"].lower() not in {x["question"].lower() for x in questions}:
                    questions.append(q)

        return questions[:num_questions]