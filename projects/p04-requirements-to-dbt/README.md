# Project 4: Requirements-to-dbt Builder

**Difficulty:** Hard · **Builds on:** Chapters 16, 22, 25 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Turns a ticket into dbt models with tests and docs, runs them in a sandbox, and opens a pull request for human review.

## 1. Run the starter

```bash
cd projects/p04-requirements-to-dbt
python starter.py
```

Expect:

```text
- DATA-201: DATA-201: Repeat customers
- DATA-202: DATA-202: Refund rate
- DATA-203: DATA-203: Busiest hours

Add --run to send them through the builder (you'll approve each one).
```

## 2. Build the three tickets

`python starter.py --run` sends each ticket through Chapter 22's builder. Review each one like a colleague's PR.

**Done when:** each ticket ends approved (a commit) or rejected (nothing).

## 3. Add the team

Add Chapter 24's planner and tester, so the grain and acceptance criteria are checked in code.

**Done when:** a duplicate-grain model is caught before review.

## 4. Open a real PR

After approval, `gh pr create --body-file PR.md` on a test repo, with a token that can only push branches and open PRs.

**Done when:** a PR you could merge.

## 5. Score it

For every ticket: merged unchanged / merged with edits / rejected.

**Done when:** a score per ticket, over 10+ tickets.

## Stretch goal

Generate column descriptions and docs blocks, and lint with sqlfluff before review.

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
| `git: command not found` | Install Git (setup Chapter 1) |
| `dbt build: FAIL` three times | Read the errors; try a bigger model |
