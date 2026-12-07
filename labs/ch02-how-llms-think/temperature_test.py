"""Same question, six times: three at temperature 0, three at temperature 1.2.

    python temperature_test.py
"""
from ollama_api import MODEL, chat

QUESTION = ("Suggest a name for a data pipeline that loads Chai & Chips' daily sales. "
            "Reply with just the name.")

print(f"Model: {MODEL}\nQuestion: {QUESTION}\n")
for temperature in (0.0, 1.2):
    print(f"Temperature {temperature}:")
    for i in range(3):
        reply = chat([{"role": "user", "content": QUESTION}], temperature=temperature)
        print(f"  run {i + 1}: {reply['message']['content'].strip()}")
    print()
