"""SOLUTION. The same agent in a few lines, with LangChain's prebuilt create_agent.

Use this once you understand the hand-built graph in yantra_graph.py: it builds
the same agent -> tools -> agent loop for you. Approvals still come from the
wrapped tools, so it pauses in exactly the same places.

    python yantra_prebuilt.py --approve all
"""
import argparse
import sys
from pathlib import Path

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from yantra_graph import SYSTEM, chat_model, langchain_tools, pt   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--approve", choices=["all", "none"], default="all")
args = ap.parse_args()

pt.reset_platform()
agent = create_agent(chat_model(), langchain_tools(), system_prompt=SYSTEM.content,
                     checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "prebuilt-1"}}

result = agent.invoke({"messages": [{"role": "user", "content": "Last night's run had problems. Sort it out."}]}, config)
while agent.get_state(config).interrupts:
    req = agent.get_state(config).interrupts[0].value
    print(f"  (auto-{'approved' if args.approve == 'all' else 'denied'} {req['tool']}{req['args']})")
    result = agent.invoke(Command(resume="yes" if args.approve == "all" else "no"), config)

print(result["messages"][-1].content)
