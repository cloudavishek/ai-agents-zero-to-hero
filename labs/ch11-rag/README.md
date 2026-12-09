# Lab Ticket CH11: Ask the employee handbook

**Time:** about 75 minutes · **Needs:** Laptop Setup Part 11 (`pip install -c constraints.txt qdrant-client rank-bm25`, `ollama pull nomic-embed-text`)

Chunk a made-up employee handbook, embed it locally, store it in Qdrant, search by meaning and by words (hybrid), and answer with citations. Then let an agent decide what to search for.

```bash
cd labs/ch11-rag
```

## Tasks

1. **Index.** `python ingest.py`. Read the chunk ids it prints.
2. **Ask.** `python solution/ask.py "How much is my learning budget?"`, then a question the handbook can't answer (*"What is the parking policy?"*).
3. **Write RAG yourself.** Finish `answer()` in `starter/ask.py` (TODO).
4. **Meaning vs words.** In `rag_store.py`, print the vector-only and BM25-only rankings for *"on-call pay per night"* and *"money for courses"*. Which method wins each?
5. **Agentic retrieval.** `python solution/agentic_ask.py`. How many searches did the agent choose, and with which words?
6. **Optional, Docker:** `docker compose --profile vector up -d` from the repo root, set `QDRANT_URL=http://localhost:6333` in `.env`, and re-run `ingest.py`.
7. **Security checklist:** chunks are data, not instructions; embeddings stay local; who may read which documents?

## Done when

Every answer cites real chunk ids, and out-of-scope questions get "I can't find that in the handbook."
