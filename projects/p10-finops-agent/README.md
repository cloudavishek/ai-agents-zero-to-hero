# Project 10: AI & Data FinOps Agent

**Difficulty:** Medium · **Builds on:** Chapters 20, 27

## The problem
Warehouse bills and LLM token spend grow every month, and nobody knows which queries or agents cause it.

## What the agent does
Watches warehouse query costs and LLM token spend, spots waste, and recommends fixes with estimated savings.

## Architecture and stack (all free)
Query history (DuckDB sample), Ch27 token and cost metrics, Prometheus, a text-to-SQL agent over the cost tables.

## Services
From the repo root: `docker compose --profile observability up -d` (prometheus, grafana). Or use the project's own `compose.yaml`.

## Milestones
1. Load `sample_data/query_history.csv`; find the top 10 most expensive query patterns in SQL.
2. Join in LLM spend from Chapter 27's metrics (tokens × price per model).
3. Let the agent propose fixes (cache, partition, smaller model); code estimates the savings.
4. Weekly report with a Grafana panel: spend, waste found, savings made.

## Stretch goal
Route easy questions to a smaller model automatically and measure quality with Ch25 evals.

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
