"""The 6 a.m. pipeline: Chai & Chips' daily sales, orchestrated by Apache Airflow 3.

    wait_for_api -> load_orders -> quality_gate -> dbt_build -> daily_report

Every morning at 06:00 IST: fetch yesterday's changes (Chapter 14), check them
(Chapter 17), rebuild bronze/silver/gold (Chapter 16), and write a small report.
Retries handle the flaky parts; the gate stops bad data; the asset tells other
DAGs that fresh gold data exists.
"""
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import pendulum
from airflow.sdk import Asset, dag, task

LABS = Path(__file__).resolve().parents[2]            # .../labs
GOLD = Asset("chai_chips/gold/fct_daily_sales")       # other DAGs can wait for this

default_args = {"retries": 2, "retry_delay": timedelta(minutes=5)}


@dag(schedule="0 6 * * *",
     start_date=pendulum.datetime(2026, 12, 1, tz="Asia/Kolkata"),
     catchup=False, default_args=default_args, tags=["chai-chips", "sales"])
def six_am_pipeline():

    @task(retries=5, retry_delay=timedelta(minutes=2))
    def wait_for_api() -> None:
        """Fail (and retry) until the supplier API answers."""
        import requests
        requests.get("http://localhost:8765/orders", params={"page_size": 1}, timeout=5).raise_for_status()

    @task
    def load_orders(data_interval_end=None) -> str:
        """Incremental, idempotent load up to the end of this run's interval."""
        sys.path.insert(0, str(LABS / "ch14-pipelines-that-dont-break" / "solution"))
        import incremental_load
        now = data_interval_end.in_timezone("Asia/Kolkata").strftime("%Y-%m-%dT%H:%M")
        incremental_load.run(now)
        landed = sorted((LABS / "ch14-pipelines-that-dont-break" / ".state" / "landing").glob("*.json"))
        return str(landed[-1]) if landed else ""

    @task
    def quality_gate(batch: str) -> None:
        """Chapter 17's bouncer. A failed gate fails the task, so nothing downstream runs."""
        if not batch:
            return
        sys.path.insert(0, str(LABS / "ch17-quality-gates" / "solution"))
        import quality_gate as qg
        if not qg.gate(Path(batch)):
            raise ValueError(f"Quality gate stopped batch {batch}")

    @task.bash(cwd=str(LABS / "ch16-dbt-lakehouse"))
    def dbt_build() -> str:
        return "dbt build --project-dir chai_chips --profiles-dir chai_chips"

    @task(outlets=[GOLD])
    def daily_report() -> None:
        import duckdb
        db = LABS / "ch16-dbt-lakehouse" / "lakehouse.duckdb"
        con = duckdb.connect(str(db), read_only=True)
        print(con.sql("SELECT order_day, SUM(revenue) AS revenue FROM fct_daily_sales "
                      "GROUP BY 1 ORDER BY 1 DESC LIMIT 3"))

    batch = load_orders()
    wait_for_api() >> batch
    quality_gate(batch) >> dbt_build() >> daily_report()


pipeline = six_am_pipeline()

if __name__ == "__main__":
    pipeline.test()          # run the whole DAG once, in this process, no scheduler needed
