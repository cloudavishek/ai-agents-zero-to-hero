"""STARTER. The job that survives a reboot: a week-long sales backfill as a LangGraph graph.

Ideas in this file:
  PLAN         the goal becomes a list of small, checkable steps (one per day)
  CHECKPOINT   LangGraph saves the state to SQLite after every step
  RESUME       run it again with the same --job name and it carries on where it stopped
  IDEMPOTENT   redoing a step can never double-count (INSERT OR REPLACE by day)
  VERIFY       every step checks its own result before it counts as done
  APPROVE      nothing is published until a human says yes

    python backfill_job.py --job dec-week-1                          # run (or resume)
    CRASH_ON=2026-12-04 python backfill_job.py --job dec-week-1      # pull the plug mid-way
    python backfill_job.py --job dec-week-1 --status                 # where is it?
"""
import argparse
import csv
import os
import sqlite3
import sys
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, client   # noqa: E402

DATA = HERE.parent / "data"
STATE = HERE.parent / ".state" / "starter"   # kept apart from the solution's files
STATE.mkdir(parents=True, exist_ok=True)
RESULTS = STATE / "results.sqlite"


class Job(TypedDict, total=False):
    goal: str
    days: list[str]              # the plan
    done: list[str]              # steps finished and verified
    notes: dict[str, str]        # one line per day
    decision: str                # the human's answer at the gate


# --- Nodes ----------------------------------------------------------------------
def plan(job: Job) -> Job:
    days = sorted(p.stem.removeprefix("sales_") for p in DATA.glob("sales_*.csv"))
    print(f"plan    -> {len(days)} steps: {days[0]} .. {days[-1]}")
    return {"days": days, "done": [], "notes": {}}


def load_day(job: Job) -> Job:
    day = next(d for d in job["days"] if d not in job["done"])
    if os.getenv("CRASH_ON") == day:
        print(f"load    -> {day} ... 💥 the laptop just died (simulated crash)")
        os._exit(1)                                   # no clean-up, no goodbye: like a real crash

    with open(DATA / f"sales_{day}.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    total = round(sum(float(r["amount"]) for r in rows), 2)

    db = sqlite3.connect(RESULTS)
    # TODO (Lab CH10, step 4): this is NOT idempotent. Crash, resume, then count the rows
    # for each day in daily_sales. Fix it: make day the PRIMARY KEY and use INSERT OR REPLACE.
    db.execute("CREATE TABLE IF NOT EXISTS daily_sales (day TEXT, rows INT, total REAL)")
    db.execute("INSERT INTO daily_sales VALUES (?, ?, ?)", (day, len(rows), total))
    db.commit()
    db.close()
    # TODO (Lab CH10, step 5): verify the step before calling it done: read the row back
    # and raise RuntimeError if rows or total don't match what you meant to write.

    avg = sum(float(n.split("total ")[1].split()[0]) for n in job["notes"].values()) / len(job["notes"]) \
        if job["notes"] else total
    note = client().chat.completions.create(model=MODEL, temperature=0, messages=[
        {"role": "system", "content": "You write a one-line note about a day's sales for a data team. "
                                      "Mention it only if the total is unusual versus the average."},
        {"role": "user", "content": f"Day {day}: total {total} INR from {len(rows)} rows. Average so far: {avg:.0f} INR."},
    ]).choices[0].message.content.strip()
    print(f"load    -> {day}: {len(rows)} rows, total {total:,.2f} INR, verified. {note}")
    return {"done": job["done"] + [day], "notes": {**job["notes"], day: f"total {total} | {note}"}}


def more_days(job: Job) -> str:
    return "load_day" if len(job["done"]) < len(job["days"]) else "approval"


def approval(job: Job) -> Job:
    summary = "\n".join(f"  {d}: {n}" for d, n in job["notes"].items())
    answer = interrupt({"question": "Publish the weekly sales report?", "summary": summary})
    return {"decision": answer}


def publish(job: Job) -> Job:
    if job["decision"] != "yes":
        print("publish -> not approved; nothing published.")
        return {}
    report = STATE / "weekly_report.md"
    report.write_text("# Weekly sales\n\n" + "\n".join(f"- {d}: {n}" for d, n in job["notes"].items()) + "\n")
    print(f"publish -> written to {report.relative_to(HERE.parent)}")
    return {}


def build(checkpointer):
    g = StateGraph(Job)
    for name, fn in [("plan", plan), ("load_day", load_day), ("approval", approval), ("publish", publish)]:
        g.add_node(name, fn)
    g.add_edge(START, "plan")
    g.add_edge("plan", "load_day")
    g.add_conditional_edges("load_day", more_days, ["load_day", "approval"])
    g.add_edge("approval", "publish")
    g.add_edge("publish", END)
    return g.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", default="dec-week-1", help="the job's name = its checkpoint thread")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--approve", choices=["ask", "yes", "no"], default="ask")
    args = ap.parse_args()

    with SqliteSaver.from_conn_string(str(STATE / "checkpoints.sqlite")) as saver:
        app = build(saver)
        cfg = {"configurable": {"thread_id": args.job}, "recursion_limit": 50}
        state = app.get_state(cfg)

        if args.status:
            done = state.values.get("done", [])
            print(f"job {args.job}: {len(done)}/{len(state.values.get('days', []))} days done; "
                  f"next: {state.next or 'finished'}")
            sys.exit()

        if not state.values:
            print(f"Starting job '{args.job}'.")
            payload = {"goal": "Backfill daily sales for the first week of December"}
        elif state.next:
            print(f"Resuming job '{args.job}' after {len(state.values.get('done', []))} finished steps.")
            payload = None                                         # None = carry on from the checkpoint
        else:
            sys.exit(f"Job '{args.job}' already finished. Use a new --job name to run it again.")

        while True:
            app.invoke(payload, cfg)
            state = app.get_state(cfg)
            if not state.interrupts:
                break
            req = state.interrupts[0].value
            print(f"\n{req['question']}\n{req['summary']}")
            answer = args.approve if args.approve != "ask" else \
                ("yes" if input("Publish? [y/N] ").strip().lower() == "y" else "no")
            payload = Command(resume=answer)
