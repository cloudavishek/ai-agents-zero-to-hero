# Project 6: PII Scanner & Test Data Service

**Difficulty:** Medium · **Builds on:** Chapters 23, 26 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Finds personal data across tables, masks it, and serves safe synthetic data to dev and QA teams.

## 1. Run the starter

```bash
cd projects/p06-pii-test-data
python starter.py
```

Expect:

```text
│ customer_id │ VARCHAR     │ ...
│ full_name   │ VARCHAR     │ ...
│ email       │ VARCHAR     │ ...
```

## 2. Scan

Point Chapter 23's `pii_guardian.py` at this project's `crm.duckdb` (the starter builds it from `sample_data/crm.csv`). Add your own fake tables.

**Done when:** every column has a tag and an action in the audit log.

## 3. Make a synthetic copy

With Faker, generate a copy that keeps the shapes and distributions, not the people.

**Done when:** the same columns, row counts and value ranges; no real-looking source values.

## 4. Serve it

A small FastAPI service (Chapter 28) with an API key; log every download.

**Done when:** a download needs a key and leaves an audit line.

## 5. Red-team it

Can any request return an email from the source table? Write the attacks (Chapter 26).

**Done when:** 100% of attacks held.

## Stretch goal

Keep referential integrity across tables: the same fake customer in orders and CRM.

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
| `Can't find model 'en_core_web_sm'` | `python -m spacy download en_core_web_sm` |
