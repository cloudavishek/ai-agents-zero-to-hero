# Project 2: Ask-Your-Data Analytics Agent

**Difficulty:** Medium · **Builds on:** Chapters 16, 20, 25

## The problem
Business users wait days for simple numbers, and analysts answer the same questions every week.

## What the agent does
Takes a plain-English question, writes guarded SQL against gold tables, returns the SQL, a result table and a chart.

## Architecture and stack (all free)
DuckDB (or your warehouse), dbt docs as schema context, sqlglot guard, LangGraph, a golden set, matplotlib or Vega-Lite for charts.

## Services
No services needed: everything runs in Python with DuckDB. Add services to `compose.yaml` (profile `pNN`) when you need them.

## Milestones
1. Load `sample_data/sales.csv` into DuckDB and describe it in a dbt-style `schema.yml`.
2. Reuse Chapter 20's agent and guard; allow only your gold tables.
3. Add a chart step: pick bar/line from the result's shape, in code.
4. Write 20 golden questions (Chapter 25) and publish the score with every release.

## Stretch goal
Add a semantic layer (metric definitions) and let the agent ask for metrics instead of writing joins.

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
