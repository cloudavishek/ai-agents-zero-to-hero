"""STARTER. A locked-down MCP server for the Chai & Chips sales mart.

Any MCP client (LangChain, Claude Code, an IDE...) can use these tools. The
server, not the client, enforces the rules:

  LEAST PRIVILEGE  only three tables; customers (personal data) is invisible
  READ-ONLY        the database is opened read-only; only single SELECT statements
  LIMITS           at most 200 rows per query, and queries are stopped if they run too long
  AUDIT            every call is written to .state/audit.jsonl

Runs over stdio (a local process the client starts). For a shared HTTP server,
add OAuth 2.1 authorization as the MCP specification describes (Chapter 12).

    python sales_mart_server.py        # normally started by a client, not by hand
"""
import json
import re
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.mcpserver import MCPServer          # the official MCP Python SDK (v2)

HERE = Path(__file__).resolve().parent.parent
DB = HERE / ".state" / "sales_mart.db"
AUDIT = HERE / ".state" / "audit.jsonl"
ALLOWED = {"sales", "products", "stores"}
MAX_ROWS = 200
MAX_SECONDS = 5

mcp = MCPServer("chai-chips-sales-mart", log_level="WARNING")


def audit(tool: str, args: dict, ok: bool, detail: str) -> None:
    with AUDIT.open("a") as f:
        f.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "tool": tool, "args": args, "ok": ok, "detail": detail}) + "\n")


def authorizer(action, arg1, arg2, dbname, source):
    """The real lock: SQLite itself refuses to read any table that isn't allowed."""
    if action == sqlite3.SQLITE_READ:
        return sqlite3.SQLITE_OK if arg1 in ALLOWED else sqlite3.SQLITE_DENY
    if action == sqlite3.SQLITE_PRAGMA:
        return sqlite3.SQLITE_OK if arg1 == "table_info" else sqlite3.SQLITE_DENY
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY                                   # everything else: no


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)        # read-only at the database level
    db.set_authorizer(authorizer)                                # and table-level permissions
    deadline = time.monotonic() + MAX_SECONDS
    db.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)   # stop runaway queries
    return db


def check_sql(sql: str) -> str | None:
    """Friendly early checks with clear messages. NOT the security boundary: the
    read-only connection and the authorizer are. Text checks like these can be fooled."""
    s = sql.strip().rstrip(";")
    if ";" in s:
        return "only one statement is allowed"
    if not re.match(r"(?is)^\s*(select|with)\b", s):
        return "only SELECT queries are allowed"
    tables = {t.lower() for t in re.findall(r"(?i)\b(?:from|join)\s+([a-z_][a-z0-9_]*)", s)}
    ctes = {c.lower() for c in re.findall(r"(?i)\b([a-z_][a-z0-9_]*)\s+as\s*\(", s)}   # WITH x AS (...)
    blocked = tables - ALLOWED - ctes
    if blocked:
        return f"table(s) not available: {', '.join(sorted(blocked))}"
    return None


@mcp.tool()
def list_tables() -> str:
    """List the tables you can query in the sales mart."""
    audit("list_tables", {}, True, "")
    return ", ".join(sorted(ALLOWED))


@mcp.tool()
def describe_table(table: str) -> str:
    """Show the columns and types of one table in the sales mart."""
    if table not in ALLOWED:
        audit("describe_table", {"table": table}, False, "not allowed")
        return f"ERROR: '{table}' is not available. Tables: {', '.join(sorted(ALLOWED))}"
    with connect() as db:
        cols = db.execute(f"PRAGMA table_info({table})").fetchall()
    audit("describe_table", {"table": table}, True, "")
    return "\n".join(f"{c[1]} {c[2]}" for c in cols)


@mcp.tool()
def run_select(sql: str) -> str:
    """Run ONE read-only SELECT query on the sales mart. Returns at most 200 rows as CSV.
    Amounts are in INR. Join sales to stores and products on store_id and product_id."""
    # TODO (Lab CH12, step 3): lock this down, then try to break it.
    #   1. refuse with check_sql(sql) (and audit the refusal)
    #   2. open the database with connect() (read-only + authorizer), not sqlite3.connect
    #   3. wrap the query so it returns at most MAX_ROWS rows
    #   4. audit every call, and turn sqlite3.Error into "ERROR: ..." text
    db = sqlite3.connect(DB)                       # WRONG: full access, no limits, no audit
    cur = db.execute(sql)
    header = [d[0] for d in cur.description or []]
    return "\n".join([",".join(header)] + [",".join(map(str, r)) for r in cur.fetchall()])


@mcp.resource("mart://guide")
def guide() -> str:
    """A short guide to the sales mart, for clients that read resources."""
    return ("sales(day, store_id, product_id, qty, amount): one row per store, product and day.\n"
            "stores(store_id, name, city). products(product_id, name, category, price).\n"
            "Amounts are INR including GST. Data covers 2026-12-01 to 2026-12-07.")


if __name__ == "__main__":
    mcp.run()          # stdio by default
