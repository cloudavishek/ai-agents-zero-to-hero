# Lab Ticket CH14: Run it twice, get it once

**Time:** about 45 minutes · **Needs:** the Chapter 13 supplier API running

Incremental load with a landing zone, a watermark and an upsert into a DuckDB warehouse (`.state/warehouse.duckdb`).

```bash
cd labs/ch14-pipelines-that-dont-break
python solution/incremental_load.py --now 2026-12-04T23:59
python solution/incremental_load.py --now 2026-12-04T23:59   # nothing new
python solution/incremental_load.py --now 2026-12-09T23:59   # new orders + refunds as updates
```

## Tasks

1. Run the three commands above and read the counts.
2. Run `starter/incremental_load.py` the same way. The second load fails on a duplicate key. Fix it with `INSERT ... ON CONFLICT ... DO UPDATE`.
3. Move the watermark update *above* the upsert, make the upsert fail (e.g. rename a column), and see which orders are lost. Put it back.
4. Delete `.state/` and replay everything from `.state/landing` only (hint: `read_json_auto('.state/landing/*.json')`).
5. **Security checklist:** where do raw files live, and who can read them? How long do you keep them?

## Done when

Any load, run any number of times, gives the same table.
