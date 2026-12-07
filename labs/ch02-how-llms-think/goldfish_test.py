"""Models don't remember you. Your code does.

Call 1 tells the model a name. Call 2 asks for it back WITHOUT the history.
Call 3 asks again, this time resending the whole conversation.

    python goldfish_test.py
"""
from ollama_api import chat

intro = {"role": "user", "content": "Hi! My name is Maya and I'm a data engineer."}
question = {"role": "user", "content": "What's my name? Answer in one short sentence."}

first = chat([intro])["message"]
print("Call 1 (introduce):", first["content"].strip()[:120])

alone = chat([question])["message"]["content"].strip()
print("Call 2 (no history):", alone)

history = [intro, first, question]   # the whole conversation, sent again
again = chat(history)["message"]["content"].strip()
print("Call 3 (with history):", again)

print("\nSame model, same question. The only difference is what you put in the messages.")
