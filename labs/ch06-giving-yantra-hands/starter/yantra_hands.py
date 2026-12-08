"""STARTER. Yantra with real hands: native tool calling, in plain Python.

    python yantra_hands.py                 # asks you before any 'write' tool
    python yantra_hands.py --approve all   # say yes to everything (lab use only!)
    python yantra_hands.py --approve none  # say no to everything

No frameworks: the loop, the messages and the tool dispatch are all here.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, client                                  # noqa: E402
from platform_tools import dispatch, reset_platform, schemas   # noqa: E402

MAX_STEPS = 8
SYSTEM = """You are Yantra, a careful data-pipeline assistant for Chai & Chips.
Use the tools to find out what failed and why, fix it if a tool can, and rerun.
Rules:
- Look before you change anything: read logs and files first.
- Only use add_column_mapping for a column that is genuinely NEW in the file.
- If a tool returns ERROR, read it and correct your call. If DENIED, stop and explain.
- When you are finished, reply with a short summary for the on-call engineer:
  what failed, the cause, what you changed, and the current status."""


def make_approver(mode: str):
    def approve(name: str, args: dict) -> bool:
        if mode == "all":
            print(f"    (auto-approved {name} {args})")
            return True
        if mode == "none":
            print(f"    (auto-denied {name} {args})")
            return False
        return input(f"    Yantra wants to run {name}({args}). Allow? [y/N] ").strip().lower() == "y"
    return approve


def run(goal: str, approve) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": goal}]
    for step in range(1, MAX_STEPS + 1):
        reply = client().chat.completions.create(
            model=MODEL, messages=messages, tools=schemas(), temperature=0,
        ).choices[0].message

        if not reply.tool_calls:                                # no tool wanted: that's the answer
            return reply.content

        # TODO (Lab CH06, step 3): the model wants tools. For it to see the results:
        #   1. append the assistant's request:  messages.append(reply.model_dump(exclude_none=True))
        #   2. for each call in reply.tool_calls:
        #        result = dispatch(call.function.name, call.function.arguments, approve)
        #        print it, then append {"role": "tool", "tool_call_id": call.id, "content": result}
        raise NotImplementedError("Handle reply.tool_calls - see the TODO above")
    return "Out of steps. Paging Maya with my notes."


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--approve", choices=["ask", "all", "none"], default="ask")
    args = ap.parse_args()
    reset_platform()
    print(f"(brain: {MODEL})")
    print("\nYantra's report:\n" + run("Last night's pipeline run had problems. Sort it out.",
                                       make_approver(args.approve)))
    final = json.loads((HERE.parent / ".state/platform/runs.json").read_text())
    print("\nPlatform now:", {t: r["status"] for t, r in final.items()})
