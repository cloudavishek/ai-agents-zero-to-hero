"""The SQL bouncer: the model may PROPOSE any SQL; only this code decides what runs.

Rules: exactly one statement, SELECT only, only allow-listed tables, and a LIMIT.
"""
import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {"fct_daily_sales", "slv_orders", "stores", "products"}
MAX_ROWS = 200


class Rejected(ValueError):
    """The SQL broke a rule. The message is safe to show the model so it can try again."""


def check_sql(sql: str) -> str:
    """Return a safe version of the SQL (with a LIMIT), or raise Rejected."""
    try:
        statements = [s for s in sqlglot.parse(sql, read="duckdb") if s is not None]
    except sqlglot.errors.ParseError as e:
        raise Rejected(f"SQL does not parse: {str(e).splitlines()[0]}")
    if len(statements) != 1:
        raise Rejected("Exactly one statement, please.")
    tree = statements[0]
    if not isinstance(tree, (exp.Select, exp.Union)):
        raise Rejected(f"Only SELECT is allowed, not {tree.key.upper()}.")
    for node in tree.walk():
        if isinstance(node, (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create, exp.Command)):
            raise Rejected("Only reading is allowed.")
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
    return tree.sql(dialect="duckdb")
