"""
TinyTales — Exploratory Data Analysis (EDA) on the Name-Generator Dataset

This is the ONE dataset in TinyTales that's genuinely "ours" — every other
module uses a pretrained model with no training data of our own. This EDA
belongs to Module 6 (Character Creator) and its custom-trained char-LSTM
(see train_name_generator.py).

Run with:
    python eda_names_dataset.py

Produces printed statistics plus PNG charts saved to eda_outputs/, and
these findings directly justify decisions made in the model:
- vocabulary size (which characters the model needs to know)
- max sequence length (train_name_generator.py's max_len=14)
- why a character-level model makes sense for this data
"""

import os
from collections import Counter

import matplotlib.pyplot as plt

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "names.txt")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "eda_outputs")

VOWELS = set("aeiouAEIOU")


def load_names():
    with open(DATA_PATH, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def basic_stats(names):
    lengths = [len(n) for n in names]
    print("=" * 55)
    print("BASIC DATASET STATISTICS")
    print("=" * 55)
    print(f"Total names:            {len(names)}")
    print(f"Unique names:           {len(set(names))}")
    print(f"Shortest name:          {min(names, key=len)} ({min(lengths)} chars)")
    print(f"Longest name:           {max(names, key=len)} ({max(lengths)} chars)")
    print(f"Average length:         {sum(lengths) / len(lengths):.2f} chars")
    p95 = sorted(lengths)[int(0.95 * len(lengths))]
    print(f"95th percentile length: {p95} chars")
    print(f"  -> justifies train_name_generator.py's max_len=14 setting")
    return lengths


def character_analysis(names):
    all_chars = "".join(names)
    char_counts = Counter(all_chars)
    vocab = sorted(set(all_chars))
    print("\n" + "=" * 55)
    print("CHARACTER-LEVEL ANALYSIS")
    print("=" * 55)
    print(f"Distinct characters used: {len(vocab)}")
    print(f"  -> plus 2 special tokens (START/END) = {len(vocab) + 2} total")
    print(f"  -> this is exactly the vocab_size the char-LSTM is built with")
    print(f"Most common characters: {char_counts.most_common(10)}")

    vowel_count = sum(v for c, v in char_counts.items() if c in VOWELS)
    consonant_count = sum(v for c, v in char_counts.items() if c.isalpha() and c not in VOWELS)
    ratio = vowel_count / (vowel_count + consonant_count)
    print(f"Vowel ratio: {ratio:.2%} (informs how 'pronounceable' generated names will sound)")
    return char_counts


def starting_letter_analysis(names):
    starts = Counter(n[0].upper() for n in names)
    print("\n" + "=" * 55)
    print("STARTING LETTER DISTRIBUTION")
    print("=" * 55)
    print("Most common starting letters:", starts.most_common(5))
    print("Least common starting letters:", starts.most_common()[-5:])
    print("  -> uneven distribution is why name_generator.py hashes the topic")
    print("     to pick a starting letter, rather than picking uniformly at random")
    return starts


def common_endings(names, n=2):
    endings = Counter(name[-n:].lower() for name in names if len(name) >= n)
    print(f"\nMost common {n}-letter endings:", endings.most_common(8))
    return endings


def make_charts(lengths, char_counts, starts):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    plt.figure(figsize=(7, 4))
    plt.hist(lengths, bins=range(min(lengths), max(lengths) + 2), color="#4a6fa5", edgecolor="white")
    plt.title("Distribution of Name Lengths")
    plt.xlabel("Length (characters)")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "name_length_distribution.png"), dpi=120)
    plt.close()

    top_chars = char_counts.most_common(15)
    plt.figure(figsize=(8, 4))
    plt.bar([c for c, _ in top_chars], [v for _, v in top_chars], color="#c46a5b")
    plt.title("Top 15 Most Frequent Characters")
    plt.xlabel("Character")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "character_frequency.png"), dpi=120)
    plt.close()

    letters = sorted(starts.keys())
    plt.figure(figsize=(10, 4))
    plt.bar(letters, [starts[l] for l in letters], color="#5b9279")
    plt.title("Starting Letter Distribution")
    plt.xlabel("Starting Letter")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "starting_letter_distribution.png"), dpi=120)
    plt.close()

    print(f"\nSaved 3 charts to {OUTPUT_DIR}/")
    print("  - name_length_distribution.png")
    print("  - character_frequency.png")
    print("  - starting_letter_distribution.png")


def main():
    names = load_names()
    lengths = basic_stats(names)
    char_counts = character_analysis(names)
    starts = starting_letter_analysis(names)
    common_endings(names)
    make_charts(lengths, char_counts, starts)

    print("\n" + "=" * 55)
    print("SUMMARY — how this EDA connects to the model")
    print("=" * 55)
    print("This dataset (data/names.txt) is what train_name_generator.py")
    print("trains the char-level LSTM on (src/name_model/model.py). The")
    print("model's vocabulary size, max sequence length, and the topic-based")
    print("starting-letter logic in name_generator.py are all direct")
    print("consequences of the patterns measured above.")


if __name__ == "__main__":
    main()