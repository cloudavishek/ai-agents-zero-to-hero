"""No peeking: build a training set for "will this order be refunded?" without leaking the future.

    python build_training_set.py

Feature: the store's refund rate over the previous days. The trap: computing it
with data from AFTER the order happened. The fix: a point-in-time (ASOF) join.
"""
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
LAKE = HERE.parent / "ch13-data-toolkit" / "lake" / "raw" / "orders"
OUT = HERE / ".state"
OUT.mkdir(exist_ok=True)
con = duckdb.connect()
con.execute(f"CREATE VIEW orders AS SELECT * FROM read_parquet('{LAKE}/**/*.parquet', hive_partitioning = true)")

# A feature table, as a feature pipeline would publish it: one row per store per day,
# stamped with the moment the value became KNOWN (end of that day).
con.execute("""
CREATE TABLE store_features AS
SELECT store,
       CAST(day AS TIMESTAMP) + INTERVAL 1 DAY                         AS feature_time,
       AVG(CASE WHEN status = 'refunded' THEN 1.0 ELSE 0.0 END)         AS refund_rate_day
FROM orders GROUP BY store, day""")

# WRONG: one refund rate per store, computed over the whole week, future included.
leaky = con.sql("""
SELECT o.order_id, o.store, o.created_at, f.refund_rate_all_time AS store_refund_rate,
       (o.status = 'refunded') AS label
FROM orders o JOIN (SELECT store, AVG(refund_rate_day) AS refund_rate_all_time
                    FROM store_features GROUP BY store) f USING (store)""")

# RIGHT: for each order, the latest feature value known BEFORE the order was placed.
point_in_time = con.sql("""
SELECT o.order_id, o.store, o.created_at, f.refund_rate_day AS store_refund_rate,
       f.feature_time, (o.status = 'refunded') AS label
FROM orders o ASOF LEFT JOIN store_features f
  ON o.store = f.store AND o.created_at >= f.feature_time""")

con.execute("CREATE TABLE leaky AS SELECT * FROM leaky")
con.execute("CREATE TABLE pit AS SELECT * FROM point_in_time")
print("First orders of the week. The leaky set 'knows' refund rates from days that hadn't happened yet:")
print(con.sql("""SELECT l.order_id, l.store, l.created_at,
                        ROUND(l.store_refund_rate, 3) AS leaky_rate,
                        ROUND(p.store_refund_rate, 3) AS point_in_time_rate
                 FROM leaky l JOIN pit p USING (order_id) ORDER BY l.created_at LIMIT 5"""))
future = con.execute("""SELECT COUNT(*) FROM pit WHERE feature_time > created_at""").fetchone()[0]
no_history = con.execute("SELECT COUNT(*) FROM pit WHERE feature_time IS NULL").fetchone()[0]
print(f"Point-in-time rows using a feature from the future: {future} (must be 0)")
print(f"Orders with no history yet (first day): {no_history}. Honest: a model can't know yet.")

con.execute(f"COPY pit TO '{OUT / 'training_set.parquet'}' (FORMAT parquet)")
print(f"Wrote {OUT / 'training_set.parquet'}. Version it with: dvc add .state/training_set.parquet")
