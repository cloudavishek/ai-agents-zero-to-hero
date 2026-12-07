"""Ask several models the same question with LiteLLM, and compare speed and tokens.

LiteLLM names every model as provider/model, so one function reaches them all:

    python compare_models.py ollama_chat/qwen3:4b-instruct ollama_chat/llama3.2:3b
    python compare_models.py ollama_chat/qwen3:4b-instruct groq/openai/gpt-oss-20b   # needs GROQ_API_KEY in .env

Free API keys are read from .env: GROQ_API_KEY, GEMINI_API_KEY, OPENROUTER_API_KEY.
"""
import os
import sys
import time

import litellm
from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv(usecwd=True))
litellm.suppress_debug_info = True

QUESTION = ("A nightly load failed with: TimeoutError: warehouse busy, query cancelled "
            "after 300s. In two sentences: the likely cause, and what to do next.")

models = sys.argv[1:] or ["ollama_chat/qwen3:4b-instruct"]
for model in models:
    extra = {"api_base": os.getenv("OLLAMA_HOST", "http://localhost:11434")} if model.startswith("ollama") else {}
    start = time.time()
    try:
        r = litellm.completion(model=model, temperature=0, timeout=180,
                               messages=[{"role": "user", "content": QUESTION}], **extra)
    except Exception as e:  # a missing key or a stopped server shouldn't stop the comparison
        print(f"\n=== {model}\n  could not call it: {type(e).__name__}: {str(e)[:120]}")
        continue
    secs = time.time() - start
    out = r.usage.completion_tokens
    print(f"\n=== {model}  ({secs:.1f}s, {out} tokens out, ~{out / secs:.0f} tokens/s)")
    print("  " + r.choices[0].message.content.strip().replace("\n", "\n  "))
