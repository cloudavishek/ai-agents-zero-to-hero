"""Your first real LLM call, with the OpenAI library pointed at any provider.

    python hello_llm.py
    python hello_llm.py "Explain a KeyError to a five-year-old in one sentence."
"""
import sys
import time

from llm import BASE_URL, MODEL, client

question = sys.argv[1] if len(sys.argv) > 1 else "In one sentence, what does a data engineer do?"

start = time.time()
response = client().chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "You are a friendly, concise assistant."},
        {"role": "user", "content": question},
    ],
    temperature=0,
)
seconds = time.time() - start

print(response.choices[0].message.content.strip())
u = response.usage
print(f"\n[{MODEL} via {BASE_URL}]  {seconds:.1f}s  "
      f"tokens in/out: {u.prompt_tokens}/{u.completion_tokens}")
