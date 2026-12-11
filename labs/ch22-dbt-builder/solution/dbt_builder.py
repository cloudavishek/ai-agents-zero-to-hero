"""SOLUTION. From ticket to reviewed dbt model: the agent writes, dbt judges, a human approves.

    python dbt_builder.py ../tickets/DATA-142.md
    python dbt_builder.py ../tickets/DATA-142.md --yes      # auto-approve (for tests only)

Graph:  setup -> write -> build --(fails, max 3)--> write
                                 \\--(passes)--> human_review --(approved)--> commit
The agent works in a sandbox copy of the Chapter 16 project, on its own git branch,
with its own dev database. It never pushes and never touches the real lakehouse.
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import TypedDict

import yaml
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, client    # noqa: E402

SOURCE_PROJECT = HERE.parents[1] / "ch16-dbt-lakehouse" / "chai_chips"
LAKE = HERE.parents[1] / "ch13-data-toolkit" / "lake" / "raw" / "orders"
WORK = HERE.parent / ".state" / "work" / "chai_chips"
NAME_OK = re.compile(r"^fct_[a-z0-9_]{3,40}$")
MAX_TRIES = 3


class State(TypedDict, total=False):
    ticket: str
    ticket_id: str
    branch: str
    model: dict
    log: str
    tries: int
    approved: bool
    result: str


def sh(*cmd: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "DBT_SEND_ANONYMOUS_USAGE_STATS": "false", "DBT_USE_COLORS": "false"}
    return subprocess.run(cmd, cwd=cwd or WORK, capture_output=True, text=True, env=env)


def wipe(path: Path) -> None:
    """Delete a folder. On Windows, git's files are read-only: make them writable, then retry."""
    def writable_then_retry(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        try:
            shutil.rmtree(path, onexc=writable_then_retry)
        except PermissionError as e:
            raise SystemExit(f"Can't delete {path}: {e}. Close anything using it (a terminal "
                             "or VS Code window inside it, a DuckDB viewer), then run again.")


def setup(state: State) -> State:
    """A fresh sandbox: copy of the project, its own dev DB, a git repo and a branch."""
    wipe(WORK.parent)
    shutil.copytree(SOURCE_PROJECT, WORK, ignore=shutil.ignore_patterns("target", "logs", "*.duckdb"))
    prof = WORK / "profiles.yml"
    dev_db = (WORK.parent / "dev.duckdb").as_posix()          # forward slashes: safe on Windows too
    prof.write_text(re.sub(r"path: .*", lambda _: f"path: {dev_db}", prof.read_text()))
    src = WORK / "models" / "bronze" / "sources.yml"
    src.write_text(src.read_text().replace("../ch13-data-toolkit/lake/raw/orders", LAKE.as_posix()))
    (WORK / ".gitignore").write_text("target/\nlogs/\n")
    sh("git", "init", "-q", "-b", "main")
    sh("git", "add", ".")
    sh("git", "-c", "user.name=Yantra", "-c", "user.email=yantra@chai-chips.example",
       "commit", "-q", "-m", "Start from main")
    sh("dbt", "seed", "--project-dir", ".", "--profiles-dir", ".")     # lookup tables for tests
    branch = f"agent/{state['ticket_id'].lower()}"
    sh("git", "checkout", "-q", "-b", branch)
    return {"branch": branch, "tries": 0}


MODELS = ("slv_orders (order_id, store, product, qty, amount, status 'paid'|'refunded', created_at, "
          "order_day), stores (store, city, opened), products (product, category, price), fct_daily_sales")
SYSTEM = (f"You write dbt models for DuckDB. Existing models you may ref(): {MODELS}. "
          "Write ONE new gold model named fct_<something>, using {{ ref('...') }}, with a schema.yml "
          "that describes it and tests key columns (not_null at least). Reply with JSON only: "
          '{"model_name": "...", "sql": "...", "schema_yml": "...", "pr_title": "..."}')


def check_reply(model: dict) -> str:
    """What's wrong with the model's reply, or "" if nothing. The agent picks a name; code picks the rules."""
    if not all(isinstance(model.get(k), str) for k in ("model_name", "sql", "pr_title")):
        return "model_name, sql and pr_title must be strings"
    name = model["model_name"]
    if not NAME_OK.match(name):
        return f"model_name {name!r} must look like fct_<lowercase_words>"
    if list(SOURCE_PROJECT.glob(f"models/**/{name}.sql")):
        return f"model_name {name!r} already exists; pick a new name"
    try:
        yaml.safe_load(model["schema_yml"])
    except yaml.YAMLError as e:
        return f"schema_yml is not valid YAML ({str(e).splitlines()[0]})"
    return ""


def ask_model(user: str, attempts: int = 3) -> dict:
    """Ask for the model as JSON. A reply that isn't valid JSON gets one more ask, not a crash."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
    for _ in range(attempts):
        raw = client().chat.completions.create(model=MODEL, temperature=0, messages=messages).choices[0].message.content
        try:
            model = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
            if not isinstance(model.get("schema_yml"), str):           # some models send YAML as a JSON object
                model["schema_yml"] = yaml.safe_dump(model.get("schema_yml") or {}, sort_keys=False)
            problem = check_reply(model)
            if not problem:
                return model
        except (AttributeError, ValueError) as e:                      # no {...}, or broken JSON
            problem = f"not valid JSON ({e})"
        print(f"  model reply rejected: {problem}; asking again")
        messages += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": f"Your reply was {problem}. Reply with JSON only, "
                      "double quotes, newlines in strings written as \\n."}]
    raise SystemExit(f"No usable reply after {attempts} tries. Try again, or a bigger model.")


def write(state: State) -> State:
    user = f"Ticket {state['ticket_id']}:\n{state['ticket']}"
    if state.get("log"):
        user += f"\n\nYour last attempt:\n{json.dumps(state['model'])}\n\ndbt build failed:\n{state['log']}\nFix it."
    model = ask_model(user)
    gold = WORK / "models" / "gold"
    (gold / f"{model['model_name']}.sql").write_text(model["sql"].strip() + "\n")
    (gold / f"{model['model_name']}.yml").write_text(model["schema_yml"].strip() + "\n")
    print(f"  try {state['tries'] + 1}: wrote models/gold/{model['model_name']}.sql")
    return {"model": model, "tries": state["tries"] + 1}


def build(state: State) -> State:
    name = state["model"]["model_name"]
    p = sh("dbt", "build", "-s", f"+{name}", "--project-dir", ".", "--profiles-dir", ".")
    lines = (p.stdout + p.stderr).splitlines()
    first = next((i for i, ln in enumerate(lines) if re.search(r"ERROR|Error|FAIL|not found", ln)), len(lines))
    lines = [ln for ln in lines[first:] if ln.strip()]       # the error and the lines that explain it
    print(f"  dbt build: {'PASS' if p.returncode == 0 else 'FAIL'}")
    return {"log": "" if p.returncode == 0 else "\n".join(lines[:20])}


def after_build(state: State) -> str:
    if not state["log"]:
        return "human_review"
    return "write" if state["tries"] < MAX_TRIES else END


def human_review(state: State) -> State:
    diff = sh("git", "diff", "--stat").stdout + sh("git", "status", "--short").stdout
    decision = interrupt({"branch": state["branch"], "changes": diff,
                          "sql": state["model"]["sql"]})          # the graph pauses here
    return {"approved": decision == "approve"}


def commit(state: State) -> State:
    if not state["approved"]:
        return {"result": "Rejected by reviewer. Nothing committed."}
    m = state["model"]
    sh("git", "add", "models/gold")
    sh("git", "-c", "user.name=Yantra", "-c", "user.email=yantra@chai-chips.example",
       "commit", "-q", "-m", f"{state['ticket_id']}: {m['pr_title']}")
    pr = WORK.parent / "PR.md"
    pr.write_text(f"# {state['ticket_id']}: {m['pr_title']}\n\n"
                  f"Adds `{m['model_name']}` (gold) with tests.\n\n"
                  f"- Ticket: {state['ticket_id']}\n- `dbt build -s +{m['model_name']}`: passed "
                  f"after {state['tries']} attempt(s)\n- Approved by a human before commit\n\n"
                  f"_Drafted by Yantra ({MODEL}). Please review the SQL like any other PR._\n")
    return {"result": f"Committed on {state['branch']}. PR description: {pr}"}


def build_graph():
    g = StateGraph(State)
    for name, fn in [("setup", setup), ("write", write), ("build", build),
                     ("human_review", human_review), ("commit", commit)]:
        g.add_node(name, fn)
    g.add_edge(START, "setup")
    g.add_edge("setup", "write")
    g.add_edge("write", "build")
    g.add_conditional_edges("build", after_build, ["write", "human_review", END])
    g.add_edge("human_review", "commit")
    g.add_edge("commit", END)
    return g.compile(checkpointer=InMemorySaver())


def run(ticket_path: Path, auto_yes: bool = False) -> dict:
    graph = build_graph()
    cfg = {"configurable": {"thread_id": ticket_path.stem}}
    out = graph.invoke({"ticket": ticket_path.read_text(), "ticket_id": ticket_path.stem}, cfg)
    if "__interrupt__" in out:
        ask = out["__interrupt__"][0].value
        print(f"\n--- Review on branch {ask['branch']} ---\n{ask['changes']}\n{ask['sql']}\n")
        answer = "y" if auto_yes else input("Approve and commit? [y/N] ").strip().lower()
        out = graph.invoke(Command(resume="approve" if answer == "y" else "reject"), cfg)
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    result = run(Path(args[0] if args else HERE.parent / "tickets" / "DATA-142.md"), "--yes" in sys.argv)
    print(result.get("result") or f"Gave up after {result.get('tries')} tries:\n{result.get('log')}")
