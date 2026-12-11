# Lab CH15: The 6 a.m. pipeline

**Time:** 75 min · **Setup:** [Chapter 15](../../setup/README.md#chapter-15-apache-airflow) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** supplier API · Airflow (you start it in this lab)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs: the supplier API running (lab 13), and labs 14, 16 and 17 done once.

`dags/six_am_pipeline.py` runs at 06:00 India time:

```text
wait_for_api -> load_orders (ch14) -> quality_gate (ch17) -> dbt_build (ch16) -> daily_report
```

`daily_report` publishes the asset `chai_chips/gold/fct_daily_sales`, which other DAGs can wait for (Chapter 19).

## 1. Install Airflow in its own environment

**Windows:** do everything in this lab inside WSL2 (setup Chapter 15). In Ubuntu, your repo is under `/mnt/c/...`, e.g. `cd /mnt/c/Users/you/code/ai-agents-zero-to-hero`. First time only: `sudo apt install -y python3-venv python3-pip`.

From the repo root:

```bash
python3 -m venv .venv-airflow && source .venv-airflow/bin/activate
pip install "apache-airflow>=3.1,<4" dbt-duckdb duckdb polars pyarrow requests pyyaml
export AIRFLOW_HOME=$PWD/labs/ch15-airflow/.state/airflow
export AIRFLOW__CORE__DAGS_FOLDER=$PWD/labs/ch15-airflow/dags
export AIRFLOW__CORE__LOAD_EXAMPLES=False
airflow db migrate
```

The three `export` lines last for this terminal only. In a new terminal, activate `.venv-airflow` and run them again.

## 2. Run it once, no scheduler

```bash
airflow dags reserialize
python labs/ch15-airflow/dags/six_am_pipeline.py
```

`dag.test()` runs every task in one process, with a lot of log output. Each task logs `new_state=success`, and the last line is:

```text
DagRun Finished: dag_id=six_am_pipeline, ... state=success, ...
```

## 3. The UI

```bash
airflow standalone
```

Open http://localhost:8080 and log in with the user and password printed in the terminal. Find `six_am_pipeline`, trigger it (▶), and open the **Graph** view.

## 4. Retries

Stop the supplier API (Ctrl+C in its terminal) and trigger the DAG again. `wait_for_api` goes yellow (up for retry). Start the API again: the next retry succeeds and the run carries on.

## 5. A bad batch stops the line

The load hands the newest landed file to the gate. Plant a bad one:

```bash
cp labs/ch17-quality-gates/batches/bad_batch.json \
   labs/ch14-pipelines-that-dont-break/.state/landing/orders_zzz_bad.json
```

Trigger the DAG. `quality_gate` fails with `Quality gate stopped batch ...`; `dbt_build` and `daily_report` never run. Then remove the file:

```bash
rm labs/ch14-pipelines-that-dont-break/.state/landing/orders_zzz_bad.json
```

## 6. Backfill

```bash
airflow backfill create --dag-id six_am_pipeline --from-date 2026-12-01 --to-date 2026-12-03
```

Three runs, one per day. Why is the second and third load quick?

<details><summary>Answer</summary>

The load is incremental: each run asks the API only for changes after the watermark. Re-running a day that's already loaded changes nothing.
</details>

## 7. Security check

Where would an API key go? (An Airflow connection or an environment variable, never in the DAG file.) Who can trigger DAGs in the UI?

## Done when

- [ ] `dag.test()` ends in `state=success`
- [ ] You can explain every box and arrow in the Graph view
- [ ] A bad batch stops the line

## Troubleshooting

| Error | Fix |
| --- | --- |
| `airflow: command not found` | Activate `.venv-airflow` |
| The DAG isn't in the UI | Run the three `export` lines in this terminal, then `airflow dags reserialize` |
| `wait_for_api` keeps retrying | Start the supplier API (lab 13, step 1) |
| `No such file ... lake` in `dbt_build` | Run lab 13 and lab 16 once first |
| Lots of `MissingGreenlet` messages after `dag.test()` | Harmless noise at exit; check for `state=success` |

Tested with Airflow 3.4 on Linux using `dag.test()`. The UI, retry and backfill steps haven't been run yet; tell us if they misbehave.
