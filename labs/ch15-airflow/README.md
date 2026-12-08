# Lab Ticket CH15: The 6 a.m. pipeline

**Time:** about 75 minutes · **Needs:** Laptop Setup Part 15, the Chapter 13 supplier API running, and labs 14, 16 and 17

`dags/six_am_pipeline.py` runs at 06:00 India time: wait for the API → incremental load (ch14) → quality gate (ch17) → `dbt build` (ch16) → daily report, which publishes the asset `chai_chips/gold/fct_daily_sales`.

## Install Airflow in its own environment

Airflow 3 runs on Linux and macOS. **On Windows, run everything below inside WSL2** (`wsl --install`, then open Ubuntu).

```bash
# from the repo root
python -m venv .venv-airflow && source .venv-airflow/bin/activate
pip install "apache-airflow>=3.1,<4" dbt-duckdb duckdb polars pyarrow requests pyyaml
export AIRFLOW_HOME=$PWD/labs/ch15-airflow/.state/airflow
export AIRFLOW__CORE__DAGS_FOLDER=$PWD/labs/ch15-airflow/dags
export AIRFLOW__CORE__LOAD_EXAMPLES=False
airflow db migrate
```

## Run it once, without the scheduler

```bash
airflow dags reserialize
python labs/ch15-airflow/dags/six_am_pipeline.py      # dag.test(): every task, one process
```

## Run it for real

```bash
airflow standalone      # UI on http://localhost:8080, login printed in the terminal
```

## Tasks

1. Run `dag.test()` once; every task should succeed.
2. In the UI, trigger the DAG and open the Graph view.
3. Stop the supplier API and trigger again. Watch `wait_for_api` retry, then start the API.
4. Copy `../ch17-quality-gates/batches/bad_batch.json` into `../ch14-pipelines-that-dont-break/.state/landing/` with a newer name and rerun: the gate stops the line.
5. Backfill: `airflow backfill create --dag-id six_am_pipeline --from-date 2026-12-01 --to-date 2026-12-03`.
6. **Security checklist:** where would an API key go (Airflow connection or env var, never in the DAG)? Who can trigger DAGs in the UI?

## Done when

You can explain every box and arrow in the Graph view, and a bad batch stops the line.

**Tested with:** Airflow 3.4 on Linux via `dag.test()`. The UI and backfill steps are untested here; tell us if they misbehave.
