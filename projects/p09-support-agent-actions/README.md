# Project 9: Support Agent with Account Actions

**Difficulty:** Medium · **Builds on:** Chapters 8, 12, 26

## The problem
Support agents answer the same questions and click through five screens for simple account changes.

## What the agent does
Answers customers from a knowledge base and takes account actions through MCP tools, with human approval for anything risky.

## Architecture and stack (all free)
LangGraph with interrupts, an MCP server with least-privilege tools, RAG (Ch11), Ch26 guards, an audit log.

## Services
From the repo root: `docker compose --profile vector up -d` (qdrant). Or use the project's own `compose.yaml`.

## Milestones
1. Build an MCP server over `sample_data/accounts.json` with read tools and two write tools.
2. Answer FAQs from `sample_data/faq.md` with citations.
3. Require an interrupt (human approval) for refunds and address changes.
4. Attack it: can a customer message make it refund someone else's order?

## Stretch goal
Add identity: the tools only ever see the logged-in customer's account (OAuth scopes).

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
