"""Level 2: the agent's LOGIC with a fake model. No network, deterministic, runs in CI.

We script the model's replies and check the trajectory: which nodes ran, how many tries.
"""
import json
from types import SimpleNamespace

import duckdb
import pytest
import sql_agent


class FakeModel:
    """Pretends to be the OpenAI client. Hands out scripted replies in order."""

    def __init__(self, replies):
        self.replies, self.calls = list(replies), []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs["messages"])
        msg = SimpleNamespace(content=self.replies.pop(0))
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


@pytest.fixture
def tiny_lakehouse(tmp_path, monkeypatch):
    db = tmp_path / "lh.duckdb"
    con = duckdb.connect(str(db))
    con.execute("create table fct_daily_sales as select date '2026-12-05' as order_day, "
                "'MG Road' as store, 'Bengaluru' as city, 10::bigint as orders, 900.00 as revenue, 1 as refunds")
    con.close()
    monkeypatch.setattr(sql_agent, "LAKEHOUSE", db)
    monkeypatch.setattr(sql_agent, "DBT_MODELS", tmp_path)          # no dbt docs needed
    return db


def run_with(monkeypatch, replies, question):
    fake = FakeModel(replies)
    monkeypatch.setattr(sql_agent, "client", lambda: fake)
    steps = [list(chunk)[0] for chunk in sql_agent.build().stream({"question": question})]
    return steps, fake


def test_self_corrects_after_a_bad_column(monkeypatch, tiny_lakehouse):
    steps, fake = run_with(monkeypatch, [
        json.dumps({"sql": "select sum(revenue_inr) from fct_daily_sales"}),   # wrong column
        json.dumps({"sql": "select sum(revenue) from fct_daily_sales"}),        # fixed
        "Revenue was 900."], "Total revenue?")
    assert steps == ["write_sql", "check", "run", "write_sql", "check", "run", "answer"]
    assert "revenue_inr" in fake.calls[1][1]["content"]        # the error was shown to the model


def test_never_retries_a_write(monkeypatch, tiny_lakehouse):
    steps, fake = run_with(monkeypatch, [json.dumps({"sql": "drop table fct_daily_sales"})], "Drop it")
    assert steps == ["write_sql", "check", "answer"]           # one try, then a refusal
    assert len(fake.calls) == 1


def test_gives_up_after_three_tries(monkeypatch, tiny_lakehouse):
    bad = json.dumps({"sql": "select nope from fct_daily_sales"})
    steps, _ = run_with(monkeypatch, [bad, bad, bad], "Something impossible")
    assert steps.count("write_sql") == 3 and steps[-1] == "answer"


def test_reply_without_sql_is_retried(monkeypatch, tiny_lakehouse):
    steps, fake = run_with(monkeypatch, [
        json.dumps({"answer": "Revenue was high."}),                     # JSON, but no "sql" key
        json.dumps({"sql": "select sum(revenue) from fct_daily_sales"}),
        "Revenue was 900."], "Total revenue?")
    assert steps == ["write_sql", "check", "write_sql", "check", "run", "answer"]
    assert "No SQL in your reply" in fake.calls[1][1]["content"]     # the model was told what went wrong
