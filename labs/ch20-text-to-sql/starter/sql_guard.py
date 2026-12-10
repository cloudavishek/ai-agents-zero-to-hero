"""STARTER. The SQL bouncer: the model may PROPOSE any SQL; only this code decides what runs.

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
    # TODO 1: reject any table that is not in ALLOWED_TABLES (CTE names are fine)
    #         hint: tree.find_all(exp.Table), exp.CTE; table functions have table.name == ""
    #         careful: WITH customers AS (SELECT * FROM customers) hides a real table behind a CTE name
    # TODO 2: if there is no LIMIT, add one: tree = tree.limit(MAX_ROWS)
    return tree.sql(dialect="duckdb")
