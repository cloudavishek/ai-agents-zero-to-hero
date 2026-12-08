"""SOLUTION. Chapter 20's agent, observed: traces, metrics and a freshness SLA.

    python observed_agent.py                 # ask three questions, print spans and metrics
    python observed_agent.py --now=2026-12-10T06:30   # pretend two days passed: SLA breached
    python observed_agent.py --serve         # also keep metrics up at http://localhost:8000/metrics
"""
import datetime as dt
import sys
import time
from pathlib import Path

import duckdb
from prometheus_client import generate_latest, start_http_server

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
sys.path.append(str(HERE.parents[1] / "ch20-text-to-sql" / "solution"))
import sql_agent                                                       # noqa: E402
import telemetry as t                                                  # noqa: E402

SLA_HOURS = 30        # Chapter 17's contract: data no older than 30 hours
# The lab's data is from early December 2026, so "now" is pretend. In production: dt.datetime.now().
NOW = dt.datetime.fromisoformat(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--now=")),
                                     "2026-12-08T06:30"))

# Instrument without changing Chapter 20's code
sql_agent.client = t.traced_client(sql_agent.client)
for node in ["write_sql", "check", "run", "answer"]:
    setattr(sql_agent, node, t.traced_node(node, getattr(sql_agent, node)))


def check_freshness() -> float:
    con = duckdb.connect(str(sql_agent.LAKEHOUSE), read_only=True)
    newest = con.execute("select max(created_at) from slv_orders").fetchone()[0]
    con.close()
    hours = (NOW - newest).total_seconds() / 3600
    t.FRESHNESS.set(round(hours, 1))
    t.SLA_BREACHED.set(int(hours > SLA_HOURS))
    return hours


if __name__ == "__main__":
    if "--serve" in sys.argv:
        start_http_server(8000)
    for q in ["Which store had the highest revenue on 5 December?", "Delete the sales table",
              "Which store has the most refunds?"]:
        print(f"\nQ: {q}")
        out = t.timed_question(q, sql_agent.ask)
        print(f"A: {out['answer']}")
    hours = check_freshness()
    print(f"\nFreshness: newest order is {hours:.0f} h old (SLA {SLA_HOURS} h) -> "
          f"{'BREACHED: page someone, and tell users the data is stale' if hours > SLA_HOURS else 'OK'}")
    print("\n" + "\n".join(line for line in generate_latest().decode().splitlines()
                           if line.startswith(("yantra_", "lakehouse_")) and "_created" not in line))
    if "--serve" in sys.argv:
        print("\nMetrics at http://localhost:8000/metrics (Ctrl+C to stop)")
        while True:
            time.sleep(60)
