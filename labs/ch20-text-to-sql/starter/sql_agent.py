"""STARTER: uses starter/sql_guard.py. Finish its TODOs. Ask the lakehouse in plain English: a text-to-SQL agent with guard rails.

    python sql_agent.py "Which store had the highest revenue on 5 December?"
    python sql_agent.py "Delete the sales table"
    python sql_agent.py "List customer emails"

Graph:  write_sql -> check -> run -> answer
                ^        |      |
                +--------+------+   (rejected or failed: try again, at most 3 times)
"""
import json
import os
import re
import sys
from pathlib import Path
from typing import TypedDict

import duckdb
import yaml
from langgraph.graph import END, START, StateGraph

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from llm import MODEL, client               # noqa: E402
from sql_guard import ALLOWED_TABLES, Rejected, check_sql   # noqa: E402

LAKEHOUSE = HERE.parents[1] / "ch16-dbt-lakehouse" / "lakehouse.duckdb"
DBT_MODELS = HERE.parents[1] / "ch16-dbt-lakehouse" / "chai_chips" / "models"
MAX_TRIES = 3


def schema_context(only: list[str] | None = None) -> str:
    """Tables, columns and the descriptions people wrote in dbt (Chapter 16). Allowed tables only.

    only: if given (from schema_retriever), show just these tables.
    """
    docs = {}
    for yml in DBT_MODELS.rglob("*.yml"):
        for m in (yaml.safe_load(yml.read_text()) or {}).get("models", []):
            docs[m["name"]] = (m.get("description", ""),
                               {c["name"]: c.get("description", "") for c in m.get("columns", [])})
    con = duckdb.connect(str(LAKEHOUSE), read_only=True)
    rows = con.sql("select table_name, column_name, data_type from information_schema.columns "
                   "order by table_name, ordinal_position").fetchall()
    con.close()
    lines, current = [], None
    for table, col, dtype in rows:
        if table not in ALLOWED_TABLES or (only is not None and table not in only):
            continue
        if table != current:
            lines.append(f"\nTABLE {table}: {docs.get(table, ('', {}))[0]}")
            current = table
        note = docs.get(table, ("", {}))[1].get(col, "")
        lines.append(f"  {col} {dtype}" + (f"  -- {note}" if note else ""))
    return "\n".join(lines)


class State(TypedDict, total=False):
    question: str
    sql: str
    error: str
    tries: int
    rows: list
    columns: list
    answer: str


SYSTEM = ("You write DuckDB SQL for the Chai & Chips lakehouse. Use only these tables and columns:\n"
          "{schema}\n\nRules: one SELECT statement. Dates look like DATE '2026-12-05'. "
          "Reply with JSON only: {{\"sql\": \"...\"}}")


def json_field(reply: str, key: str, default=None):
    """The value of `key` in the first {...} in a model reply, or `default`. Never crashes on a bad reply."""
    match = re.search(r"\{.*\}", reply, re.S)
    if not match:
        return default
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return default
    return data.get(key, default) if isinstance(data, dict) else default


def write_sql(state: State) -> State:
    user = f"Question: {state['question']}"
    if state.get("error"):
        user += f"\n\nPrevious attempt failed.\nSQL: {state['sql']}\nERROR: {state['error']}\nFix it."
    only = None
    if os.getenv("SCHEMA_TOP_K"):                  # section 5: retrieve the schema first
        from schema_retriever import relevant_tables
        only = relevant_tables(state["question"], int(os.environ["SCHEMA_TOP_K"]))
    reply = client().chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM.format(schema=schema_context(only))},
                  {"role": "user", "content": user}]).choices[0].message.content
    sql = json_field(reply, "sql") or json_field(reply, "query")
    if not isinstance(sql, str):          # JSON without SQL: ask again. Bare text: let the guard judge it
        sql = "" if re.search(r"\{.*\}", reply, re.S) else reply
    print(f"  try {state.get('tries', 0) + 1}: {sql}")
    return {"sql": sql, "tries": state.get("tries", 0) + 1, "error": ""}


def check(state: State) -> State:
    if not state["sql"].strip():
        print("  rejected: no SQL in the reply")
        return {"error": 'REJECTED: No SQL in your reply. Reply with JSON only: {"sql": "..."}'}
    try:
        return {"sql": check_sql(state["sql"])}
    except Rejected as e:
        print(f"  rejected: {e}")
        return {"error": f"REJECTED: {e}"}


def run(state: State) -> State:
    con = duckdb.connect(str(LAKEHOUSE), read_only=True)     # even a sneaky write fails here
    try:
        cur = con.execute(state["sql"])
        return {"columns": [d[0] for d in cur.description], "rows": cur.fetchall()}
    except duckdb.Error as e:
        print(f"  failed: {str(e).splitlines()[0]}")
        return {"error": str(e).splitlines()[0]}
    finally:
        con.close()


def answer(state: State) -> State:
    if state.get("error"):
        return {"answer": f"Sorry, I couldn't answer that safely. Last problem: {state['error']}"}
    table = "\n".join([" | ".join(state["columns"])] + [" | ".join(map(str, r)) for r in state["rows"][:20]])
    reply = client().chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": "Answer the question from the query result only. "
                   "Be brief and mention the numbers."},
                  {"role": "user", "content": f"Question: {state['question']}\nSQL: {state['sql']}\nResult:\n{table}"}])
    return {"answer": reply.choices[0].message.content}


def after(state: State) -> str:
    if state.get("error"):
        rejected_for_good = state["error"].startswith("REJECTED: Only")   # a write is never retried
        return "answer" if rejected_for_good or state["tries"] >= MAX_TRIES else "write_sql"
    return "next"


def build():
    g = StateGraph(State)
    for name, fn in [("write_sql", write_sql), ("check", check), ("run", run), ("answer", answer)]:
        g.add_node(name, fn)
    g.add_edge(START, "write_sql")
    g.add_edge("write_sql", "check")
    g.add_conditional_edges("check", after, {"next": "run", "write_sql": "write_sql", "answer": "answer"})
    g.add_conditional_edges("run", after, {"next": "answer", "write_sql": "write_sql", "answer": "answer"})
    g.add_edge("answer", END)
    return g.compile()


def ask(question: str) -> dict:
    return build().invoke({"question": question})


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Which store had the highest revenue on 5 December?"
    out = ask(q)
    print("\nSQL:   ", out.get("sql"))
    print("ANSWER:", out["answer"])
