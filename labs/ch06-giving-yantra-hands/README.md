# Lab CH06: Yantra gets a toolbelt

**Time:** 60 min · **Setup:** [Chapter 6](../../setup/README.md#chapter-6-tools) (nothing new) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch06-giving-yantra-hands
```

Every run starts from the same broken night: `platform_seed/` is copied to `.state/`.

## 1. What the model sees

```bash
python try_tools.py
```

No model needed. You see one tool exactly as it's sent, then good and bad calls:

```text
read_log({"task": "../../.env"})
  -> ERROR: read_log failed: unknown task '../../.env'. Known tasks: extract_orders, load_sales, build_dashboard

preview_file({"file": "sales_2026_12_06.csv", "rows": 500})
  -> ERROR: bad arguments for preview_file: rows: Input should be less than or equal to 20
```

Bad calls come back as text, not crashes.

## 2. Read the toolbelt

Open `platform_tools.py` and find:

1. The allowlist in `read_log`
2. The row limit in `PreviewArgs`
3. The two tools that need approval

<details><summary>Answer</summary>

1. `if task not in _runs()`: only known task names, never a file path.
2. `rows: int = Field(3, ge=1, le=20)`
3. `add_column_mapping` and `rerun_task` (`risk="write"`)
</details>

## 3. Finish the loop

In `starter/yantra_hands.py`, finish the TODO so tool results go back to the model. Then:

```bash
python starter/yantra_hands.py
```

Approve both write tools when asked. Expect: list failed tasks → read the log → preview the file → map `promo_code` → rerun `load_sales` → success.

<details><summary>Answer</summary>

```python
messages.append(reply.model_dump(exclude_none=True))    # keep the request in the history
for call in reply.tool_calls:
    name, raw = call.function.name, call.function.arguments
    print(f"[{step}] Yantra calls {name}({raw})")
    result = dispatch(name, raw, approve)
    print("    -> " + result.replace("\n", "\n       "))
    messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
```
</details>

## 4. Say no

```bash
python solution/yantra_hands.py --approve none
```

Each write tool returns `DENIED: ...`. Yantra should explain what it wanted to do, then stop.

## 5. Add a tool

Add `count_rows(file)` to `platform_tools.py`: read risk, incoming files only. Then ask Yantra to check the row count before rerunning.

<details><summary>Answer</summary>

```python
class FileArgs(BaseModel):
    file: str = Field(description="File name in the incoming folder, e.g. 'sales_2026_12_06.csv'")


def count_rows(file: str) -> str:
    """Count the data rows in a file waiting in the incoming folder."""
    allowed = {p.name for p in (STATE / "incoming").glob("*.csv")}
    if file not in allowed:
        raise ValueError(f"no such incoming file '{file}'. Files: {', '.join(sorted(allowed))}")
    with open(STATE / "incoming" / file, newline="") as f:
        return f"{sum(1 for _ in f) - 1} data rows"
```

And in the `TOOLS` list:

```python
    Tool(name="count_rows", func=count_rows, args=FileArgs),
```
</details>

## 6. Security check

For each tool: what can it touch? Does it need approval? What gets printed?

## Done when

- [ ] Yantra fixes the night with your approval
- [ ] With `--approve none`, it stops and explains
- [ ] Every bad call in `try_tools.py` comes back as text

## Troubleshooting

| Error | Fix |
| --- | --- |
| `NotImplementedError: Handle reply.tool_calls` | Step 3 isn't finished |
| The model answers without calling any tool | Small models sometimes skip tools: run again, or try `qwen3:8b` or a free API |
| `ERROR: bad arguments` in a loop | The model keeps guessing wrong: read the message it got; the step limit stops it |
