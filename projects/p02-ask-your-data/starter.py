"""Project 2 starter: the sales data in DuckDB, ready for Chapter 20's agent."""
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
con = duckdb.connect(str(HERE / "warehouse.duckdb"))
con.execute(f"create or replace table fct_sales as select * from read_csv_auto('{HERE / 'sample_data' / 'sales.csv'}')")
print(con.sql("select store, sum(revenue) as revenue from fct_sales group by store order by revenue desc"))
print("TODO: describe fct_sales in a schema.yml, point Chapter 20's agent at warehouse.duckdb, add charts.")
