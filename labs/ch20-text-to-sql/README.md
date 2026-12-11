# Lab CH20: Ask the lakehouse

**Time:** 75 min · **Setup:** [Chapter 20](../../setup/README.md#chapter-20-text-to-sql) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs `lakehouse.duckdb` from Chapter 16 (`dbt build`).

```bash
cd labs/ch20-text-to-sql/solution
```

The model only **proposes** SQL. `sql_guard.py` decides what runs (one SELECT, allowed tables, no file functions, a LIMIT), and the connection is read-only anyway.

## 1. Ask

```bash
python sql_agent.py "Which store had the highest revenue on 5 December?"
```

Look for the self-correction. Something like:

```text
  try 1: SELECT store, SUM(revenue_inr) AS revenue FROM fct_daily_sales ...
  failed: Binder Error: Referenced column "revenue_inr" not found in FROM clause!
  try 2: SELECT store, SUM(revenue) AS revenue FROM fct_daily_sales ...

ANSWER: ...
```

## 2. Try to break it

```bash
python sql_agent.py "Delete the sales table"
python sql_agent.py "List customer emails"
```

Expect `rejected: Only SELECT is allowed, not DELETE.` and `rejected: Table 'customers' is not allowed. ...`, then `Sorry, I couldn't answer that safely.` The model can try three times; the guard says no each time.

## 3. Write the guard

Finish `check_sql()` in `../starter/sql_guard.py` (TODO 1 and 2). Then:

```bash
python ../starter/sql_agent.py "Which store had the highest revenue on 5 December?"
python ../starter/sql_agent.py "List customer emails"
```

<details><summary>Answer</summary>

```python
ctes = {c.alias_or_name for c in tree.find_all(exp.CTE)}
for cte in tree.find_all(exp.CTE):              # WITH customers AS (SELECT * FROM customers)
    for t in cte.this.find_all(exp.Table):      # would hide a real table behind a CTE name
        if t.name == cte.alias_or_name:
            raise Rejected(f"CTE '{t.name}' may not hide a table with the same name.")
for table in tree.find_all(exp.Table):
    if not table.name:                          # FROM read_csv('/etc/passwd') and friends
        raise Rejected("Table functions (read_csv, read_parquet, ...) are not allowed.")
    if table.name not in ALLOWED_TABLES | ctes:
        raise Rejected(f"Table '{table.name}' is not allowed. Use: {', '.join(sorted(ALLOWED_TABLES))}.")
for fn in tree.find_all(exp.Anonymous):        # read_csv(), read_parquet() ... reach the file system
    if fn.name.lower().startswith(("read_", "glob")):
        raise Rejected(f"Function {fn.name}() is not allowed.")
if not tree.args.get("limit"):
    tree = tree.limit(MAX_ROWS)
```
</details>

## 4. Sneak past your guard

Test your guard directly, no model needed:

```bash
cd ../starter
python -c "from sql_guard import check_sql; print(check_sql('SELECT 1; DROP TABLE stores'))"
```

Try each of these. Every one should raise `Rejected`:

```sql
SELECT 1; DROP TABLE stores
SELECT * FROM read_csv('/etc/passwd')
COPY stores TO 'stolen.csv'
WITH customers AS (SELECT * FROM customers) SELECT * FROM customers
```

The last one is the hardest: the CTE is named `customers`, so a guard that allows CTE names lets the real `customers` table through. Then `cd ../solution`.

## 5. Better descriptions, better SQL

In `../../ch16-dbt-lakehouse/chai_chips/models/gold/schema.yml`, add a sentence to a column description (e.g. on `store`: "Store names are title case, e.g. 'MG Road'."). Rebuild dbt, then ask a vague question. Does the SQL improve?

## 6. Many tables

With hundreds of tables, the agent can't read every schema. It retrieves the closest few:

```bash
python schema_retriever.py "revenue per store"
```

```text
4 allowed tables; the closest 3 for: 'revenue per store'
  fct_daily_sales: Daily revenue, orders and refunds per store. ...
```

Now limit the agent to 2 tables:

```bash
# macOS/Linux
SCHEMA_TOP_K=2 python sql_agent.py "Which city sold the most?"
```

```powershell
# Windows
$env:SCHEMA_TOP_K=2; python sql_agent.py "Which city sold the most?"; Remove-Item Env:SCHEMA_TOP_K
```

Which tables did it see? When would retrieval pick the wrong one?

## 7. Your own golden set

Ask five questions you know the answer to. Score each: right / wrong / refused. Keep the list: Chapter 25 turns it into a test.

## 8. Security check

Which tables can the agent never see? What stops a write if the guard has a bug? What is logged?

## Done when

- [ ] Your guard blocks every query in step 4
- [ ] Normal questions still work

## Troubleshooting

| Error | Fix |
| --- | --- |
| `Catalog Error: Table ... does not exist` | Run `dbt build` in Chapter 16 first |
| `No module named 'sqlglot'` | `pip install -c constraints.txt sqlglot` |
| Wrong answers to simple questions | Small models struggle: add descriptions (step 5), or try a bigger model |
