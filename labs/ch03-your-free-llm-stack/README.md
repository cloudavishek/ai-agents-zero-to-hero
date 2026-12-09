# Lab Ticket CH03: Give Yantra a brain

**Time:** about 60 minutes · **Needs:** [Laptop Setup Part 3](../../setup/README.md#part-3-the-openai-library-and-your-env-file) (the `openai`, `litellm` and `python-dotenv` packages, and a `.env` file) · **Model:** `qwen3:4b-instruct` in Ollama, or a free API

Yantra's loop from Chapter 1 stays exactly the same. Only the brain changes: from `if` statements to a real model, chosen by three lines in `.env`.

## Before you start

1. Ollama is running (http://localhost:11434 says **Ollama is running**).
2. From the **repo root**, with `(.venv)` in your prompt:
   ```bash
   pip install -c constraints.txt openai litellm python-dotenv
   cp .env.example .env              # Windows: Copy-Item .env.example .env
   ```
3. Open `.env` in VS Code. For the local model, leave the first three settings as they are:
   ```text
   LLM_BASE_URL=http://localhost:11434/v1
   LLM_API_KEY=ollama
   LLM_MODEL=qwen3:4b-instruct
   ```
4. Go to this lab's folder. **Every command below runs from here.**
   ```bash
   cd labs/ch03-your-free-llm-stack
   ```

---

## Step 1: Your first real call (5 min)

1. Run:
   ```bash
   python hello_llm.py
   ```
2. **You should see** one sentence from the model, then a line like:
   ```text
   [qwen3:4b-instruct via http://localhost:11434/v1]  3.2s  tokens in/out: 30/25
   ```
3. Ask your own question: `python hello_llm.py "Explain a KeyError to a five-year-old in one sentence."`
4. **Optional, free API:** get a key at console.groq.com, then in `.env` comment out the three Ollama lines and uncomment the three Groq lines (they're in `.env.example`). Run step 1 again and compare the speed. Switch back afterwards.

## Step 2: Compare models (10 min)

1. Pull a second small model (about 2 GB), then compare:
   ```bash
   ollama pull llama3.2:3b
   python compare_models.py ollama_chat/qwen3:4b-instruct ollama_chat/llama3.2:3b
   ```
2. **You should see** one block per model: its time, tokens and answer to the same question.
   ```text
   === ollama_chat/qwen3:4b-instruct  (4.1s, 62 tokens out, ~15 tokens/s)
     The warehouse was busy, so ...
   ```
3. Note which was faster and which answer you'd trust. If you set a Groq key, add `groq/openai/gpt-oss-20b` to the command.

## Step 3: The brain swap (20 min)

1. Run the starter first. **You should see** an error, on purpose:
   ```text
   NotImplementedError: Write llm_brain() - see the TODO above, or peek at ../solution/
   ```
2. Open `starter/yantra_llm.py` and find `llm_brain()` (around line 89). Read the TODO's three numbered steps.
3. Replace the `raise NotImplementedError(...)` line with your code:
   - **a.** Turn `notes` into one string: `notes_text = "\n".join(notes) if notes else "(none)"`
   - **b.** Call the model with `client().chat.completions.create(...)`: `model=MODEL`, `temperature=0`, and two messages: `{"role": "system", "content": SYSTEM}` and a user message containing `GOAL: {goal}` and `NOTES:` followed by `notes_text`.
   - **c.** Take the text from `.choices[0].message.content`, and `return read_json(reply)`. Wrap that in `try/except ValueError` and, on error, return `{"thought": "I replied in a way I can't read", "tool": "oops", "args": {}}`.
4. Run all three scenarios:
   ```bash
   python starter/yantra_llm.py --scenario column
   python starter/yantra_llm.py --scenario timeout
   python starter/yantra_llm.py --scenario permission
   ```
5. **You should see** laps like Chapter 1's, but the thoughts are now the model's own words, for example:
   ```text
   [1] Yantra thinks: I should check which task failed.
       Yantra does:   check_pipeline -> Task 'load_sales' FAILED.
   ...
   [4] Yantra thinks: The pipeline is green now.
       Yantra: Stopping. Here are my notes.
   ```
   For `permission`, a good run ends early with Yantra saying a human must step in.

- **Hint:** the user message is just a string: `f"GOAL: {goal}\nNOTES:\n{notes_text}\n\nWhat is the next step?"`
- **Stuck?** Compare with `solution/yantra_llm.py` (right-click → **Select for Compare**, then **Compare with Selected**).
- **Small models vary.** If one run goes oddly, run it again. Your wording won't match the book's.

## Step 4: Break it on purpose (5 min)

1. In `SYSTEM` (around line 65), delete the words `OR when no tool can fix the problem and a human must step in`. Save.
2. Run `python starter/yantra_llm.py --scenario permission` again. How many laps are wasted before `Out of steps`?
3. Put the words back. One sentence in a prompt changed the agent's behaviour: that's why prompts are tested like code (Chapter 25).

## Step 5: Count the cost (5 min)

1. Inside your `llm_brain()`, keep the whole response (not just its text), and add:
   ```python
   print(f"    (prompt tokens: {response.usage.prompt_tokens})")
   ```
2. Run the `column` scenario. **You should see** the number grow each lap.
3. Write one sentence: why does it grow? (Hint: what's inside `notes`, and does it ever get shorter?)

## Step 6: Security checklist (2 min)

Your `.env` holds keys. Check that `git status` does **not** list `.env` (it's in `.gitignore`). What would happen if it did?

---

## Done when

- [ ] `hello_llm.py` answers from your local model.
- [ ] Your `llm_brain()` handles all three scenarios.
- [ ] You can say why the prompt tokens grow each lap.

## If something goes wrong

| You see | Do this |
| --- | --- |
| `Connection refused` | Ollama isn't running: open the app, or `ollama serve` |
| `model 'qwen3:4b-instruct' not found` | `ollama pull qwen3:4b-instruct` |
| `ModuleNotFoundError: No module named 'openai'` | Your `(.venv)` isn't active, or step 2 of "Before you start" was skipped |
| `401` from a free API | Wrong key in `.env`; no quotes or spaces around it |
| Yantra keeps calling `oops` | The model isn't returning clean JSON. Run again, or try `qwen3:8b`; Chapter 4 fixes this properly |

## Files

| File | Purpose |
| --- | --- |
| `llm.py` | Makes an LLM client from `.env`; every lab from here on uses a copy |
| `hello_llm.py` | Your first real call with the `openai` library |
| `compare_models.py` | Same question to several models through LiteLLM, timed |
| `starter/yantra_llm.py` | Chapter 1's agent with an empty `llm_brain()` for you to write |
| `solution/yantra_llm.py` | One possible answer |
