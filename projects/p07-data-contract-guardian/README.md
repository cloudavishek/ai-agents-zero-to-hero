# Project 7: Data Contract Guardian

**Difficulty:** Medium · **Builds on:** Chapters 17, 21, 28 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API (summary only)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Reviews every schema change in a pull request, uses lineage to list what would break, and blocks or approves.

## 1. Run the starter

```bash
cd projects/p07-data-contract-guardian
python starter.py
```

Expect:

```text
BREAKING  removed column qty
ok        added column quantity
BREAKING  amount: DOUBLE -> VARCHAR
```

## 2. Diff the contracts

The starter already diffs `contract_v1.yml` and `contract_v2.yml` in code. Add: renamed (removed + added with the same type), and nullable changes.

**Done when:** every kind of change is labeled.

## 3. Find who breaks

Use Chapter 21's `blast_radius()` on lineage events (or dbt's `manifest.json`) to list every consumer of a changed column.

**Done when:** a list of affected models, dashboards and agents.

## 4. Run it on pull requests

A GitHub Actions job (Chapter 28) runs on PRs that touch a contract and comments the impact report.

**Done when:** a comment on a test PR.

## 5. Block or approve

Code decides: any BREAKING change with consumers blocks the PR. The LLM only writes the friendly summary.

**Done when:** a breaking PR is blocked; an additive one passes.

## Stretch goal

Suggest a migration plan for breaking changes: add the new column, backfill, deprecate the old one.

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
