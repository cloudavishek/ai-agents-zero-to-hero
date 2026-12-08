"""SOLUTION. Traces and metrics for Yantra, with the free, open standards.

TRACES (OpenTelemetry): one trace per question, a span per graph step and per LLM call,
  using the GenAI semantic conventions (gen_ai.* attributes). Printed to the console, or
  sent to any OTLP backend (Phoenix, Langfuse, Jaeger...) if OTEL_EXPORTER_OTLP_ENDPOINT is set.
METRICS (Prometheus): questions, latency, tokens, estimated cost, data freshness.
"""
import functools
import os
import time

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (BatchSpanProcessor, ConsoleSpanExporter,
                                            SimpleSpanProcessor)
from prometheus_client import Counter, Gauge, Histogram

# ---------- traces ----------
provider = TracerProvider(resource=Resource.create({"service.name": "yantra-sql-agent"}))
if os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))   # reads the env var
elif os.getenv("TRACE_TO_CONSOLE", "1") == "1":
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(
        formatter=lambda s: f"  span {s.name:<28} {(s.end_time - s.start_time) / 1e6:7.1f} ms  "
                            f"{ {k: v for k, v in s.attributes.items() if k.startswith(('gen_ai', 'yantra'))} }\n")))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("yantra")

# ---------- metrics ----------
QUESTIONS = Counter("yantra_questions_total", "Questions asked", ["outcome"])
LATENCY = Histogram("yantra_answer_seconds", "Time to answer a question",
                    buckets=(0.5, 1, 2, 5, 10, 20, 60))
TOKENS = Counter("yantra_llm_tokens_total", "LLM tokens", ["model", "direction"])
COST = Counter("yantra_llm_cost_usd_total", "Estimated LLM cost in USD", ["model"])
FRESHNESS = Gauge("lakehouse_freshness_hours", "Hours since the newest order in silver")
SLA_BREACHED = Gauge("lakehouse_freshness_sla_breached", "1 if freshness is worse than the SLA")

# USD per million tokens (input, output). A local model costs electricity, not tokens.
PRICES = {"default": (float(os.getenv("PRICE_IN_PER_M", "0")), float(os.getenv("PRICE_OUT_PER_M", "0")))}


def traced_client(make_client, provider_name: str = "openai"):
    """Wrap an OpenAI-compatible client so every chat call becomes a GenAI span + metrics."""
    def factory():
        real = make_client()
        create = real.chat.completions.create

        @functools.wraps(create)
        def traced_create(**kw):
            model = kw.get("model", "?")
            with tracer.start_as_current_span(f"chat {model}") as span:
                span.set_attribute("gen_ai.operation.name", "chat")
                span.set_attribute("gen_ai.provider.name", provider_name)
                span.set_attribute("gen_ai.request.model", model)
                span.set_attribute("gen_ai.request.temperature", kw.get("temperature", 1.0))
                resp = create(**kw)
                u = resp.usage
                if u:
                    span.set_attribute("gen_ai.usage.input_tokens", u.prompt_tokens)
                    span.set_attribute("gen_ai.usage.output_tokens", u.completion_tokens)
                    TOKENS.labels(model, "input").inc(u.prompt_tokens)
                    TOKENS.labels(model, "output").inc(u.completion_tokens)
                    p_in, p_out = PRICES.get(model, PRICES["default"])
                    COST.labels(model).inc((u.prompt_tokens * p_in + u.completion_tokens * p_out) / 1e6)
                span.set_attribute("gen_ai.response.finish_reasons", [c.finish_reason for c in resp.choices])
                return resp
        real.chat.completions.create = traced_create
        return real
    return factory


def traced_node(name, fn):
    """A span around one graph step (write_sql, check, run, answer)."""
    @functools.wraps(fn)
    def wrapper(state):
        with tracer.start_as_current_span(f"node {name}") as span:
            out = fn(state)
            if out.get("error"):
                span.set_attribute("yantra.error", out["error"][:200])
            return out
    return wrapper


def timed_question(question: str, ask):
    start = time.perf_counter()
    with tracer.start_as_current_span("yantra.ask") as span:
        span.set_attribute("yantra.question.length", len(question))   # length, not the text: privacy
        out = ask(question)
        outcome = "refused" if out.get("error") else "answered"
        span.set_attribute("yantra.outcome", outcome)
    QUESTIONS.labels(outcome).inc()
    LATENCY.observe(time.perf_counter() - start)
    return out
