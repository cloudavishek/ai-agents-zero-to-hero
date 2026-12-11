# Lab CH11: Ask the employee handbook

**Time:** 75 min · **Setup:** [Chapter 11](../../setup/README.md#chapter-11-rag) · **Model:** `qwen3:4b-instruct` + `nomic-embed-text`

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch11-rag
```

The handbook (`handbook/`) is made up. Qdrant runs inside Python: no Docker needed.

## 1. Index

```bash
python ingest.py
```

Expect:

```text
Indexed 23 chunks into Qdrant.

One chunk, as stored:
  id: learning-budget#how-much
  text: Every employee has a learning budget of 40,000 INR per year for courses, books, ...
```

Chunk ids are `file#heading`, so every citation points somewhere you can check.

## 2. Ask

```bash
python solution/ask.py "How much is my learning budget?"
python solution/ask.py "What is the parking policy?"
```

The first answer cites `[learning-budget#how-much]`. The second should say the handbook doesn't cover it.

## 3. Write RAG yourself

Finish `answer()` in `starter/ask.py` (TODO step 3): retrieve, augment, generate.

```bash
python starter/ask.py "Can I paste customer emails into a free chatbot?"
```

<details><summary>Answer</summary>

```python
found = search(question)                                       # R: retrieve
reply = client().chat.completions.create(model=MODEL, temperature=0, messages=[
    {"role": "system", "content": RULES},                       # A: augment the prompt
    {"role": "user", "content": f"Question: {question}\n\nSources:\n{as_sources(found)}"},
]).choices[0].message.content.strip()                           # G: generate
return reply, found
```
</details>

## 4. Meaning vs words

In `rag_store.py`, inside `search()`, just after the `by_words = ...` line, add:

```python
print("meaning:", [p.payload["id"] for p in by_meaning[:3]])
print("words:  ", [d["id"] for d in by_words[:3]])
```

Then:

```bash
python -c "from rag_store import search; search('on-call pay per night'); search('cash to upskill')"
```

Which method finds the right chunk for each? Remove the prints after.

<details><summary>Answer</summary>

Usually: both find `on-call#pay` for "on-call pay per night", because the handbook uses those exact words. For "cash to upskill", word search has nothing to match (the handbook says "learning budget"), so only meaning finds `learning-budget#how-much`. Hybrid search keeps the best of both.
</details>

## 5. Agentic retrieval

```bash
python solution/agentic_ask.py
```

Read `Searches the agent chose: [...]`. How many searches, and with which words?

## 6. Optional: Qdrant as a server

Needs Docker (setup Chapter 27). From the repo root:

```bash
docker compose --profile vector up -d
```

Add `QDRANT_URL=http://localhost:6333` to `.env`, then rerun `python ingest.py`. Open http://localhost:6333/dashboard.

## 7. Security check

Chunks are data, not instructions. Embeddings are made on your laptop. Who may read which documents? (Chapter 19 adds access filters.)

## Done when

- [ ] Every answer cites real chunk ids
- [ ] Out-of-scope questions get "I can't find that in the handbook"

## Troubleshooting

| Error | Fix |
| --- | --- |
| `model "nomic-embed-text" not found` | `ollama pull nomic-embed-text` |
| `NotImplementedError: Write answer()` | Step 3 isn't finished |
| `Storage folder ... is already accessed by another instance` | Another script has Qdrant open: close it, run again |
| Answers without citations | Small models drift: run again, or use a bigger model |
