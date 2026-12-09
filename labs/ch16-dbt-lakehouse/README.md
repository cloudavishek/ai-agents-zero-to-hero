# Lab Ticket CH16: Bronze to gold with dbt

**Time:** about 75 minutes · **Needs:** Laptop Setup Part 16 (`pip install -c constraints.txt dbt-duckdb "pyiceberg[sql-sqlite,pyarrow]"`) and the Chapter 13 lake

The dbt project `chai_chips/` builds bronze (a view over the ch13 Parquet lake), silver (`slv_orders`: one row per order, cleaned) and gold (`fct_daily_sales`, with an enforced contract) in `lakehouse.duckdb`.

```bash
cd labs/ch16-dbt-lakehouse
dbt build --project-dir chai_chips --profiles-dir chai_chips      # PASS=12
python export_iceberg.py                                           # Iceberg snapshots + time travel
```

## Tasks

1. Run `dbt build`. Query each layer: `duckdb lakehouse.duckdb "select * from fct_daily_sales limit 5"` (or from Python).
2. Add `models/gold/fct_product_sales.sql` (units and revenue per product per day) with `unique`-style and `not_null` tests.
3. Break silver: change `lower(status)` to `upper(status)`. Which test fails? Put it back.
4. Run `export_iceberg.py` and read the snapshot list and time-travel result.
5. `dbt docs generate --project-dir chai_chips --profiles-dir chai_chips` and look at `chai_chips/target/catalog.json`.
6. **Security checklist:** which layer may dashboards read? Which columns would you hide from an agent?

## Done when

Your new gold model builds and tests pass, and you can read an old Iceberg snapshot.
