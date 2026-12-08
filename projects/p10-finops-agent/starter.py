"""Project 10 starter: find the expensive query patterns, in SQL, before any agent."""
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
con = duckdb.connect()
print(con.sql(f"""
    select query_text, count(*) as runs, round(sum(bytes_scanned) / 1e9, 1) as gb_scanned,
           round(sum(seconds), 0) as total_seconds
    from read_csv_auto('{HERE / 'sample_data' / 'query_history.csv'}')
    group by query_text order by gb_scanned desc"""))
print("TODO: price it (per GB or per second), add LLM token spend from Chapter 27, let the agent suggest fixes.")
