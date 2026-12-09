# Lab Ticket CH04: Sixty emails, zero retyping

**Time:** about 75 minutes · **Needs:** Laptop Setup Parts 1–4 (`pip install -c constraints.txt pydantic instructor`)

Ten made-up supplier emails, each hiding a classic trap: Indian number formats, a previous balance, a superseded copy, a date in words, a forwarded thread, and an email that tries to give the model orders. Turn them into clean, validated rows, and measure how often you're right.

```bash
cd labs/ch04-prompts-that-return-json
```

## Tasks

1. **Level 1: ask nicely.** `python naive_extract.py`, then `python score.py naive.json`. Fill in the first row of your scorecard.
2. **Build the schema.** In `starter/models.py`, add the missing `Invoice` fields (follow the TODO).
3. **Level 3, first try.** `cd starter`, `python extract_invoices.py`, then `python ../score.py extracted.json`. Look only at the misses.
4. **Add the validator** that checks line items + tax against the total. Re-run and re-score.
5. **One rule at a time.** Add rules to `SYSTEM` in `starter/extract_invoices.py` for each kind of miss. Re-score after each; keep only rules that help.
6. **Yantra.** `python solution/yantra_structured.py --scenario permission` (and `column`, `timeout`).
7. **Stretch:** add an optional `due_date` field and score it.

## Scorecard

| Version | Valid JSON | Fields correct |
| --- | --- | --- |
| Level 1: `naive_extract.py` | __ / 10 | __ / 50 |
| Level 3, one rule only | __ / 10 | __ / 50 |
| Level 3, all rules + validator | __ / 10 | __ / 50 |
| Same, with `qwen3:8b` or a free API | __ / 10 | __ / 50 |

## Done when

Every scorecard row is filled in, and you can name the rule or check that made the biggest difference.

## Files

| File | Purpose |
| --- | --- |
| `emails/` | Ten test emails (all companies and people are made up) |
| `expected.json` | The correct answers |
| `score.py` | Scores any results file against `expected.json` |
| `naive_extract.py` | Level 1: "please return JSON" and hope |
| `starter/models.py`, `starter/extract_invoices.py` | Your starting point |
| `solution/` | Finished schema, extractor and Yantra with a `Decision` schema |
| `llm.py` | Same as Chapter 3 |
