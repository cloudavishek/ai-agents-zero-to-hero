# Lab Ticket CH10: The job that survives a reboot

**Time:** about 60 minutes · **Needs:** Laptop Setup Parts 1–9; nothing new

A week-long backfill as a LangGraph graph: a plan of small steps, a checkpoint after every step, resume after a crash, idempotent writes, a check on each step, and an approval gate before publishing.

```bash
cd labs/ch10-long-running-agents
```

## Tasks

1. **Crash it.** `CRASH_ON=2026-12-04 python solution/backfill_job.py --job week1` (Windows PowerShell: `$env:CRASH_ON="2026-12-04"; python ...`, then `Remove-Item Env:CRASH_ON`).
2. **Where is it?** `python solution/backfill_job.py --job week1 --status`.
3. **Resume.** Run it again without `CRASH_ON`. Which day was redone, and why didn't that double the totals?
4. **Break idempotency.** Do steps 1–3 with `starter/backfill_job.py --job s1`, then count rows per day in `.state/starter/results.sqlite`. Fix it (TODO).
5. **Verify.** Add the check in the starter (TODO), then corrupt one CSV row and watch the job stop instead of publishing bad numbers.
6. **Safer saves.** Pass `durability="sync"` to `app.invoke(...)` and repeat step 1. Is the redone step gone? What does it cost?
7. **Security checklist:** what needs approval? What happens if nobody answers?

## Done when

You can crash the job anywhere, resume it, and get exactly one row per day.
