# Lab Ticket CH02: Look inside the brain

**Time:** about 45 minutes · **Needs:** Laptop Setup Parts 1–2 (Ollama with `qwen3:4b-instruct`) · **Packages:** none beyond Python

David's chatbot invented a revenue number. In this lab you see why: a model predicts likely text, one token at a time, and remembers nothing between calls. Run everything from this folder:

```bash
cd labs/ch02-how-llms-think
```

## Tasks

1. **Tiny model.** Run `python tiny_autocomplete.py --temperature 0`, then `1`, then `1.5`. Find the loop at 0 and the nonsense at 1.5. Add three lines to `incidents.txt` and watch the odds change.
2. **Tokens.** Run `python count_tokens.py "SELECT * FROM sales WHERE day = '2026-12-01'"` and `python count_tokens.py --file ../ch01-agents-in-one-chapter/starter/yantra_loop.py`. Which is furthest from the four-characters rule?
3. **Temperature.** Run `python temperature_test.py`. Are the three answers at 0 identical? How different are the ones at 1.2?
4. **Goldfish memory.** Run `python goldfish_test.py`. Explain in one sentence why call 2 fails and call 3 works.
5. **The made-up number.** In `ollama run qwen3:4b-instruct`, ask: *What was Chai & Chips' revenue last Tuesday?* Then paste in a tiny made-up sales table and ask again.
6. **Optional, thinking.** `ollama pull qwen3:4b-thinking`, then `python thinking_test.py`.

## Done when

You can explain to David, in two sentences, why the chatbot invented ₹4.2 lakh and what would stop it.

## Files

| File | Purpose |
| --- | --- |
| `check_ollama.py` | Laptop Setup Part 2 check: Ollama running, model downloaded, model replies |
| `ollama_api.py` | A 40-line helper that talks to Ollama using only the standard library |
| `tiny_autocomplete.py` + `incidents.txt` | A word-pair language model you can read in one sitting |
| `count_tokens.py` | Four-characters estimate versus the model's real token count |
| `temperature_test.py` | Same question, low and high temperature |
| `goldfish_test.py` | Shows that models are stateless |
| `thinking_test.py` | Optional: instruct versus thinking model |

Ollama somewhere other than `localhost:11434`? Set `OLLAMA_HOST`. Using a different model? Set `CH02_MODEL`.
