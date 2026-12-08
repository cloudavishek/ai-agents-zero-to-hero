"""Project 8 starter: invoice emails -> validated rows in DuckDB, or the review queue.

    python starter.py

Already working: extract (Chapter 4's Invoice model), validate, upsert (Chapter 14), route.
Your job: the TODO checks, a golden set, then PDFs.
"""
import json
import re
import sys
from pathlib import Path

import duckdb
from pydantic import ValidationError

HERE = Path(__file__).resolve().parent
LAB4 = HERE.parents[0].parent / "labs" / "ch04-prompts-that-return-json"
sys.path.insert(0, str(LAB4))
sys.path.insert(0, str(LAB4 / "solution"))
from llm import MODEL, client     # noqa: E402
from models import Invoice        # noqa: E402

KNOWN = set((HERE / "sample_data" / "known_suppliers.txt").read_text().splitlines())
SYSTEM = ("Extract the invoice from the email. Reply with JSON only, matching: supplier, invoice_number, "
          "invoice_date (YYYY-MM-DD), currency (INR|USD|EUR|GBP), line_items, tax, total.")


def extract(text: str) -> Invoice:
    raw = client().chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]).choices[0].message.content
    return Invoice.model_validate_json(re.search(r"\{.*\}", raw, re.S).group(0))


def checks(inv: Invoice) -> list[str]:
    problems = []
    if not re.fullmatch(r"[A-Z]{1,5}-?\d{2,}", inv.invoice_number):
        problems.append(f"invoice number {inv.invoice_number!r} doesn't look real")
    if inv.supplier not in KNOWN:
        problems.append(f"unknown supplier {inv.supplier!r}")
    # TODO: add your own checks, e.g. total above a limit needs a human, invoice date not in the future,
    #       invoice number already paid (look it up in the invoices table).
    return problems


def main() -> None:
    con = duckdb.connect(str(HERE / "intake.duckdb"))
    con.execute("create table if not exists invoices (invoice_number varchar primary key, supplier varchar, "
                "invoice_date date, currency varchar, total decimal(12,2), source varchar)")
    con.execute("create or replace table review_queue (source varchar, reason varchar, raw json)")  # rebuilt each run
    for f in sorted((HERE / "sample_data" / "inbox").glob("*.txt")):
        try:
            inv = extract(f.read_text())
            problems = checks(inv)
        except (ValidationError, AttributeError, ValueError) as e:
            inv, problems = None, [f"could not extract: {str(e).splitlines()[0][:90]}"]
        if problems:
            con.execute("insert into review_queue values (?, ?, ?)",
                        [f.name, "; ".join(problems), json.dumps(inv.model_dump(mode="json")) if inv else None])
            print(f"REVIEW  {f.name}: {'; '.join(problems)}")
        else:
            con.execute("insert into invoices values (?, ?, ?, ?, ?, ?) on conflict (invoice_number) do update set "
                        "total = excluded.total, source = excluded.source",
                        [inv.invoice_number, inv.supplier, inv.invoice_date, inv.currency, inv.total, f.name])
            print(f"LOADED  {f.name}: {inv.supplier} {inv.invoice_number} {inv.currency} {inv.total}")
    print(f"\n{con.execute('select count(*) from invoices').fetchone()[0]} invoices loaded, "
          f"{con.execute('select count(*) from review_queue').fetchone()[0]} waiting for a human (intake.duckdb)")


if __name__ == "__main__":
    main()
