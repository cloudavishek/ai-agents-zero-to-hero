"""Project 5 starter: let sqlglot translate first; the LLM only fills the gaps."""
from pathlib import Path

import sqlglot

HERE = Path(__file__).resolve().parent
for f in sorted((HERE / "sample_data" / "legacy").glob("*.sql")):
    sql = f.read_text()
    body = sql[sql.upper().find("SELECT"):sql.upper().rfind("END")]
    first = body.split(";")[0]
    try:
        print(f"{f.name}:\n{sqlglot.transpile(first, read='tsql', write='duckdb', pretty=True)[0]}\n")
    except sqlglot.errors.ParseError as e:
        print(f"{f.name}: sqlglot could not parse ({e}); this is where the LLM helps.")
print("TODO: run old and new on the same data and diff the results before anyone trusts the rewrite.")
