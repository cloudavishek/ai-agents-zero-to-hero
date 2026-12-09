# Lab Ticket CH13: Supplier API to Parquet lake

**Time:** about 60 minutes · **Needs:** Laptop Setup Part 13 (`pip install -c constraints.txt duckdb polars pyarrow requests`)

A pretend supplier API serves a week of Chai & Chips orders, 100 per page. Fetch every page, save the orders as Parquet partitioned by day, and query the lake with DuckDB. Every later Part 3 and Part 4 lab reads this lake.

```bash
cd labs/ch13-data-toolkit
python supplier_api.py            # terminal 2: leave it running (http://127.0.0.1:8765)
python solution/ingest.py         # terminal 1
python explore.py
```

## Tasks

1. **Paginate.** Write `fetch_pages()` in `starter/ingest.py` (TODO), then run `python starter/ingest.py`.
2. **Look at the lake.** `lake/raw/orders/` should hold seven `day=...` folders.
3. **Window functions.** Run `explore.py`, then add a query: each store's share of revenue per day.
4. **Page size.** Run with `--page-size 10`. Same row count?
5. **Security checklist:** what does the API return that you don't need? Is anything personal in the lake? Who can read the `lake/` folder?

## Done when

Seven day folders exist and your share-of-revenue query works.
