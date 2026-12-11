# Lab CH14: Run it twice, get it once

**Time:** 45 min · **Setup:** [Chapter 14](../../setup/README.md#chapter-14-pipelines-that-dont-break) (nothing new) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** supplier API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs the Chapter 13 supplier API running in terminal 2.

```bash
cd labs/ch14-pipelines-that-dont-break
```

`--now` pretends it's a different moment, so you can replay a week in a minute.

## 1. Three loads

```bash
python solution/incremental_load.py --now 2026-12-04T23:59
python solution/incremental_load.py --now 2026-12-04T23:59
python solution/incremental_load.py --now 2026-12-09T23:59
```

Expect:

```text
fetched 694 changes: 694 new orders, 0 updates. Table now has 694 orders.
...
nothing new. (Run it as often as you like: that's idempotency.)
...
fetched 533 changes: 524 new orders, 9 updates. Table now has 1218 orders.
refunded orders so far: 36
```

The 9 updates are refunds of orders you already had.

## 2. Make it an upsert

Run the starter the same way:

```bash
python starter/incremental_load.py --now 2026-12-04T23:59
python starter/incremental_load.py --now 2026-12-09T23:59
```

The second load fails:

```text
Constraint Error: Duplicate key "order_id: O-00649" violates primary key constraint.
```

Fix TODO step 2 in `starter/incremental_load.py`. Then delete `.state/starter/` and run both commands again.

<details><summary>Answer</summary>

Add to the end of the `INSERT`:

```sql
ON CONFLICT (order_id) DO UPDATE SET
    status = excluded.status, qty = excluded.qty, amount = excluded.amount,
    updated_at = excluded.updated_at
```
</details>

## 3. Move the bookmark last

In `solution/incremental_load.py`, move the watermark update (the `INSERT OR REPLACE INTO watermarks` line) **above** the upsert. Then break the upsert, e.g. rename `qty` to `qtyy`. Delete `.state/`, run the first two loads from step 1, and count the orders.

Which orders are lost? Put both changes back.

<details><summary>Answer</summary>

The first load moves the watermark, then the upsert fails. The next run asks only for changes *after* the watermark, so Dec 1–4 never arrive. Moving the bookmark last means a failed load is simply retried.
</details>

## 4. Replay from landing

Every run saves the raw API reply in `.state/landing/` before loading. Rebuild the table from those files only, with no API calls.

<details><summary>Answer</summary>

Save as `replay.py` in this folder and run it:

```python
import duckdb
con = duckdb.connect(".state/replayed.duckdb")
con.execute("""
    CREATE OR REPLACE TABLE orders AS
    SELECT * EXCLUDE (rn) FROM (
        SELECT order_id, store, product, qty, amount, status,
               CAST(created_at AS TIMESTAMP) AS created_at, CAST(updated_at AS TIMESTAMP) AS updated_at,
               row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) AS rn
        FROM read_json_auto('.state/landing/*.json'))
    WHERE rn = 1""")
print(con.execute("SELECT COUNT(*), COUNT(*) FILTER (WHERE status = 'refunded') FROM orders").fetchone())
```

Expect `(1218, 36)`: the same table as step 1. Keeping the newest version of each order makes file order irrelevant.
</details>

## 5. Security check

Where do the raw files live, and who can read them? How long should you keep them?

## Done when

- [ ] Any load, run any number of times, gives the same table
- [ ] You can rebuild the table from `landing/` alone

## Troubleshooting

| Error | Fix |
| --- | --- |
| `Connection refused` | Start the supplier API (lab 13, step 1) |
| `Duplicate key ... violates primary key` | Expected in step 2 until you add the upsert |
| `IO Error: Could not set lock on file` | Another script has the warehouse open: close it |
