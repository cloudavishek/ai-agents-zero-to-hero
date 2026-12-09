# Lab Ticket CH05: Fail politely

**Time:** about 60 minutes · **Needs:** Laptop Setup Parts 1–5: `pip install -c constraints.txt tenacity` in your main `.venv`, a separate gateway venv (below), and `LITELLM_MASTER_KEY` in `.env`

Put every model call behind one gateway with retries, a backup model and one key to guard. Then switch Ollama off and watch Yantra carry on.

You'll use **two terminals**: one runs the gateway, the other runs everything else.

**The gateway gets its own virtual environment.** It's a separate service, and its libraries clash with Chapter 12's MCP labs:

```bash
python -m venv .venv-gateway
source .venv-gateway/bin/activate          # Windows: .venv-gateway\Scripts\activate
pip install -r labs/ch05-ai-gateway/requirements-gateway.txt
python labs/ch05-ai-gateway/start_gateway.py    # in this terminal, from the repo root
```

## Tasks

1. **Client-side.** With `LLM_BASE_URL=http://localhost:9999/v1` in `.env`, run `python labs/ch05-ai-gateway/resilient_call.py` and watch the backoff. Put your real setting back.
2. **Gateway up.** In terminal 2: `python labs/ch05-ai-gateway/start_gateway.py`. In `.env`: `LLM_BASE_URL=http://localhost:4000`, `LLM_API_KEY=<your master key>`, `LLM_MODEL=yantra-brain`. In terminal 1: `python labs/ch05-ai-gateway/chaos_test.py`.
3. **No code changes.** Run `labs/ch03-your-free-llm-stack/solution/yantra_llm.py --scenario timeout` and `labs/ch04-prompts-that-return-json/solution/extract_invoices.py` through the gateway.
4. **Pull the plug.** Quit Ollama, run `chaos_test.py` again. With `GROQ_API_KEY` set, see the fallback; without it, check the error names both failures. Restart Ollama.
5. **A second backup.** Add a Gemini or OpenRouter model as `yantra-brain-backup-2` and add it to `fallbacks`. Restart the gateway (Ctrl+C, then start it again).
6. **Cache it.** Add `cache: true` under `litellm_settings`. Run the chaos test twice and compare times.
7. **Stay under the limit.** Add `rpm: 25` to the Groq entry. Compare your file with `solution/config.yaml`.

## Done when

Yantra keeps working with Ollama switched off, and you can explain every line of your `config.yaml`.

## Files

| File | Purpose |
| --- | --- |
| `gateway/config.yaml` | The gateway's config: aliases, backup, retries, cooldown, master key |
| `start_gateway.py` | Loads `.env`, then starts the gateway on `127.0.0.1:4000` (this laptop only) |
| `resilient_call.py` | Timeouts and retries with backoff + jitter in your own code (tenacity) |
| `chaos_test.py` | Sends requests and shows which real model answered each |
| `solution/config.yaml` | Second backup, cache and rate limit added |
| `llm.py` | Same as Chapter 3 |

**Data note:** falling back from Ollama to a free online API means data leaves your laptop. Fine for this book's fake data; for real data, every model in the chain must be approved.
