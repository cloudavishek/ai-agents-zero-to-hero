# Lab Ticket CH27: See inside Yantra

**Time:** about 60 minutes · **Needs:** lab 20 working, your LLM `.env`. Optional: Docker (Laptop Setup Part 27) for Prometheus, Grafana and Phoenix

`solution/observed_agent.py` instruments the Chapter 20 agent *without changing its code*: an OpenTelemetry trace per question with a span per graph step and per LLM call (GenAI semantic conventions: `gen_ai.request.model`, `gen_ai.usage.input_tokens`...), Prometheus metrics (questions, latency, tokens, estimated cost), and a lakehouse freshness SLA.

```bash
cd labs/ch27-observability/solution
python observed_agent.py                          # spans in the console + metrics
python observed_agent.py --now=2026-12-10T06:30   # pretend two days passed: SLA breached
```

## With dashboards (Docker)

```bash
# from the repo root
docker compose --profile observability up -d prometheus grafana phoenix
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:6006 python labs/ch27-observability/solution/observed_agent.py --serve
```

- Traces: Phoenix at http://localhost:6006
- Metrics: Prometheus at http://localhost:9090 (try `yantra_questions_total`)
- Dashboard: Grafana at http://localhost:3000 (user `admin`, password `GRAFANA_PASSWORD` from `.env`) → Yantra → *Yantra: agent and data health*

## Tasks

1. Run it. In the first question's trace, find the failed `run` span and the retry. How many LLM calls did one question cost?
2. Set `PRICE_IN_PER_M` and `PRICE_OUT_PER_M` in `.env` to a paid model's prices. What would 1,000 questions a day cost?
3. Run with `--now=2026-12-10T06:30`. Write the alert rule you'd want (in words or PromQL), and who it should page.
4. With Docker: open the Grafana dashboard and ask 10 questions. Which panel would you look at first during an incident?
5. **Security checklist:** the span stores the question's *length*, not its text. Why? What else must never go into traces or logs?

## Done when

You can answer "how many questions, how fast, how many tokens, and is the data fresh?" from metrics, not guesses.

**Tested:** console traces and metrics on Linux with Python 3.13. The Docker services are untested here (no Docker Hub access in the build environment).
