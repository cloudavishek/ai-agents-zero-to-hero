"""SOLUTION. Yantra's first shift: an agent loop with a fake brain (no LLM yet).

Run it:
    python yantra_loop.py                    # the missing-column failure
    python yantra_loop.py --scenario timeout # the failure Yantra can't handle yet

Chapter 3 swaps fake_brain() for a real LLM. Everything else stays.
"""
import argparse

MAX_STEPS = 6  # Yantra's leash: never loop forever

# --- The environment: a pretend data platform ----------------------------
SCENARIOS = {
    "column": "KeyError: column 'promo_code' not found in sales_2026_12_06.csv",
    "timeout": "TimeoutError: warehouse busy, query cancelled after 300s",
}
PLATFORM = {"task": "load_sales", "log": "", "fixed": False}


# --- Tools: the ONLY things Yantra is allowed to do ---------------------------
def check_pipeline() -> str:
    if PLATFORM["fixed"]:
        return "All tasks green."
    return f"Task '{PLATFORM['task']}' FAILED."


def read_log(task: str) -> str:
    return PLATFORM["log"]


def add_column_mapping(column: str) -> str:
    PLATFORM["fixed"] = True
    return f"Mapped new column '{column}' to the 'extras' field."


def wait_then_rerun(task: str, minutes: int) -> str:
    # Lab solution: a busy warehouse usually clears; wait, then try again.
    PLATFORM["fixed"] = True
    return f"Waited {minutes} min. Task '{task}' succeeded."


def rerun(task: str) -> str:
    if PLATFORM["fixed"]:
        return f"Task '{task}' succeeded."
    return f"Task '{task}' FAILED again."


TOOLS = {
    "check_pipeline": check_pipeline,
    "read_log": read_log,
    "add_column_mapping": add_column_mapping,
    "rerun": rerun,
    "wait_then_rerun": wait_then_rerun,
}


# --- The brain: hand-written rules standing in for an LLM -----------------
def fake_brain(goal: str, notes: list[str]) -> dict:
    """Decide the next step from what Yantra has seen so far."""
    seen = " ".join(notes)
    if not notes:
        return {"thought": "First, look at the pipeline.",
                "tool": "check_pipeline", "args": {}}
    if "FAILED" in notes[-1] and "Error" not in seen:
        return {"thought": "Something failed. Read the log.",
                "tool": "read_log", "args": {"task": "load_sales"}}
    if "KeyError" in seen and "Mapped" not in seen:
        return {"thought": "A new column broke the load. Map it.",
                "tool": "add_column_mapping", "args": {"column": "promo_code"}}
    if "Mapped" in seen and "succeeded" not in seen:
        return {"thought": "Fix applied. Rerun the task.",
                "tool": "rerun", "args": {"task": "load_sales"}}
    if "TimeoutError" in seen and "succeeded" not in seen:
        return {"thought": "The warehouse was busy. Wait, then retry.",
                "tool": "wait_then_rerun", "args": {"task": "load_sales", "minutes": 10}}
    if "succeeded" in seen:
        return {"thought": "Pipeline is green. I'm done.", "tool": "done", "args": {}}
    return {"thought": "I don't recognise this. Asking a human.", "tool": "done", "args": {}}


# --- The loop: think, act, observe, repeat --------------------------------
def run_agent(goal: str) -> list[str]:
    notes: list[str] = []
    for step in range(1, MAX_STEPS + 1):
        decision = fake_brain(goal, notes)                  # 1. THINK
        print(f"[{step}] Yantra thinks: {decision['thought']}")
        if decision["tool"] == "done":                      # 2. STOP?
            print("    Yantra: Stopping. Here are my notes.")
            return notes
        result = TOOLS[decision["tool"]](**decision["args"])  # 3. ACT
        print(f"    Yantra does:   {decision['tool']} -> {result}")
        notes.append(f"{decision['tool']} -> {result}")      # 4. OBSERVE
    print("    Yantra: Out of steps. Paging Maya.")
    return notes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Yantra's first shift.")
    parser.add_argument("--scenario", choices=SCENARIOS, default="column")
    args = parser.parse_args()
    PLATFORM["log"] = SCENARIOS[args.scenario]
    run_agent(goal="Get the daily sales pipeline green again.")
