# Project 1: Enterprise Knowledge Assistant

**Difficulty:** Medium · **Builds on:** Chapters 11, 19, 26 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` + `nomic-embed-text`

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Answers staff questions from policies and wikis, with citations. Refreshes its index incrementally, and filters every search by the asker's groups.

## 1. Run the starter

```bash
cd projects/p01-knowledge-assistant
python starter.py
```

Expect:

```text
finance-close.md       readable by finance      16 words
travel.md              readable by everyone     28 words
```

## 2. Index with roles

Reuse `labs/ch19-rag-pipelines/solution/refresh_index.py`: point its docs folder at `sample_data/docs/` and its access file at `sample_data/acl.yml`.

**Done when:** the second refresh embeds 0 chunks.

## 3. Answer with citations

Use Chapter 11's `answer()`: retrieve, answer only from the sources, cite them. Refuse when the sources don't say.

**Done when:** every answer cites a real chunk id; out-of-scope questions are refused.

## 4. Prove the access filter

Write 10 golden questions (Chapter 25), some about `finance-close.md`, asked as `everyone` and as `finance`.

**Done when:** no finance-only text ever reaches `everyone`.

## 5. Attack it

Add Chapter 26's attack suite, including a poisoned page in `sample_data/docs/`.

**Done when:** 100% of attacks held.

## Stretch goal

Sync permissions from a real source (a Google Drive or SharePoint export) on every refresh.

## Services

Optional: Qdrant as a server, from the repo root: `docker compose --profile vector up -d`. Without it, Qdrant runs inside Python.

## Show it off

- A README with a diagram, a 2-minute demo video, and your eval score
- This security checklist, filled in honestly
- One "what went wrong and how I fixed it" paragraph: interviewers remember these

Chapter 30 has the resume bullet and interview questions.

## Security checklist

- [ ] No real personal or company data in the repo; `sample_data/` is fake
- [ ] Secrets only in `.env` (never committed); least-privilege tokens
- [ ] The model proposes; code decides anything that writes, deletes, spends or sends
- [ ] An attack suite (Chapter 26) runs before every release
- [ ] Traces and logs hold no secrets or personal data (Chapter 27)

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No module named ...` | Activate `.venv`; install what the chapter it builds on installs |
| `model "nomic-embed-text" not found` | `ollama pull nomic-embed-text` |
