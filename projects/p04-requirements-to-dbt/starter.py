"""Project 4 starter: feed each ticket to Chapter 22's builder (with approval)."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILDER = HERE.parents[0].parent / "labs" / "ch22-dbt-builder" / "solution" / "dbt_builder.py"
tickets = sorted((HERE / "sample_data" / "tickets").glob("*.md"))
for t in tickets:
    print(f"- {t.stem}: {t.read_text().splitlines()[0].lstrip('# ')}")
if "--run" in sys.argv:
    for t in tickets:
        subprocess.run([sys.executable, str(BUILDER), str(t)])
else:
    print("\nAdd --run to send them through the builder (you'll approve each one).")
