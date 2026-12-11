# Lab CH01: Yantra's first shift

**Time:** 45 min · **Setup:** [Chapter 1](../../setup/README.md#chapter-1-python-git-vs-code-and-the-repo) · **Model:** none

**[Keep running](../../setup/README.md#what-to-keep-running):** nothing

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Run everything from the repo root, with `(.venv)` in the prompt.

## 0. Check your laptop

```bash
python labs/ch01-agents-in-one-chapter/check_setup.py
```

Expect four `[ OK ]` lines. Fix any `[FAIL]` with the tip it prints.

## 1. Watch the loop

```bash
python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py
```

Expect:

```text
[1] Yantra thinks: First, look at the pipeline.
    Yantra does:   check_pipeline -> Task 'load_sales' FAILED.
...
[5] Yantra thinks: Pipeline is green. I'm done.
    Yantra: Stopping. Here are my notes.
```

Label each line THINK, ACT or OBSERVE.

## 2. Add a tool

```bash
python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py --scenario timeout
```

Yantra gives up at lap 3. Fix it in `starter/yantra_loop.py`:

1. Below `rerun()`, add:
   ```python
   def wait_then_rerun(task: str, minutes: int) -> str:
       PLATFORM["fixed"] = True
       return f"Waited {minutes} min. Task '{task}' succeeded."
   ```
2. Add `"wait_then_rerun": wait_then_rerun,` to `TOOLS`.
3. In `fake_brain()`, above the `# TODO` line, add:
   ```python
   if "TimeoutError" in seen and "succeeded" not in seen:
       return {"thought": "The warehouse was busy. Wait, then retry.",
               "tool": "wait_then_rerun",
               "args": {"task": "load_sales", "minutes": 10}}
   ```
4. Run both scenarios again. Both should end with `Pipeline is green. I'm done.`

Stuck? Compare with `solution/yantra_loop.py`.

## 3. Shorten the leash

Set `MAX_STEPS = 2`, run again. Expect `Out of steps. Paging Maya.` Set it back to 6.

## 4. Map your job

Fill in `use_case_worksheet.md`: three tasks from your work, each marked chatbot, workflow or agent.

## 5. Security check

Which tools change something? Which only read? What stops Yantra calling a tool not in `TOOLS`?

## Done when

- [ ] Both scenarios end green
- [ ] Worksheet has three rows

## Troubleshooting

| Error | Fix |
| --- | --- |
| `python` not found | Use `python3` (macOS/Linux) |
| `KeyError: 'wait_then_rerun'` | Add it to `TOOLS` |
| Still gives up on timeout | Move your rule above the last `return` |
