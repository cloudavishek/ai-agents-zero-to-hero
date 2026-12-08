# Lab Ticket CH22: From ticket to pull request

**Time:** about 75 minutes · **Needs:** the Chapter 13 lake, dbt from Chapter 16, `git`, and your LLM `.env`

The dbt builder agent reads a ticket, writes a gold model and its `schema.yml`, runs `dbt build`, fixes its own errors (up to 3 tries), then **stops and asks you** before it commits on its own branch and drafts a PR description. It works in a sandbox (`.state/work/`): a copy of the Chapter 16 project with its own git repo and dev database. It never pushes.

```bash
cd labs/ch22-dbt-builder/solution
python dbt_builder.py ../tickets/DATA-142.md      # answer y or n at the review
cd ../.state/work/chai_chips && git log --oneline --all && cat ../PR.md
```

## Tasks

1. Run DATA-142. Find the failed first try and the fix. Approve it, then read the commit and `PR.md`.
2. Run DATA-143 and **reject** it. Is anything committed?
3. Finish `after_build()` and `human_review()` in `starter/dbt_builder.py` (TODOs).
4. Write your own ticket (`tickets/DATA-144.md`). Does the agent's model match what you meant? What would you change in the review?
5. Add a rule in code (not the prompt): the SQL may not use `select *`. Where does it go?
6. **Security checklist:** which files can the agent write? Which git commands can it run? Why must a human approve before commit, and why no `git push`?

## Done when

Approved tickets end as a commit plus PR description on an `agent/...` branch; rejected ones leave nothing behind.
