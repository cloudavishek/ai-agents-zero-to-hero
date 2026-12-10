"""Setup check for Chapter 2: is Ollama running, and is your model downloaded?

    python labs/ch02-how-llms-think/check_ollama.py
"""
import time

from ollama_api import MODEL, OLLAMA, call, chat

print(f"Looking for Ollama at {OLLAMA} ...")
models = [m["name"] for m in call("/api/tags")["models"]]
print("[ OK ] Ollama is running")

if MODEL not in models:
    print(f"[FAIL] Model {MODEL} not found. Run:  ollama pull {MODEL}")
    print("       Models you have:", ", ".join(models) or "none yet")
    raise SystemExit(1)
print(f"[ OK ] {MODEL} is downloaded")

print("       Asking it to say hello (the first call loads the model, so give it a moment)...")
start = time.time()
reply = chat([{"role": "user", "content": "Say hello to Yantra in five words or fewer."}])
print(f"[ OK ] {MODEL} replied in {time.time() - start:.1f}s: {reply['message']['content'].strip()}")
print("\nAll set for Chapter 2.")
