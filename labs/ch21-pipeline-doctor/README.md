# Lab Ticket CH21: The pipeline doctor

**Time:** about 60 minutes · **Needs:** your LLM `.env`

At 06:00 on 6 December the pipeline failed. `incident/` holds what a real on-call engineer would see: Airflow task logs, dbt's `run_results.json` and OpenLineage events. The doctor gathers the evidence with plain code, asks the model for a diagnosis that must cite numbered evidence, checks it, works out the blast radius from lineage, and writes an incident note. It never changes the pipeline.

```bash
cd labs/ch21-pipeline-doctor/solution
python doctor.py ../incident        # note also saved to ../.state/incident_note.md
```

## Tasks

1. Run it and read the note. Is the root cause the *first* thing that went wrong, or just the loudest error?
2. Finish `blast_radius()` and `check()` in `starter/doctor.py` (TODOs). Your blast radius should match the solution's.
3. Make the model lie: edit a log line so the root cause is hidden, or add an evidence id like `E99` to the diagnosis in code. Does `check()` flag it?
4. Make a new incident: copy `incident/` to `incident2/` and change it so `load_orders` fails with an HTTP 429 from the supplier. Diagnose it.
5. Optional: run the real thing. Break `slv_orders.sql` in Chapter 16, run the Chapter 15 DAG, and point the doctor at the real `target/run_results.json` and Airflow logs.
6. **Security checklist:** logs can contain secrets and personal data. What does the doctor send to the model? What would you redact first?

## Done when

Your starter finds the same blast radius and flags a diagnosis that cites evidence which doesn't exist.
