"""Capstone DAG: whenever Chapter 15's pipeline publishes fresh gold data, refresh
everything Yantra depends on and re-check that it's still safe to serve.

Copy this file (and keep Chapter 15's six_am_pipeline.py) in your Airflow DAGs folder.
"""
from pathlib import Path

import pendulum
from airflow.sdk import Asset, dag, task

LABS = Path(__file__).resolve().parents[2]
GOLD = Asset("chai_chips/gold/fct_daily_sales")          # published by six_am_pipeline


@dag(schedule=[GOLD], start_date=pendulum.datetime(2026, 12, 1, tz="Asia/Kolkata"),
     catchup=False, default_args={"retries": 1}, tags=["chai-chips", "capstone"])
def yantra_after_gold():

    @task.bash(cwd=str(LABS / "ch19-rag-pipelines"))
    def refresh_index() -> str:
        return "python solution/refresh_index.py"

    @task.bash(cwd=str(LABS / "ch23-pii-guardian"))
    def pii_scan() -> str:
        return "python solution/pii_guardian.py"

    @task.bash(cwd=str(LABS / "ch25-evals"))
    def evals() -> str:
        return "python -m pytest -q tests && python run_evals.py"          # non-zero exit = failed task

    @task.bash(cwd=str(LABS / "ch26-security"))
    def attacks() -> str:
        return "python solution/run_attacks.py"

    @task
    def ready_to_serve() -> None:
        print("Index fresh, PII tagged, evals above the bar, attacks held: Yantra may serve today's data.")

    [refresh_index(), pii_scan()] >> evals() >> attacks() >> ready_to_serve()


yantra_after_gold()
