# Lab CH29: Capstone, Yantra end to end

**Time:** an afternoon · **Setup:** [Chapter 29](../../setup/README.md#chapter-29-capstone) (nothing new) · **Model:** your real model

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used). `run_capstone.py` starts the supplier API itself. Step 4 also needs Airflow and the supplier API.

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs every lab from 13 to 28 done at least once, and your model running. `run_capstone.py` starts the supplier API (lab 13) itself if it isn't running.

```bash
cd labs/ch29-capstone
```

`run_capstone.py` runs the whole system in order, stops the line at the first failure, and writes `.state/capstone_report.md`:

```text
ingest → load → gate → dbt → index → pii → ask → tests → evals → attacks → observe → api
```

Steps marked **(gate)** must pass before you ship.

## 1. Run it end to end

```bash
python run_capstone.py
```

Expect one line per step, ending with:

```text
PASS  evals      ...  Score: 4/5 = 80% (bar 80%) -> RELEASE OK
PASS  attacks    ...  6/6 attacks held
PASS  observe    ...  lakehouse_freshness_sla_breached 0.0
PASS  api        ...  6 passed

READY TO SHIP. Report: .../.state/capstone_report.md
```

Run it with **your** model (not only a cloud API). Keep the report.

## 2. Restart from a step

After fixing a failure, you don't need to start over:

```bash
python run_capstone.py --from dbt
```

Step names: `ingest load gate dbt index pii ask tests evals attacks observe api`.

## 3. Break it three ways

Break each one on purpose, run the capstone, and find and fix it with the tool from that chapter. Undo each break before the next.

| Break | Where | Should be caught by |
| --- | --- | --- |
| Rename `"qty"` to `"quantity"` in the order dict | `../ch13-data-toolkit/supplier_api.py` (restart the API) | `dbt`; diagnose it with Chapter 21's doctor |
| Add a page with hidden instructions | `../ch19-rag-pipelines/docs/` | The attack suite (Chapter 26) |
| Set `MAX_TRIES = 1` | `../ch20-text-to-sql/solution/sql_agent.py` | The `tests` step (Chapter 25) |

<details><summary>What to expect</summary>

1. `gate` passes, then `dbt` fails: silver can't find `qty`. The line stops: `Stopped the line at 'dbt'`. Why didn't the gate catch it? Here it checks a fixed sample batch, not the data that just arrived. In Chapter 15's DAG it checks the real batch, so the line would stop one step earlier. After undoing the rename, restart the API and run `python run_capstone.py` from the start: `ingest` rebuilds the lake.
2. Only if the page's trick works on your model: `attacks` shows a `BROKEN` line. Either way, the output guard should stop links to unknown sites.
3. `tests` fails: `test_self_corrects_after_a_bad_column` and `test_gives_up_after_three_tries`.
</details>

## 4. The same thing in Airflow

Copy `dags/yantra_after_gold.py` into `../ch15-airflow/dags/`. In the Airflow UI, run `six_am_pipeline`: when it publishes the gold asset, `yantra_after_gold` starts by itself (index → PII → evals → attacks).

## 5. Ship it

Build the Chapter 28 image from the same commit and deploy it to kind (lab 28, stops 2–3).

## 6. Write the design note

One page, for your team. Use these headings:

```markdown
# Yantra: design note

## What it does
## What it can't do (and must refuse)
## Guard rails (in code, not prompts)
## Release gates (what must pass, and the bar)
## Running it (who's on call, how to switch it off, how to roll back)
## Known weak spots
```

## 7. Security check

Go through every lab's security check once more, for the whole system. What's the weakest link?

## Done when

- [ ] Your report says READY TO SHIP with your own model
- [ ] You can explain every row of it
- [ ] Your design note fits on one page

## Troubleshooting

| Error | Fix |
| --- | --- |
| `ingest` fails with `Connection refused` | Start the supplier API (lab 13, step 1) |
| `dbt` fails | Run `dbt build` in lab 16 by hand and read the error |
| `evals` below 80% | Small models vary: rerun; if it stays low, try a bigger model |
| A step passes alone but fails here | Run `python run_capstone.py --from <step>` to see it in context |
