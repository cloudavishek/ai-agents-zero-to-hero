# Project 7: Data Contract Guardian

**Difficulty:** Medium · **Builds on:** Chapters 17, 21, 28

## The problem
A renamed column breaks five dashboards and an agent, and nobody knew who depended on it.

## What the agent does
Reviews every schema change in a pull request, uses lineage to list what would break, and blocks or approves.

## Architecture and stack (all free)
Data contracts (YAML), dbt manifest.json, OpenLineage, GitHub Actions, the Ch21 blast-radius code.

## Services
No services needed: everything runs in Python with DuckDB. Add services to `compose.yaml` (profile `pNN`) when you need them.

## Milestones
1. Diff `sample_data/contract_v1.yml` and `contract_v2.yml` in code: added, removed, retyped.
2. Use lineage (Chapter 21) to list every downstream consumer of a changed column.
3. Run it in GitHub Actions on pull requests; comment the impact report.
4. The LLM writes the friendly summary; code decides block or approve.

## Stretch goal
Suggest a migration plan (add new column, backfill, deprecate old) for breaking changes.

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
