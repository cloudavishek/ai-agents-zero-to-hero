"""SOLUTION. Yantra's second shift: the same loop as Chapter 1, with a real LLM brain.

    python yantra_llm.py                        # the missing-column failure
    python yantra_llm.py --scenario timeout     # the busy warehouse
    python yantra_llm.py --scenario permission  # one no tool can fix

Only the brain changed. The tools, the loop and the step budget are Chapter 1's.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so we can import llm.py
from llm import MODEL, client  # noqa: E402

MAX_STEPS = 6

# --- The environment: a pretend data platform (from Chapter 1, plus one) ----
SCENARIOS = {
    "column": "KeyError: column 'promo_code' not found in sales_2026_12_06.csv",
    "timeout": "TimeoutError: warehouse busy, query cancelled after 300s",
    "permission": "PermissionError: service account 'etl-bot' lost read access to bucket 'raw-sales'",
}
PLATFORM = {"task": "load_sales", "log": "", "fixed": False}


# --- Tools: unchanged from Chapter 1 ----------------------------------------
def check_pipeline() -> str:
    return "All tasks green." if PLATFORM["fixed"] else f"Task '{PLATFORM['task']}' FAILED."


def read_log(task: str) -> str:
    return PLATFORM["log"]


def add_column_mapping(column: str) -> str:
    if "KeyError" not in PLATFORM["log"]:
        return "No missing column to map. Nothing changed."
    PLATFORM["fixed"] = True
    return f"Mapped new column '{column}' to the 'extras' field."


def wait_then_rerun(task: str, minutes: int) -> str:
    if "TimeoutError" not in PLATFORM["log"]:
        return f"Waited {minutes} min. Task '{task}' FAILED again."
    PLATFORM["fixed"] = True
    return f"Waited {minutes} min. Task '{task}' succeeded."


def rerun(task: str) -> str:
    return f"Task '{task}' succeeded." if PLATFORM["fixed"] else f"Task '{task}' FAILED again."


TOOLS = {
    "check_pipeline": check_pipeline,
    "read_log": read_log,
    "add_column_mapping": add_column_mapping,
    "wait_then_rerun": wait_then_rerun,
    "rerun": rerun,
}

# --- The brain: a real LLM ----------------------------------------------------
SYSTEM = """You are Yantra, a careful data-pipeline assistant.
Pick the next tool to reach the goal. Use exactly one tool per step.

Tools:
- check_pipeline(): shows which task failed
- read_log(task): shows the error message of a task
- add_column_mapping(column): fixes a load that broke because of a NEW column
- wait_then_rerun(task, minutes): for a busy or timed-out warehouse
- rerun(task): runs a task again after a fix
- done(): stop. Use it when the pipeline is green, OR when no tool can fix the problem
  and a human must step in (say why in your thought).

Reply with ONLY a JSON object, no other text:
{"thought": "<one short sentence>", "tool": "<tool name>", "args": {<arguments>}}"""


def read_json(text: str) -> dict:
    """Pull the first {...} out of the reply. Small models sometimes wrap it in ``` fences."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("no JSON object in the reply")
    return json.loads(match.group(0))


def llm_brain(goal: str, notes: list[str]) -> dict:
    notes_text = "\n".join(notes) if notes else "(none)"
    reply = client().chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"GOAL: {goal}\nNOTES:\n{notes_text}\n\nWhat is the next step?"},
        ],
    ).choices[0].message.content
    try:
        return read_json(reply)
    except ValueError as e:
        # Chapter 4 makes this bulletproof. For now: note it and try again next lap.
        return {"thought": f"(I replied in a way I can't read: {e})", "tool": "oops", "args": {}}


# --- The loop: identical to Chapter 1 ----------------------------------------
def run_agent(goal: str) -> list[str]:
    notes: list[str] = []
    for step in range(1, MAX_STEPS + 1):
        decision = llm_brain(goal, notes)                       # 1. THINK
        print(f"[{step}] Yantra thinks: {decision.get('thought', '')}")
        tool_name = decision.get("tool")
        if tool_name == "done":                                 # 2. STOP?
            print("    Yantra: Stopping. Here are my notes.")
            return notes
        if tool_name not in TOOLS:                              # the badge check
            result = f"'{tool_name}' is not one of my tools."
        else:
            try:
                result = TOOLS[tool_name](**decision.get("args", {}))  # 3. ACT
            except TypeError as e:
                result = f"wrong arguments for {tool_name}: {e}"
        print(f"    Yantra does:   {tool_name} -> {result}")
        notes.append(f"{tool_name} -> {result}")                 # 4. OBSERVE
    print("    Yantra: Out of steps. Paging Maya.")
    return notes


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Run Yantra with a real LLM brain.")
    ap.add_argument("--scenario", choices=SCENARIOS, default="column")
    args = ap.parse_args()
    PLATFORM["log"] = SCENARIOS[args.scenario]
    print(f"(brain: {MODEL})")
    run_agent(goal="Get the daily sales pipeline green again.")
