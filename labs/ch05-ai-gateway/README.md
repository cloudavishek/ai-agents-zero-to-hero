# Lab CH05: Fail politely

**Time:** 60 min · **Setup:** [Chapter 5](../../setup/README.md#chapter-5-the-ai-gateway) · **Model:** `qwen3:4b-instruct`, plus a free API key for the backup (optional)

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (you start it in this lab)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

You need **two terminals**, both with `(.venv)`, both at the repo root.

## 1. Retries in your own code

Point the lab at a port where nothing is listening, just for this command:

```bash
# macOS/Linux
LLM_BASE_URL=http://localhost:9999/v1 python labs/ch05-ai-gateway/resilient_call.py
```

```powershell
# Windows
$env:LLM_BASE_URL="http://localhost:9999/v1"; python labs/ch05-ai-gateway/resilient_call.py; Remove-Item Env:LLM_BASE_URL
```

Expect the waits to grow, then a clean stop:

```text
  attempt 1 failed (APIConnectionError); waiting...
  attempt 2 failed (APIConnectionError); waiting...
  attempt 3 failed (APIConnectionError); waiting...
Gave up after 10s: APIConnectionError. Time to page a human.
```

Open `resilient_call.py`. Find the timeout, the number of tries and the jitter.

## 2. Start the gateway

`.env` needs `LITELLM_MASTER_KEY` (setup Chapter 5). Terminal 2:

```bash
python labs/ch05-ai-gateway/start_gateway.py
```

Leave it running. Read `gateway/config.yaml` while it starts: the alias `yantra-brain`, the backup, retries, cooldown, master key.

## 3. Send requests through it

In `.env`, change three lines (keep the old values in a comment):

```text
LLM_BASE_URL=http://localhost:4000
LLM_API_KEY=<your LITELLM_MASTER_KEY>
LLM_MODEL=yantra-brain
```

Terminal 1:

```bash
python labs/ch05-ai-gateway/chaos_test.py
```

Expect five lines like `#1: answered by yantra-brain via http://localhost:11434 ...`.

## 4. No code changes

Earlier labs now go through the gateway too:

```bash
python labs/ch03-your-free-llm-stack/solution/yantra_llm.py --scenario timeout
python labs/ch04-prompts-that-return-json/solution/extract_invoices.py
```

## 5. Pull the plug

Quit Ollama (setup Chapter 2), then run `chaos_test.py` again.

- With `GROQ_API_KEY` in `.env`: answers come from the backup.
- Without it: the error names both failures.

Start Ollama again.

## 6. A second backup

Get a free Gemini key (aistudio.google.com) and add `GEMINI_API_KEY` to `.env`. In `gateway/config.yaml`, add a model named `yantra-brain-backup-2` and add it to `fallbacks`. Restart the gateway: Ctrl+C in terminal 2, then start it again.

<details><summary>Answer</summary>

```yaml
  - model_name: yantra-brain-backup-2
    litellm_params:
      model: gemini/gemini-flash-latest      # check AI Studio for current names
      api_key: os.environ/GEMINI_API_KEY
      timeout: 30
```

and in `router_settings`:

```yaml
  fallbacks:
    - yantra-brain: ["yantra-brain-backup", "yantra-brain-backup-2"]
```

Full file: `solution/config.yaml`.
</details>

## 7. Cache and rate limit

1. Under `litellm_settings`, add `cache: true` (see `cache_params` in the solution). Restart. Run `chaos_test.py` twice and compare times.
2. On the Groq entry, add `rpm: 25` (stay under the free limit).

Compare your file with `solution/config.yaml`.

## Done when

- [ ] `chaos_test.py` works with Ollama switched off (backup) or fails with a clear message
- [ ] You can explain every line of `config.yaml`
- [ ] `.env` points back at the gateway or Ollama, whichever you'll use next

## Troubleshooting

| Error | Fix |
| --- | --- |
| `LITELLM_MASTER_KEY is missing` | Add it to `.env` (setup Chapter 5) |
| `No module named ...` when starting the gateway | `pip install -c constraints.txt "litellm[proxy]"` |
| `401` from the gateway | `LLM_API_KEY` in `.env` must equal `LITELLM_MASTER_KEY` |
| `Connection refused` on port 4000 | The gateway isn't running: step 2 |
| Port 4000 busy | Another gateway is still running: close that terminal |
