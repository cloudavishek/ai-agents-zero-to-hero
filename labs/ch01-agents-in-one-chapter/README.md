# Lab Ticket CH01: Yantra's first shift

**Time:** about 45 minutes · **Needs:** Chapter 1 Laptop Setup done

Yantra, our junior agent, is covering Maya's 2 a.m. on-call. Yantra's "brain" is a few `if` statements for now, so you can see the agent loop with nothing hidden. Chapter 3 swaps in a real LLM.

## Tasks

1. **Watch the loop.** Run
   ```bash
   python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py
   ```
   Label each printed line THINK, ACT or OBSERVE.
2. **Teach Yantra something new.** Run with `--scenario timeout`. Yantra gives up on the `TimeoutError`.
   Add a tool `wait_then_rerun(task, minutes)` and a rule in `fake_brain()` so Yantra waits and retries.
   Check yourself against `solution/yantra_loop.py`.
3. **Shorten the leash.** Set `MAX_STEPS = 2` and run again. What happens, and why is that a good thing?
4. **Map your own job.** Fill in [`use_case_worksheet.md`](use_case_worksheet.md): three tasks from your work, each labelled chatbot, workflow or agent, with one sentence on why.

## Done when

- Yantra finishes both scenarios (`column` and `timeout`).
- Your worksheet has three rows.

## Files

| File | Purpose |
| --- | --- |
| `check_setup.py` | Checks Python, the virtual environment, Git and the `code` command |
| `starter/yantra_loop.py` | The agent loop with a fake brain; your starting point |
| `solution/yantra_loop.py` | One possible answer to task 2 |
| `use_case_worksheet.md` | Task 4 |
