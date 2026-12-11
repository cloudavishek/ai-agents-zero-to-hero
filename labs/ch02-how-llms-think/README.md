# Lab CH02: Look inside the brain

**Time:** 45 min · **Setup:** [Chapter 2](../../setup/README.md#chapter-2-ollama-and-your-first-local-model) · **Model:** `qwen3:4b-instruct`

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

```bash
cd labs/ch02-how-llms-think
python check_ollama.py
```

Expect `All set for Chapter 2.` The first reply can take a minute while the model loads.

## 1. A tiny language model

```bash
python tiny_autocomplete.py --temperature 0
python tiny_autocomplete.py --temperature 1
python tiny_autocomplete.py --temperature 1.5
```

At 0 it loops (`the pipeline failed because the pipeline failed...`). At 1.5 it rambles.
Add three sentences to `incidents.txt` and run `--temperature 1` again.

## 2. Tokens

```bash
python count_tokens.py "SELECT * FROM sales WHERE day = '2026-12-01'"
python count_tokens.py --file ../ch01-agents-in-one-chapter/starter/yantra_loop.py
```

Compare the estimate with the real count. Which is further off?

## 3. Temperature

```bash
python temperature_test.py
```

The three answers at 0.0 should match. The ones at 1.2 shouldn't.

## 4. Goldfish memory

```bash
python goldfish_test.py
```

Call 2 doesn't know your name; call 3 does. Look at `messages` in the script: why?

## 5. The made-up number

```bash
ollama run qwen3:4b-instruct
```

Ask: `What was Chai & Chips' revenue last Tuesday?` Then paste this and ask again:

```text
day        | store       | revenue_inr
2026-12-01 | MG Road     | 12,400
2026-12-01 | Indiranagar |  9,850
Last Tuesday was 2026-12-01.
```

Expect 22,250. Type `/bye` to exit.

## 6. Optional: a thinking model

```bash
ollama pull qwen3:4b-thinking
python thinking_test.py
```

## Done when

- [ ] You can explain, in two sentences, why the chatbot invented a number and what stops it

## Troubleshooting

| Error | Fix |
| --- | --- |
| Connection refused | Start Ollama |
| `model not found` | `ollama pull qwen3:4b-instruct` |
| Very slow | Close apps, or set `CH02_MODEL=llama3.2:3b` |
