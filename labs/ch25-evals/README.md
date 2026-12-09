# Lab Ticket CH25: Tests for agents

**Time:** about 75 minutes · **Needs:** `pip install -c constraints.txt pytest`, lab 20 working, the Chapter 16 lakehouse, your LLM `.env` (for level 3 only)

Three levels of testing for the Chapter 20 text-to-SQL agent:

| Level | What | Model? | When |
| --- | --- | --- | --- |
| 1 | Unit tests of the SQL guard (`tests/test_sql_guard.py`) | No | Every commit (CI) |
| 2 | The agent's logic with a **fake model** (`tests/test_agent_mocked.py`): self-correction, refusals, give-up | No | Every commit (CI) |
| 3 | **Golden set** evals against the real model (`run_evals.py`): correct rows, trajectory, LLM-as-judge, a release bar | Yes | Before a release |

```bash
cd labs/ch25-evals
pytest -q tests                 # levels 1 and 2: about a second
python run_evals.py             # level 3: scorecard, exit code 1 if below 80%
```

`/.github/workflows/labs-ci.yml` runs levels 1 and 2 on GitHub for every push.

## Tasks

1. Run both commands. Which golden question fails, and is the agent or the golden set wrong?
2. Add your five questions from Chapter 20 (with `truth_sql`) to `golden/sql_golden.yml`.
3. Fill in `starter/test_more_guard_cases.py` with three sneaky queries; run `pytest -q starter`.
4. Swap `LLM_MODEL` to another model and rerun the evals. Which model would you ship?
5. Break the agent on purpose (e.g. set `MAX_TRIES = 1`). Which test catches it first?
6. Optional: try `pip install deepeval` or `promptfoo` and express one golden question in their format.
7. **Security checklist:** do your golden questions include attacks (refusals)? Do test logs store real data?

## Done when

`pytest` is green, your golden set has at least 10 questions, and you know your model's score.
