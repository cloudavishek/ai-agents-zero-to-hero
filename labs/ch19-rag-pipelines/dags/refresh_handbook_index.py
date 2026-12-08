"""Keep the handbook index fresh: every night, and whenever someone publishes a handbook change.

Copy (or symlink) this file into your Airflow DAGs folder from Chapter 15.
"""
import sys
from pathlib import Path

import pendulum
from airflow.sdk import Asset, dag, task
from airflow.timetables.assets import AssetOrTimeSchedule
from airflow.timetables.trigger import CronTriggerTimetable

LAB = Path(__file__).resolve().parents[1]
HANDBOOK = Asset("chai_chips/docs/handbook")      # a publishing job can emit this asset


@dag(schedule=AssetOrTimeSchedule(                       # whichever comes first:
         timetable=CronTriggerTimetable("0 2 * * *", timezone="Asia/Kolkata"),   # 02:00 nightly
         assets=[HANDBOOK]),                                                       # or a new handbook
     start_date=pendulum.datetime(2026, 12, 1, tz="Asia/Kolkata"),
     catchup=False, default_args={"retries": 2}, tags=["chai-chips", "rag"])
def refresh_handbook_index():

    @task
    def refresh() -> None:
        sys.path.insert(0, str(LAB / "solution"))
        import refresh_index
        refresh_index.refresh()

    refresh()


refresh_handbook_index()
