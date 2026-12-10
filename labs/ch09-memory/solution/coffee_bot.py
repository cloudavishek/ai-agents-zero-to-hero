"""SOLUTION. Yantra at the counter: remembers your coffee order, and lets you see and delete what it knows.

Three kinds of memory, each kept where it belongs:
  SHORT-TERM  the conversation so far, saved per thread by a LangGraph checkpointer
  SUMMARY     older turns squeezed into a few lines, so the desk never overflows
  LONG-TERM   durable facts about a customer, in a plain SQLite table they can inspect

    python coffee_bot.py --user priya            # chat; /memories /forget N /new /quit
    python coffee_bot.py --demo                  # a scripted two-visit demo
"""
import argparse
import sqlite3
import sys
import uuid
from pathlib import Path

import instructor
from langchain_core.messages import HumanMessage, RemoveMessage, SystemMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, chat_model, client   # noqa: E402

STATE = HERE.parent / ".state"
STATE.mkdir(exist_ok=True)
KEEP_LAST = 6            # messages kept word for word; older ones get summarized


# --- Long-term memory: a table you can read with your own eyes -----------------
db = sqlite3.connect(STATE / "memories.sqlite", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY, user TEXT, fact TEXT, "
           "created TEXT DEFAULT CURRENT_TIMESTAMP)")


def recall(user: str) -> list[tuple[int, str]]:
    return db.execute("SELECT id, fact FROM memories WHERE user = ? ORDER BY id", (user,)).fetchall()


def remember(user: str, fact: str) -> None:
    if fact not in [f for _, f in recall(user)]:
        db.execute("INSERT INTO memories (user, fact) VALUES (?, ?)", (user, fact))
        db.commit()


def forget(user: str, number: int) -> bool:
    """Forget the memory shown as `number` in /memories (1, 2, 3... for this customer)."""
    rows = recall(user)
    if not 1 <= number <= len(rows):
        return False
    db.execute("DELETE FROM memories WHERE id = ?", (rows[number - 1][0],))
    db.commit()
    return True


class Facts(BaseModel):
    facts: list[str] = Field(default_factory=list, description="Short, durable facts; empty if none")


EXTRACT = """Extract durable facts worth remembering about this customer from their message:
their name or what to call them, and food and drink preferences (their usual order, milk, sugar).
Never extract payment details, health information, addresses or anything they ask you not to keep.
Most messages contain no durable facts: then return an empty list."""
extractor = instructor.from_openai(client(), mode=instructor.Mode.JSON)


# --- The graph ------------------------------------------------------------------
class State(MessagesState):
    user: str
    summary: str


def respond(state: State):
    facts = "\n".join(f for _, f in recall(state["user"])) or "(nothing yet)"
    system = ("You are Yantra at the Chai & Chips counter. Be brief and friendly.\n"
              f"What you remember about this customer:\n{facts}\n"
              f"Earlier in this visit: {state.get('summary') or '(nothing)'}")
    return {"messages": [chat_model().invoke([SystemMessage(system)] + state["messages"])]}


def learn(state: State):
    last_user = next(m.content for m in reversed(state["messages"]) if m.type == "human")
    found = extractor.chat.completions.create(
        model=MODEL, response_model=Facts, max_retries=1, temperature=0,
        messages=[{"role": "system", "content": EXTRACT}, {"role": "user", "content": last_user}])
    for fact in found.facts:
        remember(state["user"], fact)
    return {}


def compact(state: State):
    """Keep the last few messages; fold everything older into the running summary."""
    old = state["messages"][:-KEEP_LAST]
    if not old:
        return {}
    text = "\n".join(f"{m.type}: {m.content}" for m in old)
    summary = client().chat.completions.create(model=MODEL, temperature=0, messages=[
        {"role": "system", "content": "Summarize the conversation so far in at most 3 short lines."},
        {"role": "user", "content": f"Previous summary: {state.get('summary', '')}\n\n{text}"},
    ]).choices[0].message.content
    return {"summary": summary, "messages": [RemoveMessage(id=m.id) for m in old]}


def build(checkpointer):
    g = StateGraph(State)
    g.add_node("respond", respond)
    g.add_node("learn", learn)
    g.add_node("compact", compact)
    g.add_edge(START, "respond")
    g.add_edge("respond", "learn")
    g.add_edge("learn", "compact")
    g.add_edge("compact", END)
    return g.compile(checkpointer=checkpointer)


def say(app, user: str, thread: str, text: str) -> str:
    cfg = {"configurable": {"thread_id": thread}}
    out = app.invoke({"messages": [HumanMessage(text)], "user": user}, cfg)
    return out["messages"][-1].content


def command(user: str, line: str) -> str | None:
    if line == "/memories":
        rows = recall(user)
        return "\n".join(f"  {n}: {f}" for n, (_, f) in enumerate(rows, 1)) or "  (I don't remember anything about you.)"
    if line.startswith("/forget "):
        return "  Forgotten." if forget(user, int(line.split()[1])) else "  No memory with that number."
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="priya")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()

    with SqliteSaver.from_conn_string(str(STATE / "threads.sqlite")) as saver:
        app = build(saver)
        thread = str(uuid.uuid4())
        if args.demo:
            args.user = "demo"                                    # never touches a real customer's memories
            db.execute("DELETE FROM memories WHERE user = ?", (args.user,))
            db.commit()
            script = ["Hi! Please call me Priya. My usual is a masala chai with oat milk, less sugar.",
                      "Thanks, that's all for today.", "/new", "Morning! The usual, please.",
                      "/memories", "/forget 1", "/memories"]
        print(f"(brain: {MODEL})  Commands: /memories  /forget N  /new  /quit")
        while True:
            line = script.pop(0) if args.demo and script else (None if args.demo else input("you> ").strip())
            if line is None or line == "/quit":
                break
            if args.demo:
                print(f"you> {line}")
            if line == "/new":
                thread = str(uuid.uuid4())
                print("  (new visit: short-term memory is empty, long-term memory stays)")
                continue
            reply = command(args.user, line)
            print(reply if reply is not None else f"yantra> {say(app, args.user, thread, line)}")
