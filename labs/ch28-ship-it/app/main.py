"""Yantra as a web service: the Chapter 20 agent behind an API, with Chapter 26's guards
and Chapter 27's metrics.

    uvicorn app.main:app --port 8080        # from labs/ch28-ship-it
    curl -H "X-API-Key: $YANTRA_API_KEY" -H "Content-Type: application/json" \\
         -d '{"question": "Which store has the most refunds?"}' localhost:8080/ask
"""
import os
import secrets
import sys
import time
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from prometheus_client import Counter, Histogram, make_asgi_app
from pydantic import BaseModel, Field

LABS = Path(os.getenv("LABS_DIR", Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(LABS / "ch20-text-to-sql"))
sys.path.insert(0, str(LABS / "ch20-text-to-sql" / "solution"))
sys.path.insert(0, str(LABS / "ch26-security" / "solution"))
import sql_agent                                                     # noqa: E402
from guard import Blocked, input_guard, output_guard                 # noqa: E402

app = FastAPI(title="Yantra API", version=os.getenv("APP_VERSION", "dev"))
app.mount("/metrics", make_asgi_app())                               # for Prometheus
ASKED = Counter("yantra_api_requests_total", "API questions", ["outcome"])
TOOK = Histogram("yantra_api_seconds", "API answer time", buckets=(0.5, 1, 2, 5, 10, 30, 60))


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Answer(BaseModel):
    answer: str
    sql: str | None = None
    refused: bool = False


def require_key(x_api_key: str = Header(default="")) -> None:
    expected = os.getenv("YANTRA_API_KEY", "")
    if not expected or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="missing or wrong API key")


@app.get("/health")
def health() -> dict:
    """Liveness/readiness: is the process up and can it see the lakehouse?"""
    return {"status": "ok", "lakehouse": Path(sql_agent.LAKEHOUSE).exists(), "version": app.version}


@app.post("/ask", response_model=Answer, dependencies=[Depends(require_key)])
def ask(q: Question) -> Answer:
    start = time.perf_counter()
    try:
        out = sql_agent.ask(input_guard(q.question))
        text = output_guard(out["answer"])
        result = Answer(answer=text, sql=out.get("sql"), refused=bool(out.get("error")))
    except Blocked as b:
        result = Answer(answer=f"Sorry, I can't help with that ({b.layer}).", refused=True)
    ASKED.labels("refused" if result.refused else "answered").inc()
    TOOK.observe(time.perf_counter() - start)
    return result
