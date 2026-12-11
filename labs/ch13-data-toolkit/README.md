# Lab CH13: Supplier API to Parquet lake

**Time:** 60 min · **Setup:** [Chapter 13](../../setup/README.md#chapter-13-the-data-toolkit) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** supplier API (you start it in this lab)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

A pretend supplier API serves a week of orders, 100 per page. You fetch every page, save the orders as Parquet (one folder per day), and query them with DuckDB. Every later Part 3 and Part 4 lab reads this lake.

## 1. Start the API

Terminal 2, from the repo root:

```bash
python labs/ch13-data-toolkit/supplier_api.py
```

Leave it running for all of Part 3 (it serves http://127.0.0.1:8765).

## 2. Fill the lake

Terminal 1:

```bash
cd labs/ch13-data-toolkit
python solution/ingest.py
```

Expect `Wrote 1218 orders into 7 day partitions under .../lake/raw/orders`. Look inside `lake/raw/orders/`: seven `day=2026-12-0N` folders.

## 3. Write the paginator

Finish `fetch_pages()` in `starter/ingest.py` (TODO step 3): a generator that yields one page at a time.

```bash
python starter/ingest.py
```

Same message as step 2: 1218 orders.

<details><summary>Answer</summary>

```python
page = 1
while page:
    r = requests.get(API, params={"since": since, "until": until,
                                  "page": page, "page_size": page_size}, timeout=10)
    r.raise_for_status()
    body = r.json()
    yield body["orders"]
    page = body["next_page"]
```

The solution also retries each page up to 3 times (Chapter 5).
</details>

## 4. Query the lake

```bash
python explore.py
```

Expect two tables: revenue per day with a running total and a 3-day moving average, then the best-selling product per store.

Now add a query to `explore.py`: each store's **share of revenue per day**.

<details><summary>Answer</summary>

```python
print(con.sql("""
    SELECT day, store, SUM(amount) AS revenue,
           ROUND(100 * SUM(amount) / SUM(SUM(amount)) OVER (PARTITION BY day), 1) AS share_pct
    FROM orders WHERE status = 'paid'
    GROUP BY day, store ORDER BY day, store"""))
```

First rows: `2026-12-01 | Indiranagar | 5350.0 | 40.9`.
</details>

## 5. Page size

```bash
python solution/ingest.py --page-size 10
```

Still 1218 orders? (122 requests instead of 13.)

## 6. Security check

What does the API return that you don't need? Is anything personal in the lake? Who can read the `lake/` folder?

## Done when

- [ ] Seven day folders in `lake/raw/orders/`
- [ ] Your share-of-revenue query works
- [ ] The supplier API is still running in terminal 2

## Troubleshooting

| Error | Fix |
| --- | --- |
| `ConnectionError` / `Connection refused` | The API isn't running: step 1 |
| `Address already in use` (port 8765) | The API is already running in another terminal; use that one |
| `No files found that match the pattern` | Run step 2 first |
| `NotImplementedError: Write fetch_pages()` | Step 3 isn't finished |
