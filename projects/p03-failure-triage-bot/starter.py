"""Project 3 starter: run Chapter 21's doctor on every incident folder you collect."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCTOR = HERE.parents[0].parent / "labs" / "ch21-pipeline-doctor" / "solution" / "doctor.py"
incidents = [d for d in (HERE / "sample_data" / "incidents").iterdir() if (d / "run_results.json").exists()] \
    if (HERE / "sample_data" / "incidents").exists() else []
if not incidents:
    print("No incidents yet. Copy labs/ch21-pipeline-doctor/incident/ into sample_data/incidents/<name>/")
for d in incidents:
    subprocess.run([sys.executable, str(DOCTOR), str(d)])
print("TODO: call this from an Airflow on_failure_callback and post the note to a webhook.")
