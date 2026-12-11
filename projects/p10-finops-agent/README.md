# Project 10: AI & Data FinOps Agent

**Difficulty:** Medium · **Builds on:** Chapters 20, 27 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Watches warehouse query costs and LLM token spend, spots waste, and recommends fixes with estimated savings.

## 1. Run the starter

```bash
cd projects/p10-finops-agent
python starter.py
```

Expect:

```text
│ SELECT * FROM brz_orders WHERE day = '2026-12-01'              │    50 │     1002.8 │        1806.0 │
│ SELECT * FROM slv_orders                                       │    47 │      189.7 │         484.0 │
...
```

## 2. Find the expensive patterns

The starter groups `sample_data/query_history.csv` by query. Normalize the text (strip literals) so similar queries group together; rank the top 10 by GB scanned.

**Done when:** a top-10 list.

## 3. Put a price on it

Price per GB or per second (your warehouse's real rates), plus LLM spend from Chapter 27's token metrics (tokens × price per model).

**Done when:** a weekly cost in dollars.

## 4. Suggest fixes

The agent proposes fixes (select only needed columns, partition filter, cache, smaller model); **code** estimates the savings.

**Done when:** each suggestion has an estimated saving.

## 5. A weekly report

A Grafana panel (Chapter 27): spend, waste found, savings made.

**Done when:** one dashboard you can show.

## Stretch goal

Route easy questions to a smaller model automatically, and check quality with Chapter 25's evals.

## Services

Optional: Prometheus and Grafana, from the repo root: `docker compose --profile observability up -d`.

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
