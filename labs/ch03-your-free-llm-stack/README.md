# Lab CH03: Give Yantra a brain

**Time:** 60 min · **Setup:** [Chapter 3](../../setup/README.md#chapter-3-the-openai-library-and-your-env-file) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch03-your-free-llm-stack
```

## 1. First call

```bash
python hello_llm.py
python hello_llm.py "Explain a KeyError in one sentence."
```

Expect an answer, then `[qwen3:4b-instruct via http://localhost:11434/v1]  3.2s  tokens in/out: 30/25`.

## 2. Compare models

```bash
ollama pull llama3.2:3b
python compare_models.py ollama_chat/qwen3:4b-instruct ollama_chat/llama3.2:3b
```

Note speed and which answer you'd trust. With a Groq key, add `groq/openai/gpt-oss-20b`.

## 3. Write the brain

```bash
python starter/yantra_llm.py
```

Expect `NotImplementedError`. In `starter/yantra_llm.py`, replace the `raise` in `llm_brain()`:

1. `notes_text = "\n".join(notes) if notes else "(none)"`
2. Call `client().chat.completions.create(...)` with `model=MODEL`, `temperature=0`, a system message `SYSTEM`, and a user message `f"GOAL: {goal}\nNOTES:\n{notes_text}"`.
3. `return read_json(reply)`. On `ValueError`, return `{"thought": "unreadable", "tool": "oops", "args": {}}`.

```bash
python starter/yantra_llm.py --scenario column
python starter/yantra_llm.py --scenario timeout
python starter/yantra_llm.py --scenario permission
```

`column` and `timeout` should end green; `permission` should stop and ask for a human. Wording varies by run.

Stuck? Compare with `solution/yantra_llm.py`.

## 4. Break it

Delete `OR when no tool can fix the problem and a human must step in` from `SYSTEM`. Run `permission` again. Count the wasted laps. Put it back.

## 5. Count tokens

In `llm_brain()`, print `response.usage.prompt_tokens`. Run `column`. Why does it grow each lap?

## 6. Security check

Run `git status`. `.env` must not be listed.

## Done when

- [ ] All three scenarios run with your `llm_brain()`
- [ ] You can say why prompt tokens grow

## Troubleshooting

| Error | Fix |
| --- | --- |
| Connection refused | Start Ollama |
| `No module named 'openai'` | Activate `.venv`, redo setup Chapter 3 |
| `401` | Check the key in `.env` (no quotes) |
| Lots of `oops` | Rerun, or try `qwen3:8b`. Chapter 4 fixes this |
