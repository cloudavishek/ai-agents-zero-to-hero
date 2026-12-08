# Lab Ticket CH06: Yantra gets a toolbelt

**Time:** about 60 minutes · **Needs:** Parts 1–5 of the laptop setup; nothing new to install

Yantra stops pretending and gets real tools over a small pretend platform: logs, incoming files, a mappings config and a run status file. The model chooses tools with native **tool calling**; your code checks every call before it runs.

```bash
cd labs/ch06-giving-yantra-hands
```

## Tasks

1. **Look at what the model sees.** `python try_tools.py`. Read the JSON schema for one tool, then the results of good and bad calls (unknown tool, too many rows, a path trick).
2. **Read the toolbelt.** Open `platform_tools.py`. Find the allowlist in `read_log`, the limits in `PreviewArgs`, and the `risk="write"` tools.
3. **Handle tool calls.** In `starter/yantra_hands.py`, finish the TODO so tool results go back to the model. Run it and approve the two write tools when asked.
4. **Say no.** Run `python solution/yantra_hands.py --approve none`. Does Yantra stop and explain?
5. **Add a tool.** Add `count_rows(file)` (read risk, allowlisted file names). Ask Yantra to check the row count before rerunning.
6. **Security checklist:** what can each tool touch? Which need approval? Where are secrets? What gets printed (your trace)?

## Done when

Yantra fixes the night with approval, stops cleanly when refused, and every bad call in `try_tools.py` comes back as text instead of a crash.

## Files

| File | Purpose |
| --- | --- |
| `platform_tools.py` | The toolbelt: argument models, functions, risk levels, schemas, safe `dispatch()` |
| `platform_seed/` | The broken night (copied to `.state/` on every run, so you can repeat it) |
| `try_tools.py` | Calls the tools directly, no LLM |
| `starter/`, `solution/yantra_hands.py` | The tool-calling loop in plain Python |

Chapters 8 and 10 reuse `platform_tools.py`.
