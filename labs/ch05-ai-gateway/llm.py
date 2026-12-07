"""One place to make an LLM client, configured from your .env file (same as Chapter 3).

Every lab from here on imports this, so switching between Ollama, Groq,
Google AI Studio or OpenRouter means editing .env, never the code.
"""
import os

from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv(usecwd=True))  # finds .env in this folder or any folder above it

BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("LLM_API_KEY", "ollama")       # Ollama ignores the key, but the library wants one
MODEL = os.getenv("LLM_MODEL", "qwen3:4b-instruct")


def client(timeout: float = 120) -> OpenAI:
    return OpenAI(base_url=BASE_URL, api_key=API_KEY, timeout=timeout)
