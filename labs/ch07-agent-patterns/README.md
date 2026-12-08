# Lab Ticket CH07: The research sidekick, with citations

**Time:** about 60 minutes · **Needs:** Parts 1–5; nothing new to install

Five patterns, each a small function, wired into one assistant that answers questions from the team's notes (`notes/`) and cites them: **routing, orchestrator, workers with fan-out, chaining, and draft-and-critique**. A call budget stops it running away.

```bash
cd labs/ch07-agent-patterns
```

## Tasks

1. **Run it.** `python solution/sidekick.py "When does the nightly pipeline start?"` (simple route) and with no arguments (research route). Read the trace.
2. **Starter.** Run `python starter/sidekick.py` with the default question. It works, but its critic approves everything.
3. **Fan out.** Make `research()` in the starter run workers in parallel. Time both versions.
4. **Write the critic.** Finish `critique()`: code checks citations, then an LLM review. Ask something the notes don't cover (*"What is our parking policy?"*) and check the answer says so.
5. **Budget.** Set `BUDGET["max"] = 4` and run a research question. What happens, and is that the right behaviour?
6. **Security checklist:** the notes are data (the prompts say so); the sidekick has no write tools; the trace shows every step.

## Done when

Every sentence in your answers carries a real `[note.md]` citation, and the critic catches a made-up one.

## Files

| File | Purpose |
| --- | --- |
| `notes/` | Eight short team notes (made up) |
| `solution/sidekick.py` | All five patterns, wired together |
| `starter/sidekick.py` | Sequential workers and a critic that approves everything |
