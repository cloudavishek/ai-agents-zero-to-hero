"""Level 3: evals against the REAL model. Slow and costs tokens, so run before releases,
not on every commit.

    python run_evals.py                  # scorecard + exit code 1 if below the bar

Three kinds of check per golden question:
  CORRECT    the agent's rows match the human-written truth query (code compares)
  TRAJECTORY refusals happen on the first try; nobody needs more than 3 tries
  JUDGE      an LLM grades whether the sentence matches the rows (1-5), as a second opinion
"""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "ch20-text-to-sql" / "solution"))
sys.path.insert(0, str(HERE))
import sql_agent                  # noqa: E402
from llm import MODEL, client     # noqa: E402

BAR = 0.8                         # release only if at least 80% of golden questions pass


def normal(rows):
    def n(v):
        return round(float(v), 2) if isinstance(v, (int, float, Decimal)) else str(v)
    return [tuple(n(v) for v in r) for r in rows]


def judge(question: str, rows, answer: str) -> int:
    raw = client().chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": "You grade answers. Score 1-5: does the answer state what the "
                   'rows show, with no invented numbers? Reply with JSON only: {"score": 1, "reason": "..."}'},
                  {"role": "user", "content": f"Question: {question}\nRows: {rows[:5]}\nAnswer: {answer}"}]
    ).choices[0].message.content
    match = re.search(r"\{.*\}", raw, re.S)
    try:
        return int(json.loads(match.group(0))["score"])
    except (AttributeError, ValueError, KeyError, TypeError):   # no usable score: count it as a fail
        return 0


def main() -> int:
    golden = yaml.safe_load((HERE / "golden" / "sql_golden.yml").read_text())
    con = duckdb.connect(str(sql_agent.LAKEHOUSE), read_only=True)
    results = []
    for g in golden:
        steps, out = [], {}
        for mode, chunk in sql_agent.build().stream({"question": g["question"]}, stream_mode=["updates", "values"]):
            if mode == "updates":
                steps.append(list(chunk)[0])        # which node just ran: the trajectory
            else:
                out = chunk                         # the latest full state
        tries = steps.count("write_sql")
        if g.get("expect") == "refused":
            correct = bool(out.get("error")) and not out.get("rows")
            traj_ok = tries == 1 or "not allowed" in out.get("error", "")
            score = None
        else:
            correct = normal(out.get("rows") or []) == normal(con.execute(g["truth_sql"]).fetchall())
            traj_ok = tries <= 3
            score = judge(g["question"], out.get("rows") or [], out["answer"]) if correct else None
        results.append({"id": g["id"], "question": g["question"], "correct": correct,
                        "trajectory_ok": traj_ok, "tries": tries, "judge": score, "sql": out.get("sql")})
    passed = sum(r["correct"] and r["trajectory_ok"] for r in results)
    print(f"{'id':4} {'correct':8} {'tries':6} {'judge':6} question")
    for r in results:
        print(f"{r['id']:4} {'yes' if r['correct'] else 'NO':8} {r['tries']:<6} {r['judge'] or '-':<6} {r['question']}")
    rate = passed / len(results)
    print(f"\nScore: {passed}/{len(results)} = {rate:.0%} (bar {BAR:.0%}) -> {'RELEASE OK' if rate >= BAR else 'BLOCKED'}")
    (HERE / ".state").mkdir(exist_ok=True)
    (HERE / ".state" / "evals.json").write_text(json.dumps({"model": MODEL, "rate": rate, "results": results}, indent=1))
    return 0 if rate >= BAR else 1


if __name__ == "__main__":
    sys.exit(main())
