"""Chapter 29: the whole of Yantra, end to end, on your laptop.

    python run_capstone.py              # every step, then a release report
    python run_capstone.py --from dbt   # start from a later step

Each step is a lab you've already built. This script only runs them in order, stops the
line when a step fails (Chapter 15's rule), and writes .state/capstone_report.md.
"""
import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
PY = sys.executable
DBT = ["dbt", "build", "--project-dir", "chai_chips", "--profiles-dir", "chai_chips"]

# (step id, what it does, command, folder, is it a release gate?)
STEPS = [
    ("ingest", "Ch13 supplier API -> Parquet lake", [PY, "solution/ingest.py"], "ch13-data-toolkit", False),
    ("load", "Ch14 incremental load + upsert", [PY, "solution/incremental_load.py", "--now", "2026-12-09T23:59"],
     "ch14-pipelines-that-dont-break", False),
    ("gate", "Ch17 quality gate on a batch", [PY, "solution/quality_gate.py", "batches/good_batch.json"],
     "ch17-quality-gates", True),
    ("dbt", "Ch16 bronze -> silver -> gold, with tests", DBT, "ch16-dbt-lakehouse", True),
    ("index", "Ch19 refresh the handbook index", [PY, "solution/refresh_index.py"], "ch19-rag-pipelines", False),
    ("pii", "Ch23 PII guardian on the CRM", [PY, "-c", "import runpy; runpy.run_path('make_customers.py'); "
                                                       "runpy.run_path('solution/pii_guardian.py', run_name='__main__')"],
     "ch23-pii-guardian", True),
    ("ask", "Ch20 a real question to the SQL agent", [PY, "solution/sql_agent.py", "Which store has the most refunds?"],
     "ch20-text-to-sql", False),
    ("tests", "Ch25 unit + mocked-agent tests", [PY, "-m", "pytest", "-q", "tests"], "ch25-evals", True),
    ("evals", "Ch25 golden-set evals (release bar)", [PY, "run_evals.py"], "ch25-evals", True),
    ("attacks", "Ch26 red-team suite", [PY, "solution/run_attacks.py"], "ch26-security", True),
    ("observe", "Ch27 traces, metrics, freshness SLA", [PY, "solution/observed_agent.py"], "ch27-observability", False),
    ("api", "Ch28 API tests", [PY, "-m", "pytest", "-q", "app/tests"], "ch28-ship-it", True),
]


ENV = {**os.environ, "DBT_USE_COLORS": "false", "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}


def supplier_api_up() -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", 8765)) == 0


def main() -> int:
    start_at = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else STEPS[0][0]
    steps = STEPS[[s[0] for s in STEPS].index(start_at):]
    api = None
    if not supplier_api_up():
        api = subprocess.Popen([PY, "supplier_api.py"], cwd=LABS / "ch13-data-toolkit",
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)
    rows, ok = [], True
    try:
        for sid, what, cmd, folder, gate in steps:
            t0 = time.perf_counter()
            p = subprocess.run(cmd, cwd=LABS / folder, capture_output=True, text=True, env=ENV)
            secs = time.perf_counter() - t0
            lines = [re.sub(r"\x1b\[[0-9;]*m|^\d\d:\d\d:\d\d\s*", "", ln).strip()
                     for ln in (p.stdout + p.stderr).splitlines()]
            last = next((ln for ln in reversed(lines)
                         if ln and "agent-proxy" not in ln and "warn" not in ln.lower()), "")
            status = "PASS" if p.returncode == 0 else "FAIL"
            print(f"{status}  {sid:8} {secs:5.1f}s  {what}\n        {last[:100]}")
            rows.append((status, sid, what, f"{secs:.1f}s", last[:120].replace("|", "/"), gate))
            if p.returncode != 0:
                ok = False
                print(f"\nStopped the line at '{sid}'. Fix it (Chapter 21's doctor can help), then:"
                      f"\n  python run_capstone.py --from {sid}")
                break
    finally:
        if api:
            api.terminate()
    gates = [r for r in rows if r[5]]
    verdict = "READY TO SHIP" if ok and len(rows) == len(steps) else "NOT READY"
    report = [f"# Yantra capstone run: {verdict}", "",
              f"_{datetime.now():%Y-%m-%d %H:%M}, {len(rows)}/{len(steps)} steps run; "
              f"{sum(r[0] == 'PASS' for r in gates)}/{len(gates)} release gates passed._", "",
              "| Result | Step | What | Time | Last line |", "| --- | --- | --- | --- | --- |",
              *[f"| {r[0]} | {r[1]}{' (gate)' if r[5] else ''} | {r[2]} | {r[3]} | {r[4]} |" for r in rows]]
    out = Path(__file__).resolve().parent / ".state" / "capstone_report.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(report) + "\n")
    print(f"\n{verdict}. Report: {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
