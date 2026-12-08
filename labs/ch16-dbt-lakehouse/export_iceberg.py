"""Publish the gold table as an Apache Iceberg table, then time-travel through it.

    python export_iceberg.py          # run after: dbt build --project-dir chai_chips --profiles-dir chai_chips

Iceberg is an open table format: Parquet files plus metadata that adds versions
(snapshots), safe concurrent writes and schema changes. Spark, Trino, DuckDB,
Snowflake and others can all read the same table.
"""
from pathlib import Path

import duckdb
import pyarrow.compute as pc
from pyiceberg.catalog.sql import SqlCatalog

HERE = Path(__file__).resolve().parent
WAREHOUSE = HERE / ".state" / "iceberg"
WAREHOUSE.mkdir(parents=True, exist_ok=True)

# A tiny catalog in a SQLite file. In production: AWS Glue, Nessie, Polaris, Unity...
catalog = SqlCatalog("chai_chips", uri=f"sqlite:///{WAREHOUSE / 'catalog.db'}",
                     warehouse=f"file://{WAREHOUSE}")
catalog.create_namespace_if_not_exists("gold")

gold = duckdb.connect(str(HERE / "lakehouse.duckdb"), read_only=True) \
             .sql("SELECT * FROM fct_daily_sales ORDER BY order_day, store").arrow()
gold = gold.read_all() if hasattr(gold, "read_all") else gold    # newer DuckDB returns a reader

if catalog.table_exists("gold.daily_sales"):
    catalog.drop_table("gold.daily_sales")                         # fresh table for the lab
table = catalog.create_table("gold.daily_sales", schema=gold.schema)

cutoff = gold["order_day"][10]
table.append(gold.filter(pc.less_equal(gold["order_day"], cutoff)))   # snapshot 1: first days
table.append(gold.filter(pc.greater(gold["order_day"], cutoff)))      # snapshot 2: the rest

snaps = table.snapshots()
print(f"Table gold.daily_sales has {len(snaps)} snapshots:")
for s in snaps:
    rows = table.scan(snapshot_id=s.snapshot_id).to_arrow().num_rows
    print(f"  snapshot {s.snapshot_id}: {rows} rows")
print(f"\nToday: {table.scan().to_arrow().num_rows} rows. "
      f"Time travel: {table.scan(snapshot_id=snaps[0].snapshot_id).to_arrow().num_rows} rows as of the first snapshot.")
print(f"Files live under {WAREHOUSE}")
