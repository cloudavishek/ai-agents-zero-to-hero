"""Yantra's toolbelt: real Python functions over a small pretend data platform.

Each tool has:
  - an arguments model (Pydantic), which becomes the JSON schema the LLM sees,
  - a plain function that does the work and returns TEXT,
  - a risk level: "read" tools run freely, "write" tools need a human's OK.

Chapters 6, 8 and 10 all use this file.
"""
import csv
import json
import shutil
from pathlib import Path
from typing import Callable

from pydantic import BaseModel, Field, ValidationError

HERE = Path(__file__).resolve().parent
SEED = HERE / "platform_seed"
STATE = HERE / ".state" / "platform"      # a fresh copy per run; the seed is never touched


def reset_platform() -> None:
    """Start every run from the same broken night."""
    shutil.rmtree(STATE, ignore_errors=True)
    shutil.copytree(SEED, STATE)


def _runs() -> dict:
    return json.loads((STATE / "runs.json").read_text())


# --- Arguments: one small model per tool --------------------------------------
class NoArgs(BaseModel):
    pass


class TaskArgs(BaseModel):
    task: str = Field(description="Task name, e.g. 'load_sales'")


class ReadLogArgs(TaskArgs):
    tail: int = Field(20, ge=1, le=200, description="How many lines from the end")


class PreviewArgs(BaseModel):
    file: str = Field(description="File name in the incoming folder, e.g. 'sales_2026_12_06.csv'")
    rows: int = Field(3, ge=1, le=20, description="How many data rows to show")


class MappingArgs(BaseModel):
    column: str = Field(description="The new column in the incoming file")
    target: str = Field("extras", description="Where to load it; 'extras' unless told otherwise")


# --- The tools ----------------------------------------------------------------
def list_failed_tasks() -> str:
    """List tasks from last night's run that did not succeed."""
    bad = {t: r["status"] for t, r in _runs().items() if r["status"] != "success"}
    return json.dumps(bad) if bad else "All tasks succeeded."


def read_log(task: str, tail: int = 20) -> str:
    """Show the last lines of a task's log."""
    if task not in _runs():                       # an allowlist, not a file path
        raise ValueError(f"unknown task '{task}'. Known tasks: {', '.join(_runs())}")
    lines = (STATE / "logs" / f"{task}.log").read_text().splitlines()
    return "\n".join(lines[-tail:])


def preview_file(file: str, rows: int = 3) -> str:
    """Show the header and first rows of a file waiting in the incoming folder."""
    allowed = {p.name for p in (STATE / "incoming").glob("*.csv")}
    if file not in allowed:                       # blocks '../../secrets.txt' and friends
        raise ValueError(f"no such incoming file '{file}'. Files: {', '.join(sorted(allowed))}")
    with open(STATE / "incoming" / file, newline="") as f:
        reader = csv.reader(f)
        out = [",".join(row) for _, row in zip(range(rows + 1), reader)]
    return "\n".join(out)


def add_column_mapping(column: str, target: str = "extras") -> str:
    """Map a NEW column in the sales file so the load stops failing on it. Changes config."""
    path = STATE / "mappings.json"
    maps = json.loads(path.read_text())
    if column in maps["sales"]:
        return f"'{column}' is already mapped to '{maps['sales'][column]}'. Nothing changed."
    maps["sales"][column] = target
    path.write_text(json.dumps(maps, indent=2))
    return f"Mapped sales column '{column}' -> '{target}'."


def rerun_task(task: str) -> str:
    """Run a task again. load_sales only succeeds once every column in its file is mapped."""
    runs = _runs()
    if task not in runs:
        raise ValueError(f"unknown task '{task}'. Known tasks: {', '.join(runs)}")
    if task == "load_sales":
        header = (STATE / "incoming" / runs[task]["file"]).read_text().splitlines()[0].split(",")
        mapped = json.loads((STATE / "mappings.json").read_text())["sales"]
        missing = [c for c in header if c not in mapped]
        if missing:
            return f"load_sales FAILED again: KeyError: column '{missing[0]}' not found in mapping"
        runs["build_dashboard"]["status"] = "success"
    runs[task]["status"] = "success"
    (STATE / "runs.json").write_text(json.dumps(runs, indent=2))
    return f"{task} succeeded." + (" build_dashboard ran too: success." if task == "load_sales" else "")


# --- The registry: what the LLM is allowed to call ----------------------------
class Tool(BaseModel):
    name: str
    func: Callable
    args: type[BaseModel]
    risk: str = "read"            # "read" or "write"


TOOLS = {t.name: t for t in [
    Tool(name="list_failed_tasks", func=list_failed_tasks, args=NoArgs),
    Tool(name="read_log", func=read_log, args=ReadLogArgs),
    Tool(name="preview_file", func=preview_file, args=PreviewArgs),
    Tool(name="add_column_mapping", func=add_column_mapping, args=MappingArgs, risk="write"),
    Tool(name="rerun_task", func=rerun_task, args=TaskArgs, risk="write"),
]}


def schemas() -> list[dict]:
    """The tool list in the OpenAI 'tools' format, generated from the arguments models."""
    out = []
    for t in TOOLS.values():
        params = t.args.model_json_schema()
        params.pop("title", None)
        out.append({"type": "function", "function": {
            "name": t.name,
            "description": t.func.__doc__.strip(),
            "parameters": params,
        }})
    return out


def dispatch(name: str, raw_args: str, approve: Callable[[str, dict], bool]) -> str:
    """Run one tool call safely. Always returns text; never lets an error crash the agent."""
    tool = TOOLS.get(name)
    if tool is None:
        return f"ERROR: there is no tool called '{name}'. Tools: {', '.join(TOOLS)}"
    try:
        args = tool.args.model_validate_json(raw_args or "{}")      # 1. check the arguments
    except ValidationError as e:
        problems = "; ".join(f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in e.errors())
        return f"ERROR: bad arguments for {name}: {problems}"
    if tool.risk == "write" and not approve(name, args.model_dump()):  # 2. ask before changing things
        return f"DENIED: a human did not approve {name}. Explain what you wanted to do and stop."
    try:
        return str(tool.func(**args.model_dump()))                   # 3. run it
    except Exception as e:                                          # 4. errors become text
        return f"ERROR: {name} failed: {e}"
