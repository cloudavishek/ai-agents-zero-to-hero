"""STARTER. Yantra rebuilt as a LangGraph graph, with a human approval step.

Same toolbelt as Chapter 6, same model from .env. What's new:
  - the loop is a graph: an 'agent' node, a 'tools' node and a conditional edge,
  - a checkpointer saves the state after every step (thread_id = one conversation),
  - write tools call interrupt(): the graph pauses until a human answers.

    python yantra_graph.py                 # asks you at each approval
    python yantra_graph.py --approve all   # lab shortcut
"""
import argparse
import sys
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import StructuredTool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Command, interrupt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.append(str(HERE.parent.parent / "ch06-giving-yantra-hands"))      # after our own llm.py
from llm import MODEL, chat_model                       # noqa: E402
import platform_tools as pt                              # noqa: E402  (Chapter 6's toolbelt)

SYSTEM = SystemMessage("""You are Yantra, a careful data-pipeline assistant for Chai & Chips.
Use the tools to find out what failed and why, fix it if a tool can, and rerun.
Look before you change anything. If a tool returns ERROR, correct your call.
If DENIED, stop and explain. Finish with a short summary for the on-call engineer.""")


def with_approval(tool: pt.Tool):
    """Wrap a 'write' tool so it pauses the graph and waits for a human first."""
    def guarded(**kwargs):
        answer = interrupt({"tool": tool.name, "args": kwargs})     # <- the graph stops here
        if answer != "yes":
            return f"DENIED: a human did not approve {tool.name}."
        return tool.func(**kwargs)
    return guarded


def langchain_tools() -> list[StructuredTool]:
    out = []
    for t in pt.TOOLS.values():
        func = with_approval(t) if t.risk == "write" else t.func
        out.append(StructuredTool.from_function(
            func=func, name=t.name, description=t.func.__doc__.strip(),
            args_schema=t.args))
    return out


def build_graph(checkpointer):
    tools = langchain_tools()
    model = chat_model().bind_tools(tools)

    def agent(state: MessagesState):
        return {"messages": [model.invoke([SYSTEM] + state["messages"])]}

    graph = StateGraph(MessagesState)
    # TODO (Lab CH08, step 1): draw Yantra's loop as a graph.
    #   - add an "agent" node (the function above) and a "tools" node: ToolNode(tools)
    #   - START -> "agent"
    #   - "agent" -> tools_condition  (goes to "tools" if the model asked for tools, else END)
    #   - "tools" -> "agent"
    raise NotImplementedError("Add the nodes and edges - see the TODO above")
    return graph.compile(checkpointer=checkpointer)


def show(update: dict) -> None:
    for node, data in update.items():
        if node == "__interrupt__" or not data:
            continue
        for m in data["messages"]:
            for call in getattr(m, "tool_calls", []) or []:
                print(f"[{node}] calls {call['name']}({call['args']})")
            if m.type == "tool":
                print(f"[{node}] -> {str(m.content)[:160]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--approve", choices=["ask", "all", "none"], default="ask")
    args = ap.parse_args()
    pt.reset_platform()
    app = build_graph(InMemorySaver())
    config = {"configurable": {"thread_id": "night-2026-12-07"}, "recursion_limit": 20}
    print(f"(brain: {MODEL})")

    payload = {"messages": [HumanMessage("Last night's pipeline run had problems. Sort it out.")]}
    while True:
        for update in app.stream(payload, config, stream_mode="updates"):
            show(update)
        state = app.get_state(config)
        if not state.interrupts:                    # finished, not paused
            break
        req = state.interrupts[0].value
        if args.approve == "ask":
            answer = input(f"  APPROVE {req['tool']}({req['args']})? [y/N] ").strip().lower()
            answer = "yes" if answer == "y" else "no"
        else:
            answer = "yes" if args.approve == "all" else "no"
            print(f"  (auto-{'approved' if answer == 'yes' else 'denied'} {req['tool']}{req['args']})")
        payload = Command(resume=answer)            # continue from exactly where it paused

    print("\nYantra's report:\n" + app.get_state(config).values["messages"][-1].content)
