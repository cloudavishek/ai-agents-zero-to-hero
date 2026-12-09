# Lab Ticket CH01: Yantra's first shift

**Time:** about 45 minutes · **Needs:** [Laptop Setup Part 1](../../setup/README.md#part-1-python-git-vs-code-and-the-repo) · **Model:** none yet

Yantra, our junior agent, is covering Maya's 2 a.m. on-call. Yantra's "brain" is a few `if` statements for now, so you can see the agent loop with nothing hidden: **think → act → observe → repeat**. Chapter 3 swaps in a real LLM.

## Before you start

Open the repo folder in VS Code, open a terminal (**Terminal → New Terminal**) and check that the prompt starts with `(.venv)`. Then run every command below **from the repo root** (the `ai-agents-zero-to-hero` folder).

```bash
python labs/ch01-agents-in-one-chapter/check_setup.py
```

**You should see** four `[ OK ]` lines and `All good. Yantra is ready for its first shift.` Any `[FAIL]` line prints a tip; fix it with [Laptop Setup Part 1](../../setup/README.md#part-1-python-git-vs-code-and-the-repo) before going on.

---

## Step 1: Watch the loop (5 min)

1. Run:
   ```bash
   python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py
   ```
2. **You should see** five numbered laps:
   ```text
   [1] Yantra thinks: First, look at the pipeline.
       Yantra does:   check_pipeline -> Task 'load_sales' FAILED.
   [2] Yantra thinks: Something failed. Read the log.
       Yantra does:   read_log -> KeyError: column 'promo_code' not found in sales_2026_12_06.csv
   [3] Yantra thinks: A new column broke the load. Map it.
       Yantra does:   add_column_mapping -> Mapped new column 'promo_code' to the 'extras' field.
   [4] Yantra thinks: Fix applied. Rerun the task.
       Yantra does:   rerun -> Task 'load_sales' succeeded.
   [5] Yantra thinks: Pipeline is green. I'm done.
       Yantra: Stopping. Here are my notes.
   ```
3. On paper, label each line: **THINK** (the `thinks:` lines), **ACT** (the tool name after `does:`) and **OBSERVE** (the text after `->`).

## Step 2: Teach Yantra something new (20 min)

1. Run the second scenario:
   ```bash
   python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py --scenario timeout
   ```
   **You should see** Yantra give up at lap 3: `I don't recognise this. Asking a human.`
2. Open `labs/ch01-agents-in-one-chapter/starter/yantra_loop.py` in VS Code.
3. **Add a tool.** Below `rerun()` (around line 37), add:
   ```python
   def wait_then_rerun(task: str, minutes: int) -> str:
       PLATFORM["fixed"] = True
       return f"Waited {minutes} min. Task '{task}' succeeded."
   ```
4. **Allow it.** Add `"wait_then_rerun": wait_then_rerun,` to the `TOOLS` dictionary. A tool that isn't in `TOOLS` can't be used, even if the brain asks for it.
5. **Teach the brain.** Find `# TODO (Lab Ticket, task 2)` in `fake_brain()` (around line 69). Just **above** it, add a rule:
   ```python
   if "TimeoutError" in seen and "succeeded" not in seen:
       return {"thought": "The warehouse was busy. Wait, then retry.",
               "tool": "wait_then_rerun",
               "args": {"task": "load_sales", "minutes": 10}}
   ```
6. Save, and run the `--scenario timeout` command again. **You should see:**
   ```text
   [3] Yantra thinks: The warehouse was busy. Wait, then retry.
       Yantra does:   wait_then_rerun -> Waited 10 min. Task 'load_sales' succeeded.
   [4] Yantra thinks: Pipeline is green. I'm done.
   ```
7. Run the first scenario again (no `--scenario`). It must still work: a new rule must not break an old one.

- **Hint:** the rules in `fake_brain()` run top to bottom, and the first match wins. Your rule must come before the final "Asking a human" line.
- **Stuck?** Compare your file with the solution: in VS Code, right-click `starter/yantra_loop.py` → **Select for Compare**, then right-click `solution/yantra_loop.py` → **Compare with Selected**.

## Step 3: Shorten the leash (5 min)

1. In `starter/yantra_loop.py`, change line 11 to `MAX_STEPS = 2`. Save.
2. Run the first scenario again. **You should see** Yantra stop after two laps:
   ```text
   Yantra: Out of steps. Paging Maya.
   ```
3. Write one sentence: why is stopping early a *good* thing for an agent? (Think: an agent stuck in a loop at 2 a.m.)
4. Change it back to `MAX_STEPS = 6`.

## Step 4: Map your own job (15 min)

1. Open [`use_case_worksheet.md`](use_case_worksheet.md).
2. Fill in three tasks from your own work. Label each one **chatbot**, **workflow** or **agent**, with one sentence on why (the section *Chatbot, workflow or agent?* in Chapter 1 explains the difference).

## Step 5: Security checklist (2 min)

Answer in one line each: which tools in `TOOLS` could *change* something? Which only *read*? What stops Yantra from calling a tool that isn't in the dictionary?

---

## Done when

- [ ] Both scenarios (`column` and `timeout`) end with `Pipeline is green. I'm done.`
- [ ] You saw `Out of steps. Paging Maya.` with `MAX_STEPS = 2`, and set it back.
- [ ] Your worksheet has three rows.

## If something goes wrong

| You see | Do this |
| --- | --- |
| `python: command not found` or `can't open file` | Use `python3` on macOS/Linux, and run from the repo root |
| `KeyError: 'wait_then_rerun'` | You added the function but not the line in `TOOLS` (step 2.4) |
| Yantra still gives up on the timeout | Your new rule is below the "Asking a human" line; move it up |

## Files

| File | Purpose |
| --- | --- |
| `check_setup.py` | Checks Python, the virtual environment, Git and the `code` command |
| `starter/yantra_loop.py` | The agent loop with a fake brain; your starting point |
| `solution/yantra_loop.py` | One possible answer to step 2 |
| `use_case_worksheet.md` | Step 4 |
