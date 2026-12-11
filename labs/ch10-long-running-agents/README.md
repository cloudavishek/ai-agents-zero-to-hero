# Lab CH10: The job that survives a reboot

**Time:** 60 min · **Setup:** [Chapter 10](../../setup/README.md#chapter-10-long-running-agents) (nothing new) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch10-long-running-agents
```

A week-long backfill as a graph: a plan of one step per day, a checkpoint after each step, a check on each result, and an approval before publishing.

## 1. Crash it

```bash
# macOS/Linux
CRASH_ON=2026-12-04 python solution/backfill_job.py --job week1
```

```powershell
# Windows
$env:CRASH_ON="2026-12-04"; python solution/backfill_job.py --job week1; Remove-Item Env:CRASH_ON
```

Expect:

```text
plan    -> 7 steps: 2026-12-01 .. 2026-12-07
load    -> 2026-12-01: 12 rows, total 10,565.00 INR, verified. Normal day; no anomalies.
...
load    -> 2026-12-04 ... 💥 the laptop just died (simulated crash)
```

## 2. Where is it?

```bash
python solution/backfill_job.py --job week1 --status
```

Expect something like `job week1: 2/7 days done; next: ('load_day',)`. Three days were loaded, but only two are saved as done. Why?

<details><summary>Answer</summary>

By default LangGraph saves checkpoints in the background, so the last step before a crash can be lost. That step is redone on resume. Step 6 changes this.
</details>

## 3. Resume

```bash
python solution/backfill_job.py --job week1
```

It carries on, loads the rest, prints the week, then asks `Publish? [y/N]`. Answer `y`.

Which day was loaded twice? Why didn't that double its total?

<details><summary>Answer</summary>

2026-12-03. The save is `INSERT OR REPLACE` with `day` as the primary key: running a step twice gives the same row.
</details>

## 4. Break idempotency

Run steps 1–3 with the starter and job name `s1`:

```bash
# macOS/Linux
CRASH_ON=2026-12-04 python starter/backfill_job.py --job s1
python starter/backfill_job.py --job s1 --approve yes
```

```powershell
# Windows
$env:CRASH_ON="2026-12-04"; python starter/backfill_job.py --job s1; Remove-Item Env:CRASH_ON
python starter/backfill_job.py --job s1 --approve yes
```

Count rows per day:

```bash
python -c "import sqlite3; print(sqlite3.connect('.state/starter/results.sqlite').execute('SELECT day, COUNT(*) FROM daily_sales GROUP BY day').fetchall())"
```

One day has 2 rows. Fix TODO step 4 in `starter/backfill_job.py`, delete `.state/starter/`, and repeat: every day has 1 row.

<details><summary>Answer</summary>

```python
db.execute("CREATE TABLE IF NOT EXISTS daily_sales (day TEXT PRIMARY KEY, rows INT, total REAL)")
db.execute("INSERT OR REPLACE INTO daily_sales VALUES (?, ?, ?)", (day, len(rows), total))
```
</details>

## 5. Verify each step

Finish TODO step 5: read the row back and stop if it doesn't match. To see it fire, temporarily save `total + 1` instead of `total`. The job should stop with `check failed for 2026-12-01`. Put it back.

<details><summary>Answer</summary>

```python
saved = db.execute("SELECT rows, total FROM daily_sales WHERE day = ?", (day,)).fetchone()
if saved != (len(rows), total):
    raise RuntimeError(f"check failed for {day}: wrote {saved}, expected {(len(rows), total)}")
```
</details>

## 6. Safer saves

In `solution/backfill_job.py`, change `app.invoke(payload, cfg)` to `app.invoke(payload, cfg, durability="sync")`. Delete `.state/`, then repeat steps 1 and 2.

Now `--status` shows 3/7: nothing is redone. The cost: every step waits for its save.

## 7. Security check

What needs approval? Run with `--approve no`: what happens?

## Done when

- [ ] You can crash the job anywhere and resume it
- [ ] Every day has exactly one row, however often a step runs

## Troubleshooting

| Error | Fix |
| --- | --- |
| `EOFError` at `Publish?` | You ran it without a terminal to answer; use `--approve yes` or `--approve no` |
| Resume starts from the beginning | Use the same `--job` name as the crashed run |
| The crash doesn't happen | `CRASH_ON` must be exactly `2026-12-04`; on Windows, set it in the same terminal |
