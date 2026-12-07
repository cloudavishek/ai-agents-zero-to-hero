"""Optional: a quick brain versus a careful one, on the same small puzzle.

First pull the thinking version (about 2.5 GB):  ollama pull qwen3:4b-thinking

    python thinking_test.py
"""
import time

from ollama_api import chat

PUZZLE = ("A pipeline runs every 40 minutes, starting at 00:10. A second one runs every "
          "60 minutes, starting at 00:30. At what time do they first start together? "
          "Reply with just the time.")

for model in ("qwen3:4b-instruct", "qwen3:4b-thinking"):
    start = time.time()
    reply = chat([{"role": "user", "content": PUZZLE}], model=model)
    msg = reply["message"]
    thought = msg.get("thinking") or ""
    print(f"{model:<20} {time.time() - start:5.1f}s  answer: {msg['content'].strip()[:40]}"
          + (f"   (thought for about {len(thought.split())} words first)" if thought else ""))
print("\nThe right answer is 01:30. Was the slower brain worth the wait here?")
