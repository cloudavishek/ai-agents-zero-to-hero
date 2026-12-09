# Lab Ticket CH02: Look inside the brain

**Time:** about 45 minutes · **Needs:** [Laptop Setup Part 2](../../setup/README.md#part-2-ollama-and-your-first-local-model) (Ollama running, `qwen3:4b-instruct` downloaded) · **Packages:** none beyond Python

David's chatbot invented a revenue number. In this lab you see why: a model predicts likely text, one token at a time, and remembers nothing between calls.

## Before you start

1. Check that Ollama is running: open http://localhost:11434 in your browser. It should say **Ollama is running**. If not, open the Ollama app (Windows/macOS) or run `ollama serve` (Linux).
2. In VS Code's terminal (prompt starts with `(.venv)`), go to this lab's folder. **Every command below runs from here.**
   ```bash
   cd labs/ch02-how-llms-think
   python check_ollama.py
   ```
3. **You should see** three `[ OK ]` lines and `All set for Chapter 2.` The first reply can take 10–60 seconds while the model loads into memory; later ones are faster.

---

## Step 1: A tiny language model you can read (10 min)

`tiny_autocomplete.py` learns which word follows which from the 20 sentences in `incidents.txt`, then writes new sentences. It's the same idea as an LLM, a billion times smaller.

1. Run it three times, changing only the temperature:
   ```bash
   python tiny_autocomplete.py --temperature 0
   python tiny_autocomplete.py --temperature 1
   python tiny_autocomplete.py --temperature 1.5
   ```
2. **You should see:**
   - At **0**, the same loop five times: `the pipeline failed because the pipeline failed because ...`. It always picks the single most likely next word.
   - At **1**, varied sentences that mostly make sense.
   - At **1.5**, odd mixes like `the pipeline failed because the column was empty because the file was green`.
3. Open `incidents.txt`, add three sentences of your own (same style, one per line, ending with ` .`), save, and run `--temperature 1` again. Your words now appear in the output: the "model" only knows what it was trained on.

## Step 2: Tokens (5 min)

1. Count a short SQL query:
   ```bash
   python count_tokens.py "SELECT * FROM sales WHERE day = '2026-12-01'"
   ```
   **You should see** something like:
   ```text
   Characters: 44   Words: 8
   Estimate (chars / 4): 11 tokens
   qwen3:4b-instruct actually counted: 15 tokens  (about 1.9 tokens per word)
   ```
2. Count a whole Python file:
   ```bash
   python count_tokens.py --file ../ch01-agents-in-one-chapter/starter/yantra_loop.py
   ```
3. Which one is furthest from the "four characters per token" rule? (Hint: code and symbols cost more tokens than plain English.)

## Step 3: Temperature on a real model (5 min)

1. Run:
   ```bash
   python temperature_test.py
   ```
2. **You should see** three answers at temperature 0.0 that are identical (or nearly), and three at 1.2 that differ, something like:
   ```text
   Temperature 0.0:
     run 1: sales_loader
     run 2: sales_loader
     run 3: sales_loader
   Temperature 1.2:
     run 1: daily_sales_sync
     run 2: ledger_pump
   ```
   Your names will be different; the pattern is what matters.

## Step 4: Goldfish memory (5 min)

1. Run:
   ```bash
   python goldfish_test.py
   ```
2. **You should see** something like:
   ```text
   Call 1 (introduce): Nice to meet you, Maya! ...
   Call 2 (no history): I don't know your name ...
   Call 3 (with history): Your name is Maya.
   ```
3. Write one sentence: why does call 2 fail and call 3 work? (Look at what `goldfish_test.py` sends in `messages` for each call.)

## Step 5: The made-up number (10 min)

1. Start a chat with the model in the terminal:
   ```bash
   ollama run qwen3:4b-instruct
   ```
2. Ask: `What was Chai & Chips' revenue last Tuesday?` It will either refuse or **invent a number**. Note what it does.
3. Now paste this made-up table, then ask the same question again:
   ```text
   Here is our sales data:
   day        | store       | revenue_inr
   2026-12-01 | MG Road     | 12,400
   2026-12-01 | Indiranagar |  9,850
   2026-12-02 | MG Road     | 13,100
   2026-12-02 | Indiranagar | 10,200
   Last Tuesday was 2026-12-01.
   ```
4. **You should see** it now adds the two 2026-12-01 rows (22,250). Type `/bye` to leave the chat.

## Step 6 (optional): A thinking model (10 min, 2.5 GB download)

```bash
ollama pull qwen3:4b-thinking
python thinking_test.py
```

Compare the answer and the time taken with the instruct model.

---

## Done when

- [ ] `check_ollama.py` prints `All set for Chapter 2.`
- [ ] You've seen the loop at temperature 0 and nonsense at 1.5.
- [ ] You can explain to David, in two sentences, why the chatbot invented ₹4.2 lakh and what would stop it (hint: Step 5).

## If something goes wrong

| You see | Do this |
| --- | --- |
| `Ollama is not running` / connection refused | Open the Ollama app, or run `ollama serve` in another terminal |
| `model not found` | `ollama pull qwen3:4b-instruct` (about 2.5 GB) |
| The first answer takes a minute | Normal: the model is loading into memory. Later calls are faster |
| Everything is very slow | Close other apps; on 8 GB laptops try `ollama pull llama3.2:3b` and set `CH02_MODEL=llama3.2:3b` |
| `can't open file` | You're not in `labs/ch02-how-llms-think`; run the `cd` from "Before you start" |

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
