# Lab CH27: See inside Yantra

**Time:** 60 min · **Setup:** [Chapter 27](../../setup/README.md#chapter-27-observability) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Needs lab 20 working. Docker is optional (step 5).

`solution/observed_agent.py` instruments the Chapter 20 agent **without changing its code**: a trace per question (a span per graph step and per model call, with GenAI attributes like `gen_ai.usage.input_tokens`), Prometheus metrics, and a freshness check on the lakehouse.

```bash
cd labs/ch27-observability/solution
```

## 1. Traces and metrics in the console

```bash
python observed_agent.py
```

It asks three questions. You get JSON spans, the answers, then the metrics:

```text
Freshness: newest order is 9 h old (SLA 30 h) -> OK

yantra_questions_total{outcome="answered"} 2.0
yantra_questions_total{outcome="refused"} 1.0
yantra_llm_tokens_total{direction="input",model="qwen3:4b-instruct"} 932.0
yantra_llm_tokens_total{direction="output",model="qwen3:4b-instruct"} 134.0
lakehouse_freshness_sla_breached 0.0
```

In the first question's spans, find the failed `node run` span and the retry after it. Count the `chat ...` spans: how many model calls did one question cost?

## 2. What would it cost?

Add a paid model's prices (USD per million tokens) to `.env`, e.g.:

```text
PRICE_IN_PER_M=0.15
PRICE_OUT_PER_M=0.60
```

Run step 1 again and read `yantra_llm_cost_usd_total`. What would 1,000 questions a day cost?

## 3. Stale data

```bash
python observed_agent.py --now=2026-12-10T06:30
```

Pretend two days passed:

```text
Freshness: newest order is 57 h old (SLA 30 h) -> BREACHED: page someone, and tell users the data is stale
```

Write the alert you'd want, and who it should page.

<details><summary>Answer</summary>

A Prometheus alert rule:

```yaml
- alert: LakehouseStale
  expr: lakehouse_freshness_sla_breached == 1
  for: 10m
```

Page the data on-call (the pipeline owner, not the AI team). A softer second alert: refusals (`yantra_questions_total{outcome="refused"}`) rising well above normal.
</details>

## 4. Security check

The span stores the question's **length**, not its text. Why? What else must never go into traces or logs?

## 5. Optional: dashboards (Docker)

From the repo root:

```bash
docker compose --profile observability up -d prometheus grafana phoenix
```

Then run the agent with traces sent to Phoenix:

```bash
# macOS/Linux
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:6006 python labs/ch27-observability/solution/observed_agent.py --serve
```

```powershell
# Windows
$env:OTEL_EXPORTER_OTLP_ENDPOINT="http://localhost:6006"; python labs/ch27-observability/solution/observed_agent.py --serve
```

| Tool | Address | Try |
| --- | --- | --- |
| Phoenix (traces) | http://localhost:6006 | Open one question's trace |
| Prometheus (metrics) | http://localhost:9090 | `yantra_questions_total` |
| Grafana (dashboard) | http://localhost:3000 | User `admin`, password `GRAFANA_PASSWORD` from `.env` → Yantra → *Yantra: agent and data health* |

Ask 10 questions. Which panel would you look at first during an incident?

## Done when

- [ ] You can answer "how many questions, how fast, how many tokens, and is the data fresh?" from metrics, not guesses

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No module named 'opentelemetry'` | Redo setup Chapter 27 |
| Cost is always 0.0 | Set `PRICE_IN_PER_M` and `PRICE_OUT_PER_M` (step 2); local models cost nothing |
| Grafana dashboard empty | Ask a few questions with `--serve` running, then wait 30 seconds |
| `port is already allocated` | Something else uses 3000, 6006 or 9090: stop it, or change the port in `docker-compose.yml` |

Tested: steps 1–4 on Linux. The Docker dashboards haven't been run yet; tell us if they misbehave.
