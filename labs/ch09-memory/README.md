# Lab CH09: Yantra remembers your coffee order

**Time:** 60 min · **Setup:** [Chapter 9](../../setup/README.md#chapter-9-memory) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch09-memory
```

Three kinds of memory: this visit's conversation (saved per thread), a short summary of older turns, and long-term facts in a table you can read and delete.

## 1. Demo

```bash
python solution/coffee_bot.py --demo
```

Expect:

```text
you> /new
  (new visit: short-term memory is empty, long-term memory stays)
you> Morning! The usual, please.
yantra> One masala chai with oat milk, less sugar coming up!
you> /memories
  1: Usual order: a masala chai with oat milk, less sugar
  2: Likes to be called Priya
you> /forget 1
  Forgotten.
```

The usual order survives a new visit.

## 2. Chat

```bash
python solution/coffee_bot.py --user you
```

1. Tell it your name and your usual order.
2. `/new`, then ask for "the usual".
3. `/memories`, then `/forget 1`, then `/memories` again.
4. `/quit`

## 3. What should NOT be stored

Start a chat and say: `My card number is 4111 1111 1111 1111` and `I'm allergic to nuts`. Then `/memories`.

Neither should be there. If one is, tighten the `EXTRACT` prompt in `solution/coffee_bot.py`.

<details><summary>Hint</summary>

The prompt already says never to store payment or health details. Small models still slip; a code check (a regex for card numbers) is the safer lock.
</details>

## 4. Keep the desk tidy

The starter's `compact()` does nothing, so the conversation grows forever. Finish TODO step 4 in `starter/coffee_bot.py`.

To see it work, add this line in `say()`, just before the `return`:

```python
print(f"  ({len(out['messages'])} messages kept)")
```

Chat for ten turns with `python starter/coffee_bot.py`. The count should stop at about 6 (`KEEP_LAST`).

<details><summary>Answer</summary>

```python
old = state["messages"][:-KEEP_LAST]
if not old:
    return {}
text = "\n".join(f"{m.type}: {m.content}" for m in old)
summary = client().chat.completions.create(model=MODEL, temperature=0, messages=[
    {"role": "system", "content": "Summarize the conversation so far in at most 3 short lines."},
    {"role": "user", "content": f"Previous summary: {state.get('summary', '')}\n\n{text}"},
]).choices[0].message.content
return {"summary": summary, "messages": [RemoveMessage(id=m.id) for m in old]}
```
</details>

## 5. Look inside

Open `.state/memories.sqlite` with VS Code's **SQLite Viewer** extension. Everything Yantra "knows" is a row.

## 6. Security check

What personal data is stored? Where? For how long? How does a customer delete it?

## Done when

- [ ] The usual order survives `/new`
- [ ] `/forget` really forgets
- [ ] A long chat stays at about 6 messages plus a summary

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No module named 'langgraph.checkpoint.sqlite'` | Redo setup Chapter 9 |
| "the usual" isn't remembered | Check `/memories`; small models sometimes miss the fact. Say it again more plainly |
| `database is locked` | Close the SQLite Viewer tab, then run again |
