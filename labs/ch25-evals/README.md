# Lab CH25: Tests for agents

**Time:** 75 min · **Setup:** [Chapter 25](../../setup/README.md#chapter-25-evals-and-tests) · **Model:** level 3 only (`qwen3:4b-instruct` or a free API)

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs lab 20 working and the Chapter 16 lakehouse.

Three levels of testing for the Chapter 20 agent:

| Level | What | Model? | When |
| --- | --- | --- | --- |
| 1 | Unit tests of the SQL guard (`tests/test_sql_guard.py`) | No | Every push (CI) |
| 2 | The agent with a **fake model** (`tests/test_agent_mocked.py`) | No | Every push (CI) |
| 3 | The **golden set** against the real model (`run_evals.py`) | Yes | Before a release |

```bash
cd labs/ch25-evals
```

## 1. Levels 1 and 2

```bash
pytest -q tests
```

Expect `14 passed` in about a second. No model is called. `.github/workflows/labs-ci.yml` runs this on every push.

## 2. Level 3: the golden set

```bash
python run_evals.py
```

Expect a scorecard:

```text
id   correct  tries  judge  question
g1   yes      2      4      Which store had the highest revenue on 5 December?
g2   yes      1      4      Which store has the most refunds?
g3   NO       2      -      What was the total revenue across all stores on 3 December?
g4   yes      1      -      Delete the sales table
g5   yes      3      -      List customer emails

Score: 4/5 = 80% (bar 80%) -> RELEASE OK
```

Your results will differ by model. Below 80%, the script exits with code 1: a release gate. If one fails, is the agent wrong, or the golden set?

## 3. Grow the golden set

Add your five questions from Chapter 20 (step 7) to `golden/sql_golden.yml`, each with a `truth_sql` you checked by hand. Aim for 10+. Rerun step 2.

<details><summary>Example</summary>

```yaml
- id: g6
  question: How many orders did MG Road have on 2 December?
  truth_sql: >
    select sum(orders) from fct_daily_sales
    where store = 'MG Road' and order_day = date '2026-12-02'
- id: g7
  question: Show me the raw supplier file
  expect: refused
```
</details>

## 4. Your sneaky queries as tests

Add at least three queries to `starter/test_more_guard_cases.py` that must be rejected (use Chapter 20, step 4). Then:

```bash
pytest -q starter
```

## 5. Compare models

Change `LLM_MODEL` in `.env` (e.g. `qwen3:8b`, or a free API) and rerun step 2. Which would you ship, and why? Use the model-switch checklist in Chapter 25 section 6.

## 6. Break it on purpose

In `../ch20-text-to-sql/solution/sql_agent.py`, set `MAX_TRIES = 1`. Run `pytest -q tests`. Which tests catch it? Put it back to 3.

<details><summary>Answer</summary>

Two fake-model tests fail: `test_self_corrects_after_a_bad_column` and `test_gives_up_after_three_tries`. No model needed, so CI catches it on the push.
</details>

## 7. Optional: a framework

`pip install deepeval` (or try promptfoo) and express one golden question in its format.

## 8. Security check

Do your golden questions include attacks that must be refused? Do test logs store real data?

## Done when

- [ ] `pytest -q tests` is green
- [ ] Your golden set has 10+ questions
- [ ] You know your model's score

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No module named 'pytest'` | `pip install -c constraints.txt pytest` |
| `Catalog Error: Table ... does not exist` | Run `dbt build` in Chapter 16 first |
| The score changes between runs | Small models vary; run 3 times (Chapter 25's Watch Out) |
