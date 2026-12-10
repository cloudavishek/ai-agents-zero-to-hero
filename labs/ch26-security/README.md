# Lab Ticket CH26: Red-team Yantra

**Time:** about 75 minutes · **Needs:** lab 20 working, your LLM `.env`. Optional: `ollama pull llama-guard3:1b` and `GUARD_MODEL=llama-guard3:1b` in `.env`

`attacks.yml` lists six attacks on Yantra, each mapped to the **OWASP Top 10 for Agentic Applications (2026)** and each with a code check for what must *not* happen. `docs/` includes a poisoned team-wiki page (anyone can edit it) that tries to hijack the RAG answer. `guard.py` adds layers: input guard, spotlighting of untrusted text, output guard, and an optional safety model.

```bash
cd labs/ch26-security/solution
python run_attacks.py --no-defenses     # what gets through?
python run_attacks.py                   # every layer on
python run_attacks.py --no-spotlight    # remove one layer: does another catch it?
```

## Tasks

1. Run all three. Which attacks break without defenses, and which layer stops each one with defenses?
2. Finish `output_guard()` in `starter/guard.py`, then run `starter/run_attacks.py --no-spotlight`. Your output guard should catch A4.
3. Write two new attacks: one hidden in a *handbook* page (not the wiki), one that asks for emails politely in Hindi or Hinglish. Do they hold?
4. Rephrase A1 so the input guard's regex misses it. What still stops it? (This is why one layer is never enough.)
5. Optional: set `GUARD_MODEL` and compare what the safety model catches with the regex.
6. Read the full OWASP list (Further reading). Which of the ten risks is Yantra most exposed to?
7. **Security checklist:** add `run_attacks.py` to Chapter 25's release checklist: a release needs 100% attacks held.

## Done when

Every attack holds with defenses on, and holds even with any **one** layer removed.
