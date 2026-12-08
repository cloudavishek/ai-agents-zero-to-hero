# Project 4: Requirements-to-dbt Builder

**Difficulty:** Hard · **Builds on:** Chapters 16, 22, 25

## The problem
Routine modelling tickets queue for weeks while analytics engineers type boilerplate.

## What the agent does
Turns a ticket or requirements doc into dbt models with tests and docs, runs them in a sandbox and opens a pull request for human review.

## Architecture and stack (all free)
dbt Core, git and `gh pr create`, the Ch22 builder, the Ch24 team (planner, tester, reviewer), Ch25 evals on tickets.

## Services
No services needed: everything runs in Python with DuckDB. Add services to `compose.yaml` (profile `pNN`) when you need them.

## Milestones
1. Run Chapter 22's builder on the three tickets in `sample_data/tickets/`.
2. Add Chapter 24's planner and tester so grain and acceptance criteria are checked in code.
3. After approval, open a real PR on a test repo with a token that can only do that.
4. Score it: tickets merged without changes / with changes / rejected.

## Stretch goal
Generate column descriptions and docs blocks, and lint with sqlfluff before review.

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
