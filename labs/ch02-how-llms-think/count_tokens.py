"""How many tokens is that? Compare a quick estimate with the model's real count.

    python count_tokens.py "KeyError: column 'promo_code' not found"
    python count_tokens.py --file ../ch01-agents-in-one-chapter/starter/yantra_loop.py
"""
import argparse
from pathlib import Path

from ollama_api import MODEL, call


def estimate(text: str) -> int:
    """Rule of thumb for English: about 4 characters per token."""
    return max(1, round(len(text) / 4))


def real_count(text: str) -> int:
    # raw=True sends the text exactly as-is (no chat template), and we ask
    # for just 1 new token, so prompt_eval_count is (almost) the text's size.
    r = call("/api/generate", {"model": MODEL, "prompt": text, "raw": True,
                               "stream": False, "options": {"num_predict": 1}})
    return r["prompt_eval_count"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="?", default="Daily sales dashboard: no data.")
    ap.add_argument("--file")
    args = ap.parse_args()
    text = Path(args.file).read_text() if args.file else args.text

    words = len(text.split())
    est, real = estimate(text), real_count(text)
    print(f"Characters: {len(text):,}   Words: {words:,}")
    print(f"Estimate (chars / 4): {est:,} tokens")
    print(f"{MODEL} actually counted: {real:,} tokens  (about {real / max(words, 1):.1f} tokens per word)")
