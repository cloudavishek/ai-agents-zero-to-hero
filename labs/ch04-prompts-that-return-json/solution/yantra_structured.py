"""SOLUTION. Yantra's brain, now with a schema: no more unreadable replies.

Same agent as Chapter 3. The only change is llm_brain(): it asks Instructor
for a Decision object instead of parsing JSON by hand, and the tool name can
only be one of Yantra's real tools.

    python yantra_structured.py --scenario permission
"""
import argparse
import sys
from pathlib import Path
from typing import Literal

import instructor
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / "ch03-your-free-llm-stack" / "solution"))
from llm import MODEL, client   # noqa: E402
import yantra_llm as ch03                       # noqa: E402  (tools, loop and scenarios from Chapter 3)


class Decision(BaseModel):
    thought: str = Field(description="One short sentence: why this step")
    tool: Literal["check_pipeline", "read_log", "add_column_mapping",
                  "wait_then_rerun", "rerun", "done"]
    args: dict[str, str | int] = Field(default_factory=dict)


llm = instructor.from_openai(client(), mode=instructor.Mode.JSON)


def structured_brain(goal: str, notes: list[str]) -> dict:
    decision = llm.chat.completions.create(
        model=MODEL, response_model=Decision, max_retries=2, temperature=0,
        messages=[
            {"role": "system", "content": ch03.SYSTEM},
            {"role": "user", "content": f"GOAL: {goal}\nNOTES:\n{chr(10).join(notes) or '(none)'}\n\nWhat is the next step?"},
        ],
    )
    return decision.model_dump()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", choices=ch03.SCENARIOS, default="column")
    args = ap.parse_args()
    ch03.PLATFORM["log"] = ch03.SCENARIOS[args.scenario]
    ch03.llm_brain = structured_brain           # swap the brain; keep everything else
    print(f"(brain: {MODEL}, with a schema)")
    ch03.run_agent(goal="Get the daily sales pipeline green again.")
