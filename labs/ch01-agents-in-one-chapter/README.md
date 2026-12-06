# Lab Ticket CH01: Pip's first shift

**Time:** about 45 minutes · **Needs:** Chapter 1 Laptop Setup done

Pip, our junior agent, is covering Maya's 2 a.m. on-call. Pip's "brain" is a few `if` statements for now, so you can see the agent loop with nothing hidden. Chapter 3 swaps in a real LLM.

## Tasks

1. **Watch the loop.** Run
   ```bash
   python labs/ch01-agents-in-one-chapter/starter/pip_loop.py
   ```
   Label each printed line THINK, ACT or OBSERVE.
2. **Teach Pip something new.** Run with `--scenario timeout`. Pip gives up on the `TimeoutError`.
   Add a tool `wait_then_rerun(task, minutes)` and a rule in `fake_brain()` so Pip waits and retries.
   Check yourself against `solution/pip_loop.py`.
3. **Shorten the leash.** Set `MAX_STEPS = 2` and run again. What happens, and why is that a good thing?
4. **Map your own job.** Fill in [`use_case_worksheet.md`](use_case_worksheet.md): three tasks from your work, each labelled chatbot, workflow or agent, with one sentence on why.

## Done when

- Pip finishes both scenarios (`column` and `timeout`).
- Your worksheet has three rows.

## Files

| File | Purpose |
| --- | --- |
| `check_setup.py` | Checks Python, the virtual environment, Git and the `code` command |
| `starter/pip_loop.py` | The agent loop with a fake brain; your starting point |
| `solution/pip_loop.py` | One possible answer to task 2 |
| `use_case_worksheet.md` | Task 4 |
