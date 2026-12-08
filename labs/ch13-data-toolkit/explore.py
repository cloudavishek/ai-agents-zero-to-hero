"""Query the Parquet lake with DuckDB: plain SQL over files, no database server.

    python explore.py
"""
from pathlib import Path

import duckdb

LAKE = Path(__file__).resolve().parent / "lake" / "raw" / "orders"
con = duckdb.connect()
con.execute(f"CREATE VIEW orders AS SELECT * FROM read_parquet('{LAKE}/**/*.parquet', hive_partitioning = true)")

print("Revenue per day, with a running total and a 3-day moving average:")
print(con.sql("""
    SELECT day,
           SUM(amount)                                          AS revenue,
           SUM(SUM(amount)) OVER (ORDER BY day)                 AS running_total,
           ROUND(AVG(SUM(amount)) OVER (ORDER BY day
                 ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)  AS moving_avg_3d
    FROM orders WHERE status = 'paid'
    GROUP BY day ORDER BY day"""))

print("Best-selling product per store (window function: RANK):")
print(con.sql("""
    SELECT store, product, units FROM (
        SELECT store, product, SUM(qty) AS units,
               RANK() OVER (PARTITION BY store ORDER BY SUM(qty) DESC) AS rnk
        FROM orders GROUP BY store, product)
    WHERE rnk = 1 ORDER BY store"""))
