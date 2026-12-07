"""STARTER. Read every supplier email and return a validated Invoice for each.

    python extract_invoices.py                 # writes extracted.json next to this file
    python ../score.py extracted.json          # how many fields did we get right?
"""
import json
import sys
import time
from pathlib import Path

import instructor
from instructor.core.exceptions import InstructorRetryException

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))             # llm.py lives one folder up
from llm import MODEL, client     # noqa: E402
from models import Invoice                       # noqa: E402

SYSTEM = """You extract invoice data from supplier emails for Chai & Chips Co.

Rules:
- Use only facts written in the email. Never guess or invent values.
"""
# TODO (Lab CH04, step 5): run this, score it, look at the misses, and add
# one rule per kind of mistake (other totals, date formats, currency symbols,
# instructions hidden in the email...). Re-score after each rule.

llm = instructor.from_openai(client(), mode=instructor.Mode.JSON)


def extract(email_text: str) -> Invoice:
    return llm.chat.completions.create(
        model=MODEL,
        response_model=Invoice,      # the shape we want back
        max_retries=2,               # on a validation error, show the LLM the error and try again
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"<email>\n{email_text}\n</email>"},
        ],
    )


if __name__ == "__main__":
    results = {}
    for path in sorted((HERE.parent / "emails").glob("*.txt")):
        start = time.time()
        try:
            invoice = extract(path.read_text())
            results[path.name] = json.loads(invoice.model_dump_json())
            print(f"[ OK ] {path.name:<22} {invoice.model_dump_json()[:80]}  ({time.time() - start:.1f}s)")
        except InstructorRetryException as e:
            results[path.name] = None
            print(f"[FAIL] {path.name:<22} still invalid after {e.n_attempts} tries")
    (HERE / "extracted.json").write_text(json.dumps(results, indent=2))
    print(f"\nSaved {len(results)} results to extracted.json")
