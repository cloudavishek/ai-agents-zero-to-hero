"""One place to make an LLM client, configured from your .env file.

Same three settings as Chapter 3 (LLM_BASE_URL, LLM_API_KEY, LLM_MODEL), plus
a LangChain chat model from Chapter 8 on. Ollama, a free API or your Chapter 5
gateway: change .env, never the code.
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


def chat_model(temperature: float = 0):
    """A LangChain chat model that speaks the same OpenAI-compatible plug."""
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(base_url=BASE_URL, api_key=API_KEY, model=MODEL,
                      temperature=temperature, timeout=120, max_retries=2)
