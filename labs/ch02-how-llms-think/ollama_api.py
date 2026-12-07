"""Tiny helper for talking to Ollama with only the Python standard library.

Chapter 2 deliberately uses no extra packages: you can see exactly what goes
over the wire. Chapter 3 switches to the `openai` and `litellm` libraries.
"""
import json
import os
import urllib.error
import urllib.request

OLLAMA = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
MODEL = os.environ.get("CH02_MODEL", "qwen3:4b-instruct")


def call(path: str, body: dict | None = None, timeout: int = 300) -> dict:
    """POST (or GET, if body is None) to Ollama and return the JSON reply."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(OLLAMA + path, data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.URLError as e:
        raise SystemExit(
            f"Can't reach Ollama at {OLLAMA} ({e}).\n"
            "Is it running? Open the Ollama app, or run `ollama serve` in another terminal."
        )


def chat(messages: list[dict], temperature: float = 0.0, model: str = MODEL) -> dict:
    """One chat turn, waiting for the whole reply (no streaming)."""
    return call("/api/chat", {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature},
    })
