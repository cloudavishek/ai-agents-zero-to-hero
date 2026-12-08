"""SOLUTION. The bouncer: check every batch against the contract before it gets in.

    python quality_gate.py ../batches/good_batch.json
    python quality_gate.py ../batches/bad_batch.json

Good rows go in. Bad rows go to quarantine with a reason. If too many rows are
bad, or the feed is stale, the whole batch is stopped and someone is told.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import yaml

HERE = Path(__file__).resolve().parent
CONTRACT = yaml.safe_load((HERE.parent / "contract.yml").read_text())
STATE = HERE.parent / ".state"


def rules(contract: dict) -> list[tuple[str, str]]:
    """Turn the contract into (rule name, SQL condition that is TRUE for a bad row)."""
    out = []
    for col, spec in contract["columns"].items():
        if spec.get("required"):
            out.append((f"{col} is missing", f"{col} IS NULL"))
        if "allowed" in spec:
            values = ", ".join("'" + v.replace("'", "''") + "'" for v in spec["allowed"])
            out.append((f"{col} not allowed", f"{col} IS NOT NULL AND {col} NOT IN ({values})"))
        if "min" in spec:
            out.append((f"{col} below {spec['min']}", f"{col} < {spec['min']}"))
        if "max" in spec:
            out.append((f"{col} above {spec['max']}", f"{col} > {spec['max']}"))
        if spec.get("unique"):
            out.append((f"duplicate {col}", f"COUNT(*) OVER (PARTITION BY {col}) > 1"))
    return out


def gate(batch: Path, now: datetime | None = None) -> bool:
    STATE.mkdir(exist_ok=True)
    con = duckdb.connect(str(STATE / "gate.duckdb"))
    con.execute(f"CREATE OR REPLACE TEMP TABLE batch AS SELECT * FROM read_json_auto('{batch}')")

    # 1. Schema: every promised column must exist.
    present = {r[0] for r in con.execute("DESCRIBE batch").fetchall()}
    missing = set(CONTRACT["columns"]) - present
    if missing:
        print(f"STOP: columns missing from the batch: {sorted(missing)}")
        return False

    # 2. Row rules: find every bad row and why.
    checks = rules(CONTRACT)
    reasons = " || ".join(f"CASE WHEN {cond} THEN '{name}; ' ELSE '' END" for name, cond in checks)
    con.execute(f"CREATE OR REPLACE TEMP TABLE checked AS SELECT *, ({reasons}) AS problems FROM batch")
    total, bad = con.execute("SELECT COUNT(*), COUNT(*) FILTER (WHERE problems <> '') FROM checked").fetchone()

    # 3. Freshness: is the newest row recent enough?
    newest = con.execute("SELECT MAX(CAST(updated_at AS TIMESTAMP)) FROM batch").fetchone()[0]
    now = now or newest                     # labs pretend 'now' is the batch time
    stale = now - newest > timedelta(hours=CONTRACT["gate"]["freshness_hours"])

    share = bad / total if total else 1
    print(f"{batch.name}: {total} rows, {bad} bad ({share:.0%}), newest row {newest}")
    for name, n in con.execute("""SELECT unnest(string_split(rtrim(problems, '; '), '; ')) AS p, COUNT(*)
                                  FROM checked WHERE problems <> '' GROUP BY 1 ORDER BY 2 DESC""").fetchall():
        print(f"   {n:>3} x {name}")

    # 4. Quarantine bad rows (with reasons), whatever happens next.
    con.execute("CREATE TABLE IF NOT EXISTS quarantine AS SELECT *, '' AS batch FROM checked WHERE false")
    con.execute(f"INSERT INTO quarantine SELECT *, '{batch.name}' FROM checked WHERE problems <> ''")

    if stale:
        print(f"STOP: the feed is stale (newest row is older than {CONTRACT['gate']['freshness_hours']}h)")
        return False
    if share > CONTRACT["gate"]["max_bad_row_share"]:
        print(f"STOP: {share:.0%} bad rows is over the {CONTRACT['gate']['max_bad_row_share']:.0%} limit. "
              f"Batch held; {CONTRACT['owner']} notified.")
        return False
    con.execute("CREATE TABLE IF NOT EXISTS accepted AS SELECT * EXCLUDE (problems) FROM checked WHERE false")
    con.execute("INSERT INTO accepted SELECT * EXCLUDE (problems) FROM checked WHERE problems = ''")
    print(f"PASS: {total - bad} rows accepted, {bad} quarantined.")
    return True


if __name__ == "__main__":
    ok = gate(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "batches" / "bad_batch.json")
    sys.exit(0 if ok else 1)      # a non-zero exit stops the next task in Airflow
