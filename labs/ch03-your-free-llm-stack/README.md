# Lab Ticket CH03: Give Yantra a brain

**Time:** about 60 minutes · **Needs:** Laptop Setup Parts 1–3 (`pip install -c constraints.txt openai litellm python-dotenv`, and a `.env` copied from `.env.example`)

Yantra's loop from Chapter 1 stays exactly the same. Only the brain changes: from `if` statements to a real model, chosen by three lines in `.env`.

```bash
cd labs/ch03-your-free-llm-stack
```

## Tasks

1. **First call.** `python hello_llm.py`, then `python hello_llm.py "your own question"`. If you have a free API key, switch `.env` to it (see `.env.example`) and run again.
2. **Compare.** `python compare_models.py ollama_chat/qwen3:4b-instruct ollama_chat/llama3.2:3b` (add `groq/openai/gpt-oss-20b` if `GROQ_API_KEY` is in `.env`). Note speed, tokens, and which answer you'd trust.
3. **The brain swap.** Write `llm_brain()` in `starter/yantra_llm.py` (follow the TODO). Run `--scenario column`, `timeout` and `permission`. Compare with `solution/yantra_llm.py`.
4. **Break it on purpose.** Delete "OR when no tool can fix the problem and a human must step in" from `SYSTEM` and rerun `permission`. How many steps are wasted?
5. **Count the cost.** Print `response.usage.prompt_tokens` inside `llm_brain`. Why does it grow each lap?

## Done when

Yantra handles all three scenarios with a real model, and you can say why the prompt tokens grow each lap.

## Files

| File | Purpose |
| --- | --- |
| `llm.py` | Makes an LLM client from `.env`; every lab from here on uses a copy |
| `hello_llm.py` | Your first real call with the `openai` library |
| `compare_models.py` | Same question to several models through LiteLLM, timed |
| `starter/yantra_llm.py` | Chapter 1's agent with an empty `llm_brain()` for you to write |
| `solution/yantra_llm.py` | One possible answer |

Your output won't match the book word for word. Small models vary; if a run goes oddly, run it again or try `qwen3:8b`.
