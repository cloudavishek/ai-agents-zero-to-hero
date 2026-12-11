# Lab CH08: Port Yantra to LangGraph

**Time:** 75 min · **Setup:** [Chapter 8](../../setup/README.md#chapter-8-langchain-and-langgraph) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch08-langgraph
```

Same toolbelt (`../ch06-giving-yantra-hands/platform_tools.py`), same `.env`. New: the loop is a graph, a checkpointer saves every step, and write tools pause for a human.

## 1. Draw the graph

In `starter/yantra_graph.py`, finish TODO step 1: two nodes, three edges.

```bash
python starter/yantra_graph.py --approve all
```

Expect the same fix as Chapter 6, ending in `Yantra's report:`.

<details><summary>Answer</summary>

```python
graph.add_node("agent", agent)
graph.add_node("tools", ToolNode(tools))
graph.add_edge(START, "agent")
graph.add_conditional_edges("agent", tools_condition)   # tool calls? -> "tools", else -> END
graph.add_edge("tools", "agent")
```
</details>

## 2. Approve and deny

```bash
python solution/yantra_graph.py
```

Answer `y` to the first `APPROVE ...?` and `n` to the second. Where exactly does the graph pause?

<details><summary>Answer</summary>

Inside the write tool, at `interrupt()`. The state is saved; `Command(resume=...)` carries on from that exact line.
</details>

## 3. Inspect the state

In `solution/yantra_graph.py`, add this as the last line:

```python
print(len(app.get_state(config).values["messages"]), "messages in the saved state")
```

Run step 2 again. Count the human, AI and tool messages.

## 4. Prebuilt

```bash
python solution/yantra_prebuilt.py --approve all
```

Same agent, built by `create_agent`. Compare its length with your graph.

## 5. Through the gateway

Point `.env` at your Chapter 5 gateway (`LLM_BASE_URL=http://localhost:4000`, `LLM_MODEL=yantra-brain`), start it, and rerun step 4. No code changes.

## 6. Security check

Which tools pause for a human? What does the checkpointer store, and where? (Here: in memory, gone when the script ends. Chapter 9 saves it to a file.)

## Done when

- [ ] You can sketch the graph on paper
- [ ] Yantra pauses before every write tool
- [ ] The same code ran against Ollama and the gateway

## Troubleshooting

| Error | Fix |
| --- | --- |
| `NotImplementedError: Add the nodes and edges` | Step 1 isn't finished |
| `GraphRecursionError` | The model looped; the limit (20) stopped it. Run again, or try a bigger model |
| `No module named 'langgraph'` | Redo setup Chapter 8 |
