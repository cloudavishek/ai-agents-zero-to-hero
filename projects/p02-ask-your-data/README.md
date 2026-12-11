# Project 2: Ask-Your-Data Analytics Agent

**Difficulty:** Medium · **Builds on:** Chapters 16, 20, 25 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Takes a plain-English question, writes guarded SQL against gold tables, and returns the SQL, a result table and a chart.

## 1. Run the starter

```bash
cd projects/p02-ask-your-data
python starter.py
```

Expect:

```text
│ Koramangala │   84135 │
│ Indiranagar │   73660 │
│ MG Road     │   67055 │
```

## 2. Describe the data

The starter loads `sample_data/sales.csv` into `warehouse.duckdb` as `fct_sales`. Write a dbt-style `schema.yml` that describes every column.

**Done when:** each column has a one-line description.

## 3. Reuse the agent

Copy Chapter 20's `sql_agent.py` and `sql_guard.py`. Point them at `warehouse.duckdb`; allow only `fct_sales`.

**Done when:** the agent answers 'revenue per store' and refuses a DELETE.

## 4. Add a chart

After the query, pick a bar or line chart **in code** from the result's shape (one date column → line, else bar). Save it as PNG with matplotlib.

**Done when:** every answer comes with a sensible chart.

## 5. Score it

Write 20 golden questions (Chapter 25) with `truth_sql`; publish the score with every release.

**Done when:** a score above your bar, run in CI.

## Stretch goal

Add a semantic layer (metric definitions) and let the agent ask for metrics instead of writing joins.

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
| `Catalog Error: Table fct_sales does not exist` | Run `python starter.py` first |
