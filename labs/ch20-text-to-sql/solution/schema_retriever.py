"""Pick the few tables a question needs, before writing SQL (Chapter 20, section 5).

Real warehouses have thousands of tables: too many for a prompt. So we search the schema
like Chapter 11 searched the handbook: one short "card" per table, embedded once, and the
closest few cards go to the model. The allow-list still decides what may RUN.

    python schema_retriever.py "Which store had the most refunds?"
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import duckdb
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from llm import embed    # noqa: E402
from sql_guard import ALLOWED_TABLES    # noqa: E402  (only tables the agent may use)

LAKEHOUSE = HERE.parents[1] / "ch16-dbt-lakehouse" / "lakehouse.duckdb"
DBT_MODELS = HERE.parents[1] / "ch16-dbt-lakehouse" / "chai_chips" / "models"


@lru_cache(maxsize=1)
def table_cards() -> dict[str, str]:
    """One line per table: its name, its dbt description and its column names."""
    docs = {}
    for yml in DBT_MODELS.rglob("*.yml"):
        for m in (yaml.safe_load(yml.read_text()) or {}).get("models", []):
            docs[m["name"]] = m.get("description", "")
    con = duckdb.connect(str(LAKEHOUSE), read_only=True)
    rows = con.execute("select table_name, string_agg(column_name, ', ') from information_schema.columns "
                       "group by table_name order by table_name").fetchall()
    con.close()
    return {t: f"{t}: {docs.get(t, '')} Columns: {cols}" for t, cols in rows if t in ALLOWED_TABLES}


@lru_cache(maxsize=1)
def card_vectors() -> dict[str, list[float]]:
    cards = table_cards()
    return dict(zip(cards, embed(list(cards.values()))))   # embedded once per process


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1)


def relevant_tables(question: str, k: int = 3) -> list[str]:
    q = embed([question])[0]
    ranked = sorted(card_vectors().items(), key=lambda kv: cosine(q, kv[1]), reverse=True)
    return [table for table, _ in ranked[:k]]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which store had the most refunds?"
    print(f"{len(table_cards())} allowed tables; the closest 3 for: {question!r}")
    for t in relevant_tables(question):
        print(" ", table_cards()[t][:110])
