# Lab Ticket CH17: The bouncer

**Time:** about 60 minutes · **Needs:** nothing new

`contract.yml` is the data contract for supplier orders. `solution/quality_gate.py` checks a batch against it, quarantines bad rows with reasons, and exits non-zero (stopping the Airflow DAG) when more than 5% of rows are bad or the data is stale.

```bash
cd labs/ch17-quality-gates/solution
python quality_gate.py ../batches/good_batch.json     # PASS
python quality_gate.py ../batches/bad_batch.json      # STOP: 13% bad
```

## Tasks

1. Run both batches. Query `.state/gate.duckdb`: the `quarantine` table has a reason for every bad row.
2. Finish `rules()` in `starter/quality_gate.py` (TODO): allowed values, min, max and unique.
3. Add a rule: `updated_at` must never be earlier than `created_at`.
4. Split checks into **block** and **warn**; only block checks count towards the 5%.
5. **Security checklist:** quarantine keeps bad rows. Who can read them, and when are they deleted?

## Done when

The bad batch is held with a reason for every bad row, and the good batch passes.
