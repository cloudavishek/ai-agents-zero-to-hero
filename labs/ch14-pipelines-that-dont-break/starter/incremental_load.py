"""STARTER. Run it twice, get it once: an incremental, idempotent order load.

    python incremental_load.py --now 2026-12-04T23:59          # first run: Dec 1-4
    python incremental_load.py --now 2026-12-04T23:59          # again: nothing new
    python incremental_load.py --now 2026-12-08T23:59          # later: new orders AND refunds

The four habits of pipelines that don't break:
  1. LAND RAW FIRST   save exactly what the API returned before touching it
  2. WATERMARK        remember the newest updated_at you've loaded; ask only for newer
  3. UPSERT           insert new orders, update changed ones, never duplicate
  4. IDEMPOTENT       the same run twice leaves the same result
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "ch13-data-toolkit" / "solution"))
from ingest import fetch_pages     # noqa: E402  (Chapter 13's paginated fetcher)

STATE = HERE.parent / ".state" / "starter"
LANDING = STATE / "landing"
WAREHOUSE = STATE / "warehouse.duckdb"

DDL = """
CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR PRIMARY KEY, store VARCHAR, product VARCHAR, qty INTEGER,
    amount DECIMAL(10,2), status VARCHAR, created_at TIMESTAMP, updated_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS watermarks (source VARCHAR PRIMARY KEY, loaded_until TIMESTAMP);
"""


def run(now: str) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    LANDING.mkdir(exist_ok=True)
    con = duckdb.connect(str(WAREHOUSE))
    con.execute(DDL)
    mark = con.execute("SELECT loaded_until FROM watermarks WHERE source = 'orders'").fetchone()
    since = mark[0].isoformat() if mark else ""
    print(f"watermark: {since or '(none: first run)'}  ->  asking the API for changes up to {now}")

    rows = [o for page in fetch_pages(since=since, until=now) for o in page]
    if not rows:
        print("nothing new. (Run it as often as you like: that's idempotency.)")
        return

    # 1. Land raw first: the exact API response, one file per run, never edited.
    raw_file = LANDING / f"orders_{since.replace(':', '') or 'start'}_to_{now.replace(':', '')}.json"
    raw_file.write_text(json.dumps(rows))

    # 2. Upsert from the landed file, so a rerun uses exactly the same input.
    before = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    # TODO (Lab CH14, step 2): this plain INSERT fails on the second run (duplicate key)
    # and can't apply refunds. Make it an upsert: ON CONFLICT (order_id) DO UPDATE SET ...
    con.execute(f"""
        INSERT INTO orders
        SELECT order_id, store, product, qty, amount, status,
               CAST(created_at AS TIMESTAMP), CAST(updated_at AS TIMESTAMP)
        FROM read_json_auto('{raw_file}')""")
    after = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

    # 3. Move the watermark only after the data is safely in.
    newest = max(r["updated_at"] for r in rows)
    con.execute("INSERT OR REPLACE INTO watermarks VALUES ('orders', ?)", [datetime.fromisoformat(newest)])
    print(f"fetched {len(rows)} changes: {after - before} new orders, "
          f"{len(rows) - (after - before)} updates. Table now has {after} orders.")
    refunds = con.execute("SELECT COUNT(*) FROM orders WHERE status = 'refunded'").fetchone()[0]
    print(f"refunded orders so far: {refunds}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", default="2026-12-08T23:59", help="pretend the time is this")
    run(ap.parse_args().now)
