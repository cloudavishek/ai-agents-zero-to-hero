# Lab Ticket CH09: Yantra remembers your coffee order

**Time:** about 60 minutes · **Needs:** Laptop Setup Part 9 (`pip install -c constraints.txt langgraph-checkpoint-sqlite`)

Three kinds of memory: the conversation (per thread, saved by a checkpointer), a running summary of older turns, and long-term facts in a SQLite table the customer can see and delete.

```bash
cd labs/ch09-memory
```

## Tasks

1. **Demo.** `python solution/coffee_bot.py --demo`. Watch the usual order survive a new visit (`/new`).
2. **Chat.** `python solution/coffee_bot.py --user you`. Tell it your usual, start a new visit, ask for "the usual". Try `/memories` and `/forget N`.
3. **What gets stored?** Tell it a card number or a health detail. It should not be remembered. If it is, tighten `EXTRACT`.
4. **Tidy the desk.** In `starter/coffee_bot.py`, write `compact()` (TODO). Chat for ten turns and check the message count stays small.
5. **Look inside.** Open `.state/memories.sqlite` (VS Code's SQLite viewer or `sqlite3`). Everything Yantra "knows" is a row you can read.
6. **Security checklist:** what personal data is stored, where, for how long, and how a customer deletes it.

## Done when

The usual order survives a new visit, `/forget` really forgets, and a long chat stays within a few messages plus a summary.
