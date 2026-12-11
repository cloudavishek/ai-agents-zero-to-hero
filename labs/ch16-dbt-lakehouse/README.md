# Lab CH16: Bronze to gold with dbt

**Time:** 75 min · **Setup:** [Chapter 16](../../setup/README.md#chapter-16-dbt-and-iceberg) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** nothing

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs the Chapter 13 lake (`../ch13-data-toolkit/lake/`).

```bash
cd labs/ch16-dbt-lakehouse
```

The dbt project `chai_chips/` builds three layers in `lakehouse.duckdb`:

| Layer | Model | What it is |
| --- | --- | --- |
| Bronze | `brz_orders` | A view over the Parquet lake |
| Silver | `slv_orders` | One row per order (latest version), cleaned |
| Gold | `fct_daily_sales` | Revenue, orders, refunds per store per day, with an enforced contract |

## 1. Build

```bash
dbt build --project-dir chai_chips --profiles-dir chai_chips
```

Expect `Done. PASS=12 WARN=0 ERROR=0 SKIP=0 ... TOTAL=12`.

## 2. Look at gold

```bash
python -c "import duckdb; print(duckdb.connect('lakehouse.duckdb', read_only=True).sql('select * from fct_daily_sales order by order_day limit 5'))"
```

Columns: `order_day | store | city | orders | revenue | refunds`.

## 3. Add a gold model

Add `chai_chips/models/gold/fct_product_sales.sql`: units and paid revenue per product per day. Add `not_null` tests and a test that each product appears once per day. Build again.

Expect `PASS=16`.

<details><summary>Answer</summary>

`chai_chips/models/gold/fct_product_sales.sql`:

```sql
select
    order_day,
    product,
    sum(case when status = 'paid' then qty else 0 end)    as units,
    sum(case when status = 'paid' then amount else 0 end) as revenue
from {{ ref('slv_orders') }}
group by 1, 2
```

At the end of `chai_chips/models/gold/schema.yml`:

```yaml
  - name: fct_product_sales
    description: "Units and paid revenue per product per day."
    columns:
      - name: order_day
        data_tests: [not_null]
      - name: product
        data_tests: [not_null]
```

`chai_chips/tests/one_row_per_day_and_product.sql` (copy the store version):

```sql
select order_day, product, count(*) as n
from {{ ref('fct_product_sales') }}
group by 1, 2
having count(*) > 1
```
</details>

## 4. Break silver

In `chai_chips/models/silver/slv_orders.sql`, change `lower(status)` to `upper(status)`. Build. Which test fails, and what's skipped?

<details><summary>Answer</summary>

`accepted_values_slv_orders_status__paid__refunded` fails (`PAID` isn't `paid`). Everything downstream of silver is skipped: bad data never reaches gold.
</details>

Put it back and build again.

## 5. Iceberg

```bash
python export_iceberg.py
```

Expect:

```text
Table gold.daily_sales has 2 snapshots:
  snapshot ...: 12 rows
  snapshot ...: 21 rows

Today: 21 rows. Time travel: 12 rows as of the first snapshot.
```

## 6. Docs

```bash
dbt docs generate --project-dir chai_chips --profiles-dir chai_chips
```

Open `chai_chips/target/catalog.json`: every table and column, with types. Chapter 20's agent reads this kind of metadata.

## 7. Security check

Which layer may dashboards read? Which columns would you hide from an agent?

## Done when

- [ ] Your new gold model builds and its tests pass
- [ ] You read an old Iceberg snapshot

## Troubleshooting

| Error | Fix |
| --- | --- |
| `dbt: command not found` | Activate `.venv`; redo setup Chapter 16 |
| `No files found that match the pattern` | Build the Chapter 13 lake first |
| `Could not set lock on file lakehouse.duckdb` | Another script has it open: close it |
| `seeds` not found | Run `dbt seed --project-dir chai_chips --profiles-dir chai_chips` once |
