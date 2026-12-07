"""Level 1: just ask nicely for JSON, then hope. Run this first and see what breaks.

    python naive_extract.py
    python score.py naive.json
"""
import json
from pathlib import Path

from llm import MODEL, client

HERE = Path(__file__).resolve().parent
PROMPT = """Extract the invoice from this email as JSON with the keys
supplier, invoice_number, invoice_date, currency, total.

{email}"""

results, broken = {}, 0
for path in sorted((HERE / "emails").glob("*.txt")):
    reply = client().chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "user", "content": PROMPT.format(email=path.read_text())}],
    ).choices[0].message.content
    try:
        results[path.name] = json.loads(reply)
        print(f"[ OK ] {path.name}")
    except json.JSONDecodeError:
        broken += 1
        results[path.name] = None
        print(f"[BROKEN JSON] {path.name}: {reply.strip()[:70]!r}...")

(HERE / "naive.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
print(f"\n{broken} of {len(results)} replies were not even valid JSON. Saved naive.json")
