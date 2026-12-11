# Lab CH22: From ticket to pull request

**Time:** 75 min · **Setup:** [Chapter 22](../../setup/README.md#chapter-22-dbt-builder) (nothing new) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs the Chapter 13 lake, dbt (Chapter 16) and `git`.

The agent reads a ticket, writes a gold model and its tests, runs `dbt build`, fixes its own errors (up to 3 tries), then **stops for your review** before it commits on its own branch. It works in a sandbox (`.state/work/`): a copy of the Chapter 16 project with its own git repo and dev database. It never pushes.

```bash
cd labs/ch22-dbt-builder/solution
```

## 1. Ticket DATA-142, approved

```bash
python dbt_builder.py ../tickets/DATA-142.md
```

Expect a failed try, a fix, then the review:

```text
  try 1: wrote models/gold/fct_product_sales.sql
  dbt build: FAIL
  try 2: wrote models/gold/fct_product_sales.sql
  dbt build: PASS

--- Review on branch agent/data-142 ---
?? models/gold/fct_product_sales.sql
...
Approve and commit? [y/N]
```

Read the SQL like a colleague's, then answer `y`. Look at what it did:

```bash
cd ../.state/work/chai_chips
git log --oneline --all
cat ../PR.md
cd ../../../solution
```

Expect a commit `DATA-142: Add fct_product_sales` on `agent/data-142`, and a PR description that says it passed after 2 tries and was approved by a human.

## 2. Ticket DATA-143, rejected

```bash
python dbt_builder.py ../tickets/DATA-143.md
```

Answer `n`. Expect `Rejected by reviewer. Nothing committed.` Check with `git log` in the sandbox.

## 3. Finish the starter

Finish `after_build()` (TODO 1) and `human_review()` (TODO 2) in `../starter/dbt_builder.py`, then run it on DATA-142.

<details><summary>Answer: after_build()</summary>

```python
if not state["log"]:
    return "human_review"
return "write" if state["tries"] < MAX_TRIES else END
```
</details>

<details><summary>Answer: human_review()</summary>

```python
diff = sh("git", "diff", "--stat").stdout + sh("git", "status", "--short").stdout
decision = interrupt({"branch": state["branch"], "changes": diff,
                      "sql": state["model"]["sql"]})          # the graph pauses here
return {"approved": decision == "approve"}
```
</details>

## 4. Your own ticket

Write `../tickets/DATA-144.md` (copy the style of DATA-142). Run it. Does the model match what you meant? What would you ask to change?

## 5. A rule in code

Add a rule in code, not in the prompt: the SQL may not use `select *`. Where does it go?

<details><summary>Answer</summary>

At the start of `build()`, before dbt runs. Returning a `log` sends the agent back to rewrite, like a dbt error:

```python
if re.search(r"select\s+\*", state["model"]["sql"], re.I):
    print("  rule: no select *")
    return {"log": "Rule: list the columns you need; select * is not allowed."}
```
</details>

## 6. Security check

Which files can the agent write? Which git commands can it run? Why must a human approve before the commit, and why is there no `git push`?

## Done when

- [ ] Approved tickets end as a commit and `PR.md` on an `agent/...` branch
- [ ] Rejected tickets leave no commit

## Troubleshooting

| Error | Fix |
| --- | --- |
| `git: command not found` | Install Git (setup Chapter 1) |
| `dbt build: FAIL` three times | The model couldn't fix it: read the errors, try a bigger model |
| `Refusing model name ...` | The model picked a bad name; the code only allows `fct_...`. Run again |
| `NotImplementedError` in the starter | Step 3 isn't finished |
