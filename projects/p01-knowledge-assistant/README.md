# Project 1: Enterprise Knowledge Assistant

**Difficulty:** Medium · **Builds on:** Chapters 11, 19, 26

## The problem
Staff waste hours hunting through policies and wikis, and a plain chatbot happily quotes documents people aren't allowed to see.

## What the agent does
Answers staff questions from policies and wikis with citations, refreshes its index incrementally, and filters every search by the asker's groups.

## Architecture and stack (all free)
Docling or Markdown loaders, nomic-embed-text, Qdrant (payload filters), the Ch19 refresh pipeline, Ch26 guards, FastAPI.

## Services
From the repo root: `docker compose --profile vector up -d` (qdrant). Or use the project's own `compose.yaml`.

## Milestones
1. Load `sample_data/docs/` and `sample_data/acl.yml`; reuse Chapter 19's `refresh_index.py` pattern.
2. Answer with citations (Chapter 11), and refuse when the sources don't say.
3. Prove the access filter: a golden set where `finance`-only answers never reach `everyone`.
4. Add Chapter 26's attack suite, including a poisoned page.

## Stretch goal
Sync permissions from a real source (Google Drive or SharePoint export) on every refresh.

## Show it in your portfolio
- A README with a diagram, a 2-minute demo video, and your eval score.
- The security checklist below, filled in honestly.
- One "what went wrong and how I fixed it" paragraph. Hiring managers love these.

## Security checklist
- [ ] No real personal or company data in the repo; `sample_data/` is fake.
- [ ] Secrets only in `.env` (never committed); least-privilege tokens.
- [ ] The model proposes; code decides anything that writes, deletes, spends or sends.
- [ ] An attack suite (Chapter 26) runs before every release.
- [ ] Traces and logs hold no secrets or personal data (Chapter 27).

`starter.py` loads the sample data and marks where to start. Run it from this folder: `python starter.py`.
