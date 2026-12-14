"""
TinyTales — CLI Demo (fully local, no API key required)

First run will download the local models (a few GB total) and cache them
under ~/.cache/huggingface — this can take a few minutes depending on your
connection. Later runs load from cache and start much faster.

Usage:
    python main.py
    python main.py --topic "a curious little robot" --tone bedtime --language Tamil
    python main.py --mode interactive --topic "a brave elephant"
    python main.py --mode poem --topic "the rainbow after the rain"
    python main.py --mode song --topic "counting stars" --style lullaby
    python main.py --mode folktale --topic "a clever tortoise in an African village"
"""

import argparse

from src.pipeline import TinyTalesPipeline
from src.modules.personalization import ChildProfile


def print_journey(result: dict):
    print("\n" + "=" * 60)
    print(f"CHARACTER: {result['character']['name']} — {result['character']['description']}")
    print("=" * 60)
    if result.get("story_english"):
        print("\n--- STORY (English draft) ---\n")
        print(result["story_english"])
    print(f"\n--- STORY ({result['language']}) ---\n")
    print(result["story"])
    print(f"\n--- MORAL ---\n{result['moral']}")
    print(f"\n--- EDUCATIONAL NOTE ---\n{result['educational_note']}")
    print("\n--- QUIZ ---")
    for i, q in enumerate(result["quiz"], 1):
        print(f"{i}. {q['question']}")
        for opt in q["options"]:
            print(f"    - {opt}")
        print(f"    (Answer: {q['correct_answer']})")
    if result.get("audio_path"):
        print(f"\n--- AUDIO SAVED TO: {result['audio_path']} ---")


def run_interactive(pipeline, topic, tone):
    session, beat = pipeline.start_interactive_story(topic, tone=tone)
    while True:
        print("\n" + beat["beat"])
        if beat.get("is_ending") or not beat.get("options"):
            print("\n[The story ends here.]")
            break
        for i, opt in enumerate(beat["options"], 1):
            print(f"  {i}. {opt}")
        choice = input("Choose 1 or 2: ").strip()
        try:
            chosen_text = beat["options"][int(choice) - 1]
        except (ValueError, IndexError):
            chosen_text = beat["options"][0]
        beat = session.choose(chosen_text)


def main():
    parser = argparse.ArgumentParser(description="TinyTales demo (fully local)")
    parser.add_argument("--mode", default="story",
                         choices=["story", "interactive", "poem", "song", "folktale"])
    parser.add_argument("--topic", default="a brave elephant")
    parser.add_argument("--tone", default="adventure")
    parser.add_argument("--language", default="English")
    parser.add_argument("--style", default="lullaby", help="for --mode song")
    parser.add_argument("--name", default="Alex", help="child's name for personalization")
    parser.add_argument("--age", type=int, default=6)
    parser.add_argument("--no-audio", action="store_true", help="skip TTS narration")
    args = parser.parse_args()

    print("Loading local models (first run may take a few minutes)...")
    pipeline = TinyTalesPipeline()
    profile = ChildProfile(name=args.name, age=args.age)

    if args.mode == "story":
        result = pipeline.generate_story_journey(
            topic=args.topic, tone=args.tone, language=args.language,
            profile=profile, narrate=not args.no_audio,
        )
        print_journey(result)

    elif args.mode == "interactive":
        run_interactive(pipeline, args.topic, args.tone)

    elif args.mode == "poem":
        print(pipeline.generate_poem(args.topic, tone=args.tone, profile=profile))

    elif args.mode == "song":
        print(pipeline.generate_song(args.topic, style=args.style, profile=profile))

    elif args.mode == "folktale":
        print(pipeline.generate_folktale(args.topic, tone=args.tone))


if __name__ == "__main__":
    main()
