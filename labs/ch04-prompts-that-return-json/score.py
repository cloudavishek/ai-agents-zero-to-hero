"""Score extracted invoices against expected.json, field by field.

    python score.py naive.json
    python score.py solution/extracted.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ["supplier", "invoice_number", "invoice_date", "currency", "total"]


def same(field: str, got, want) -> bool:
    if got is None:
        return False
    if field == "total":
        try:
            return abs(float(got) - float(want)) < 0.01
        except (TypeError, ValueError):
            return False
    return str(got).strip().lower() == str(want).strip().lower()


expected = json.loads((HERE / "expected.json").read_text())
got_all = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "solution/extracted.json").read_text())

right = total = 0
for name, want in expected.items():
    got = got_all.get(name) or {}
    misses = [f for f in FIELDS if not same(f, got.get(f), want[f])]
    right += len(FIELDS) - len(misses)
    total += len(FIELDS)
    mark = "[ OK ]" if not misses else "[MISS]"
    detail = "" if not misses else "  wrong: " + ", ".join(f"{f}={got.get(f)!r} (want {want[f]!r})" for f in misses)
    print(f"{mark} {name}{detail}")

print(f"\nScore: {right}/{total} fields correct ({right / total:.0%})")
