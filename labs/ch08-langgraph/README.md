# Lab Ticket CH08: Port Yantra to LangGraph

**Time:** about 75 minutes · **Needs:** Laptop Setup Part 8 (`pip install -c constraints.txt langchain langchain-openai langgraph`)

The Chapter 6 agent, rebuilt as a graph: an `agent` node, a `tools` node, a conditional edge, a checkpointer, and an approval pause using `interrupt()`. Same toolbelt, same `.env`.

```bash
cd labs/ch08-langgraph
```

## Tasks

1. **Draw the graph.** In `starter/yantra_graph.py`, add the nodes and edges (TODO). Run it.
2. **Approve and deny.** Run the solution with `--approve ask`, saying yes once and no once. Where exactly does the graph pause?
3. **Inspect the state.** After a run, print `app.get_state(config).values["messages"]` and count the messages.
4. **Prebuilt.** Run `python solution/yantra_prebuilt.py`. Compare its length with your hand-built graph.
5. **Through the gateway.** Point `.env` at your Chapter 5 gateway and run again. No code changes.
6. **Security checklist:** which tools pause for a human? What does the checkpointer store, and where?

## Done when

You can sketch the graph on paper, and Yantra pauses before every write tool.

## Files

| File | Purpose |
| --- | --- |
| `solution/yantra_graph.py` | Hand-built StateGraph with ToolNode, checkpointer and interrupts |
| `solution/yantra_prebuilt.py` | The same agent with `create_agent` |
| `starter/yantra_graph.py` | Nodes and edges left for you |
| `llm.py` | Adds `chat_model()`: a LangChain model on the same `.env` plug |

Uses `../ch06-giving-yantra-hands/platform_tools.py`.
