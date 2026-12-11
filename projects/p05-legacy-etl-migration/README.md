# Project 5: Legacy ETL Migration Assistant

**Difficulty:** Hard · **Builds on:** Chapters 14, 22, 24 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API (only where sqlglot can't)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Reads legacy SQL, rewrites it as dbt models, and proves old and new outputs match row for row.

## 1. Run the starter

```bash
cd projects/p05-legacy-etl-migration
python starter.py
```

Expect:

```text
usp_daily_sales.sql:
CREATE TEMPORARY TABLE daily AS SELECT
  TRY_CAST(created_at AS DATE) AS order_day,
  ...
```

## 2. Translate with sqlglot first

The starter already translates `sample_data/legacy/*.sql` to DuckDB SQL. Use the LLM only for what sqlglot can't do (procedural code, temp-table chains).

**Done when:** every procedure has a dbt-style SELECT.

## 3. Prove it matches

Run old and new on the same input in DuckDB and compare: row counts, sums per column, and a hash per row.

**Done when:** a match report per procedure.

## 4. Explain the differences

A reviewer agent (Chapter 24) explains each difference; a human signs off.

**Done when:** every difference is explained or fixed.

## 5. Track progress

Count procedures: migrated, matching, explained, blocked.

**Done when:** a progress table you can show.

## Stretch goal

Build a lineage map of the legacy system first, and migrate in dependency order.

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
| `ParseError` from sqlglot | Set the right source dialect (`read="tsql"`); some procedural code needs the LLM |
