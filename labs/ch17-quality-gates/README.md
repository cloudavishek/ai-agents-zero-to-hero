# Lab CH17: The bouncer

**Time:** 60 min · **Setup:** [Chapter 17](../../setup/README.md#chapter-17-quality-gates) (nothing new) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** nothing

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

`contract.yml` is the data contract for supplier orders. The gate checks a batch against it, quarantines bad rows with reasons, and stops the batch if more than 5% of rows are bad or the data is stale.

```bash
cd labs/ch17-quality-gates/solution
```

## 1. Run both batches

```bash
python quality_gate.py ../batches/good_batch.json
python quality_gate.py ../batches/bad_batch.json
```

Expect:

```text
good_batch.json: 150 rows, 0 bad (0%), newest row 2026-12-01 20:10:00
PASS: 150 rows accepted, 0 quarantined.

bad_batch.json: 101 rows, 13 bad (13%), newest row 2026-12-01 15:55:00
     7 x amount below 0.01
     2 x duplicate order_id
     ...
STOP: 13% bad rows is over the 5% limit. Batch held; maya@chai-chips.example notified.
```

## 2. Read the quarantine

```bash
python -c "import duckdb; print(duckdb.connect('../.state/gate.duckdb', read_only=True).sql('select order_id, problems, batch from quarantine'))"
```

Every bad row is kept, with its reasons.

## 3. Turn the contract into rules

The starter only checks `required`. Run it:

```bash
python ../starter/quality_gate.py ../batches/bad_batch.json
```

```text
bad_batch.json: 101 rows, 1 bad (1%), newest row 2026-12-01 15:55:00
PASS: 100 rows accepted, 1 quarantined.
```

It lets the bad batch in. Finish `rules()` in `../starter/quality_gate.py` (TODO step 2): `allowed`, `min`, `max`, `unique`. Run it again: 13 bad rows and `STOP`, like step 1.

<details><summary>Answer</summary>

```python
if "allowed" in spec:
    values = ", ".join("'" + v.replace("'", "''") + "'" for v in spec["allowed"])
    out.append((f"{col} not allowed", f"{col} IS NOT NULL AND {col} NOT IN ({values})"))
if "min" in spec:
    out.append((f"{col} below {spec['min']}", f"{col} < {spec['min']}"))
if "max" in spec:
    out.append((f"{col} above {spec['max']}", f"{col} > {spec['max']}"))
if spec.get("unique"):
    out.append((f"duplicate {col}", f"COUNT(*) OVER (PARTITION BY {col}) > 1"))
```
</details>

## 4. A rule across two columns

Add a rule: `updated_at` must never be earlier than `created_at`. Rerun both batches.

<details><summary>Answer</summary>

At the end of `rules()`, before `return out`:

```python
out.append(("updated before created",
            "CAST(updated_at AS TIMESTAMP) < CAST(created_at AS TIMESTAMP)"))
```
</details>

## 5. Block or warn

Not every problem should stop the line. Split the rules into **block** (counts toward the 5%) and **warn** (quarantined, reported, never stops the batch). Which rules would you make warnings?

<details><summary>Hint</summary>

Add `severity: warn` to a column in `contract.yml`, return `(name, condition, severity)` from `rules()`, and count only `block` rows in `share`.
</details>

## 6. Security check

Quarantine keeps bad rows. Who can read them? When are they deleted?

## Done when

- [ ] The bad batch is held, with a reason for every bad row
- [ ] The good batch passes

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No files found` for a batch | Run from `solution/`, with `../batches/...` |
| `Could not set lock on file gate.duckdb` | Close the other script using it |
| Counts differ from step 1 | `.state/` keeps old quarantine rows; delete `../.state/` to start clean |
