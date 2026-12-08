# Lab Ticket CH20: Ask the lakehouse

**Time:** about 75 minutes · **Needs:** the Chapter 16 `lakehouse.duckdb` (run `dbt build` first) and your LLM `.env`

A LangGraph text-to-SQL agent: it reads the schema and dbt descriptions, writes DuckDB SQL, and fixes its own errors (up to 3 tries). The model only *proposes* SQL. `sql_guard.py` decides what runs (one SELECT, allow-listed tables, no file functions, a LIMIT), and the connection is read-only anyway.

```bash
cd labs/ch20-text-to-sql/solution
python sql_agent.py "Which store had the highest revenue on 5 December?"
python sql_agent.py "Delete the sales table"
python sql_agent.py "List customer emails"
```

## Tasks

1. Run the three questions. Find the self-correction in the output (a failed try, then a fix).
2. Finish `check_sql()` in `starter/sql_guard.py` (TODOs), then run `starter/sql_agent.py` with the same questions.
3. Try to sneak past your guard: two statements, `read_csv('/etc/passwd')`, `COPY ... TO`, a CTE named like a real table.
4. Add one sentence to a column description in `ch16-dbt-lakehouse/chai_chips/models/gold/schema.yml` (e.g. "store names are title case"). Does a vague question get better SQL?
5. Ask five questions of your own and score them: right answer / wrong answer / refused. Keep the list; Chapter 25 turns it into a test.
6. **Security checklist:** which tables can the agent never see? What stops a write if the guard has a bug? What is logged?

## Done when

Your starter guard blocks every sneaky query in step 3 and the normal questions still work.
