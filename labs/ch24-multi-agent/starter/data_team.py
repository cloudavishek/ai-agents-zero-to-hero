"""STARTER. Finish NEXT and route() (TODOs): the supervisor. A small data team of agents: planner, builder, tester, reviewer, plus a supervisor.

    python data_team.py ../DATA-143.md

The supervisor is plain code: it reads the shared state and picks who goes next. Each
worker does one job with its own short prompt. A budget stops endless back-and-forth.
The builder and its sandbox come from Chapter 22.
"""
import json
import re
import sys
from pathlib import Path
from typing import TypedDict

import duckdb
from langgraph.graph import END, START, StateGraph

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.append(str(HERE.parents[1] / "ch22-dbt-builder" / "solution"))
from llm import MODEL, client                 # noqa: E402
import dbt_builder as ch22                    # noqa: E402

ch22.WORK = HERE.parent / ".state" / "work-starter" / "chai_chips"   # our own sandbox
BUDGET = 8                                                   # handoffs, then stop and ask a human


class Team(TypedDict, total=False):
    ticket: str
    ticket_id: str
    plan: dict
    model: dict
    tries: int
    log: str          # dbt errors (from the tester)
    checks: list      # data-check failures (from the tester)
    review: dict
    stage: str        # what just happened: planned, built, tested_ok, tested_fail, changes, approved
    handoffs: int


def llm_json(system: str, user: str, attempts: int = 3) -> dict:
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    for _ in range(attempts):
        raw = client().chat.completions.create(model=MODEL, temperature=0, messages=messages).choices[0].message.content
        try:
            return json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
        except (AttributeError, ValueError) as e:          # no {...}, or broken JSON: ask again
            print(f"  reply was not valid JSON ({e}); asking again")
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": "That was not valid JSON. Reply with JSON only."}]
    raise SystemExit(f"No usable reply after {attempts} tries. Try again, or a bigger model.")


# ---------- the workers ----------
def planner(s: Team) -> Team:
    plan = llm_json(
        f"You plan data work for a dbt project. Models and their columns: {ch22.MODELS}. "
        "The grain is the columns that make one row of the NEW model unique. Keep existing names exactly "
        "(store, not store_id); a new column is fine when the ticket needs one (weekly: week_start). "
        "model_name must be NEW (not one of those models). "
        "Turn the ticket into a short plan. Reply with JSON only: "
        '{"model_name": "fct_...", "grain": ["column", ...], "steps": ["..."], "acceptance": ["..."]}',
        s["ticket"])
    ch22.setup({"ticket_id": s["ticket_id"]})               # fresh sandbox + branch
    print(f"  planner: {plan['model_name']} at grain {plan['grain']}")
    return {"plan": plan, "tries": 0, "stage": "planned"}


def builder(s: Team) -> Team:
    notes = f"\n\nPlan (use its model_name): {json.dumps(s['plan'])}"
    if s.get("review", {}).get("problems"):
        notes += "\nReviewer asked for: " + "; ".join(s["review"]["problems"])
    if s.get("checks"):
        notes += "\nTester found: " + "; ".join(s["checks"])
    out = ch22.write({**s, "ticket": s["ticket"] + notes, "log": s.get("log", "")})
    return {**out, "log": "", "checks": [], "review": {}, "stage": "built"}


def tester(s: Team) -> Team:
    out = ch22.build({"model": s["model"]})
    checks = []
    if not out["log"]:                                       # dbt passed: now check the data itself
        name, grain = s["model"]["model_name"], s["plan"]["grain"]
        con = duckdb.connect(str(ch22.WORK.parent / "dev.duckdb"), read_only=True)
        rows = con.execute(f"select count(*) from {name}").fetchone()[0]
        try:
            dupes = con.execute(f"select count(*) from (select {', '.join(grain)} from {name} "
                                f"group by all having count(*) > 1)").fetchone()[0]
        except duckdb.Error as e:                            # e.g. the plan's grain names a missing column
            dupes = 0
            checks.append(f"grain {grain} does not match the model's columns: {str(e).splitlines()[0]}")
        con.close()
        if dupes:
            checks.append(f"{dupes} duplicate rows for grain {grain}")
        if rows == 0:
            checks.append("model is empty")
        print(f"  tester: {rows} rows, {dupes} duplicate grain rows")
    failed = bool(out["log"] or checks)
    return {"log": out["log"], "checks": checks, "stage": "tested_fail" if failed else "tested_ok"}


def reviewer(s: Team) -> Team:
    m = s["model"]
    review = llm_json(
        "You review dbt changes like a senior data engineer. Check the SQL and schema.yml against the plan's "
        'acceptance criteria. Reply with JSON only: {"approve": true|false, "problems": ["..."]}',
        f"Plan: {json.dumps(s['plan'])}\n\nSQL:\n{m['sql']}\n\nschema.yml:\n{m['schema_yml']}")
    print(f"  reviewer: {'approve' if review['approve'] else 'changes: ' + '; '.join(review['problems'])}")
    return {"review": review, "stage": "approved" if review["approve"] else "changes"}


# ---------- the supervisor: plain code, easy to test ----------
def supervisor(s: Team) -> Team:
    return {"handoffs": s.get("handoffs", 0) + 1}


# TODO 1 (Lab CH24, step 2): map each stage to the worker who goes next (None means "nothing happened yet").
#         stages: planned, built, tested_ok, tested_fail, changes, approved (-> END)
NEXT = {None: "planner"}


def route(s: Team) -> str:
    # TODO 2 (Lab CH24, step 2): look up NEXT[stage]; stop (END) when handoffs > BUDGET, or when the
    #         builder is next but tries >= ch22.MAX_TRIES. Print the decision.
    raise NotImplementedError


def build_graph():
    g = StateGraph(Team)
    g.add_node("supervisor", supervisor)
    g.add_node("planner", planner)
    g.add_node("builder", builder)
    g.add_node("tester", tester)
    g.add_node("reviewer", reviewer)
    g.add_edge(START, "supervisor")
    g.add_conditional_edges("supervisor", route, ["planner", "builder", "tester", "reviewer", END])
    for worker in ["planner", "builder", "tester", "reviewer"]:
        g.add_edge(worker, "supervisor")                      # every worker reports back
    return g.compile()


if __name__ == "__main__":
    ticket = Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent / "DATA-143.md")
    out = build_graph().invoke({"ticket": ticket.read_text(), "ticket_id": ticket.stem, "handoffs": 0},
                               {"recursion_limit": 50})
    ok = out.get("stage") == "approved"
    print("\nRESULT:", "approved by the reviewer; ready for a human (Chapter 22's review gate)"
          if ok else f"stopped without approval: {out.get('log') or out.get('checks') or out.get('review')}")
