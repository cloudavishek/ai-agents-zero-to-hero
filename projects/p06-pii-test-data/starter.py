"""Project 6 starter: load the fake CRM, then reuse Chapter 23's guardian on it."""
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
con = duckdb.connect(str(HERE / "crm.duckdb"))
con.execute(f"create or replace table customers as select * from read_csv_auto('{HERE / 'sample_data' / 'crm.csv'}')")
print(con.sql("describe customers"))
print("TODO: point labs/ch23-pii-guardian/solution/pii_guardian.py at crm.duckdb, then generate a synthetic copy.")
