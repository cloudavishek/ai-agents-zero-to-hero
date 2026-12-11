# Lab CH21: The pipeline doctor

**Time:** 60 min · **Setup:** [Chapter 21](../../setup/README.md#chapter-21-pipeline-doctor) (nothing new) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

At 06:00 on 6 December the pipeline failed. `incident/` holds what the on-call engineer sees: Airflow task logs, dbt's `run_results.json` and lineage events. The doctor gathers evidence in plain code, asks the model for a diagnosis that must cite numbered evidence, checks it, finds the blast radius from lineage, and writes a note. It never changes the pipeline.

```bash
cd labs/ch21-pipeline-doctor/solution
```

## 1. Diagnose

```bash
python doctor.py ../incident
```

Expect `11 pieces of evidence`, then a note like:

```text
**Root cause:** The supplier renamed column qty to quantity. The quality gate only warned, ...

**Evidence:**
- E3 `airflow:dbt_build`: ... Binder Error: Referenced column "qty" not found ...
- E8 `airflow:quality_gate`: schema: column 'qty' missing (warn-only rule)

**Blast radius (downstream, from lineage):** fct_daily_sales, training_set, yantra/answers, report/daily_sales_email
```

The note is also saved to `../.state/incident_note.md`. Is the root cause the *first* thing that went wrong, or the loudest error?

<details><summary>Answer</summary>

The first: the supplier's rename (the gate saw it at E8/E9). The loudest error, dbt's `Binder Error`, is only a symptom.

A small model often names the `Binder Error` anyway, with high confidence, and the note still passes `check()`. That's why the doctor drafts for a human and never fixes anything itself.
</details>

## 2. Finish the starter

Finish `blast_radius()` and `check()` in `../starter/doctor.py` (TODOs). Then:

```bash
python ../starter/doctor.py ../incident
```

The blast radius must match step 1.

<details><summary>Answer: blast_radius()</summary>

```python
readers = defaultdict(set)
for line in (folder / "lineage_events.jsonl").read_text().splitlines():
    e = json.loads(line)
    for i in e["inputs"]:
        for o in e["outputs"]:
            readers[i["name"]].add(o["name"])
seen, todo = [], [failed_dataset]
while todo:
    for nxt in sorted(readers[todo.pop()]):
        if nxt not in seen:
            seen.append(nxt)
            todo.append(nxt)
return seen
```
</details>

<details><summary>Answer: check()</summary>

```python
known = {e["id"] for e in evidence}
problems = [f"cites unknown evidence {x}" for x in d.evidence if x not in known]
if not set(d.evidence) & known:
    problems.append("cites no real evidence")
if d.confidence < 0.6:
    problems.append(f"low confidence ({d.confidence:.0%})")
return problems
```
</details>

## 3. Catch a made-up citation

In `../starter/doctor.py`, just above the line `note = incident_note(...)` near the end, add:

```python
d.evidence.append("E99")
```

Run step 2 again. Expect `**Status:** NEEDS A HUMAN: cites unknown evidence E99`. Remove the line.

## 4. A new incident

Copy `incident/` to `incident2/`. Change `incident2/airflow_logs/load_orders.log` so the load fails with `HTTP 429 Too Many Requests` from the supplier. Then:

```bash
python doctor.py ../incident2
```

Does the diagnosis say "rate limited" and suggest a retry with backoff?

## 5. Optional: a real failure

Break `slv_orders.sql` in Chapter 16, run the Chapter 15 DAG, and point the doctor at the real `target/run_results.json` and Airflow logs.

## 6. Security check

Logs can hold secrets and personal data. What does the doctor send to the model? What would you redact first?

## Done when

- [ ] Your starter finds the same blast radius
- [ ] Your `check()` flags evidence that doesn't exist

## Troubleshooting

| Error | Fix |
| --- | --- |
| `FileNotFoundError: ... incident2` | Copy the folder first (step 4) |
| `ValidationError` on the diagnosis | The model returned bad JSON: run again, or use a bigger model |
| Empty blast radius in the starter | `blast_radius()` still returns `[]` |
