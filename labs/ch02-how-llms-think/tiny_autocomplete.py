"""A language model you can read in one sitting.

It learns which word tends to follow which (a "bigram" model) from 20 lines
of incident notes, then writes new sentences one word at a time. Real LLMs
do the same job, predicting the next token, with billions of parameters
instead of a word-count table.

    python tiny_autocomplete.py                      # show next-word odds
    python tiny_autocomplete.py --temperature 0      # always the top word
    python tiny_autocomplete.py --temperature 1.5    # more adventurous
"""
import argparse
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

# 1. "Training": count which word follows which.
counts: dict[str, Counter] = defaultdict(Counter)
for line in (Path(__file__).parent / "incidents.txt").read_text().splitlines():
    words = ["<start>"] + line.split()
    for a, b in zip(words, words[1:]):
        counts[a][b] += 1


def next_word_odds(word: str, temperature: float) -> dict[str, float]:
    """Turn counts into probabilities, reshaped by temperature."""
    options = counts[word]
    if temperature == 0:                       # greedy: the top word gets 100%
        best = options.most_common(1)[0][0]
        return {best: 1.0}
    # Temperature works on log-probabilities: low T sharpens, high T flattens.
    weights = {w: math.exp(math.log(c) / temperature) for w, c in options.items()}
    total = sum(weights.values())
    return {w: v / total for w, v in sorted(weights.items(), key=lambda x: -x[1])}


def generate(prompt: str, temperature: float, max_words: int = 15) -> str:
    words = prompt.split()
    for _ in range(max_words):
        odds = next_word_odds(words[-1], temperature)
        if not odds:
            break
        word = random.choices(list(odds), weights=list(odds.values()))[0]
        if word == ".":
            break
        words.append(word)
    return " ".join(words)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="the pipeline failed because the")
    ap.add_argument("--temperature", type=float, default=1.0)
    args = ap.parse_args()

    last = args.prompt.split()[-1]
    print(f'After "{last}", the model has seen:')
    for w, p in list(next_word_odds(last, args.temperature).items())[:6]:
        print(f"  {w:<10} {p:5.0%}  " + "#" * round(p * 40))

    print(f"\nFive sentences at temperature {args.temperature}:")
    for _ in range(5):
        print("  " + generate(args.prompt, args.temperature))
