# Project 6: PII Scanner & Test Data Service

**Difficulty:** Medium · **Builds on:** Chapters 23, 26

## The problem
Developers copy production data to test with, and personal data spreads to laptops.

## What the agent does
Finds personal data across tables, masks it, and serves safe synthetic data sets to dev and QA teams.

## Architecture and stack (all free)
Presidio, Faker, DuckDB, the Ch23 guardian, a small FastAPI service, an audit log.

## Services
No services needed: everything runs in Python with DuckDB. Add services to `compose.yaml` (profile `pNN`) when you need them.

## Milestones
1. Scan every table in `sample_data/crm.csv` (and your own fake tables) with Chapter 23's guardian.
2. Generate a synthetic copy with Faker that keeps shapes and distributions, not people.
3. Serve it from an API with an API key; log every download.
4. Red-team it: can any request return a real-looking email from the source?

## Stretch goal
Keep referential integrity across tables (the same fake customer in orders and CRM).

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
