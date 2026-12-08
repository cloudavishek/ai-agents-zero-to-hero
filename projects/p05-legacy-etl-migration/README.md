# Project 5: Legacy ETL Migration Assistant

**Difficulty:** Hard · **Builds on:** Chapters 14, 22, 24

## The problem
Hundreds of legacy stored procedures need moving to dbt, and nobody trusts a rewrite they can't compare.

## What the agent does
Reads legacy SQL and ETL mappings, rewrites them as dbt models, and proves old and new outputs match row for row.

## Architecture and stack (all free)
sqlglot (dialect translation), dbt, DuckDB for side-by-side runs, a Ch24 team (translator, tester, reviewer).

## Services
No services needed: everything runs in Python with DuckDB. Add services to `compose.yaml` (profile `pNN`) when you need them.

## Milestones
1. Translate `sample_data/legacy/*.sql` with sqlglot first; use the LLM only where sqlglot can't.
2. Run old and new on the same input and diff the results (counts, sums, row hashes).
3. Let the reviewer agent explain every difference; a human signs off.
4. Track: procedures migrated, matching, explained, blocked.

## Stretch goal
Build a lineage map of the legacy system first and migrate in dependency order.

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
