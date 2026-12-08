"""SOLUTION. The pipeline doctor: read the evidence, diagnose, write the incident note.

    python doctor.py ../incident

Code gathers the evidence (logs, dbt run_results.json, OpenLineage events) and works
out the blast radius. The model only reads numbered evidence and proposes a diagnosis,
which must cite that evidence. It never touches the pipeline.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, client    # noqa: E402


class Diagnosis(BaseModel):
    failed_step: str
    root_cause: str
    evidence: list[str] = Field(description="Evidence ids like E3 that support the root cause")
    fix: str
    confidence: float = Field(ge=0, le=1)


# ---------- 1. Gather: plain code, no model ----------
def gather(folder: Path) -> list[dict]:
    """Numbered evidence: the interesting lines only, so the model reads 10 lines, not 10,000."""
    items = []
    for log in sorted((folder / "airflow_logs").glob("*.log")):
        for line in log.read_text().splitlines():
            if re.search(r"ERROR|WARNING|Error|failed|SKIP", line):
                items.append({"source": f"airflow:{log.stem}", "text": line.split(" - ", 1)[-1].strip()})
    rr = json.loads((folder / "run_results.json").read_text())
    for r in rr["results"]:
        if r["status"] != "success":
            items.append({"source": f"dbt:{r['unique_id']}", "text": f"{r['status']}: {r['message'] or ''}"})
    for i, item in enumerate(items, 1):
        item["id"] = f"E{i}"
    return items


def blast_radius(folder: Path, failed_dataset: str) -> list[str]:
    """Everything downstream of the failed dataset, from OpenLineage events (who reads what)."""
    readers = defaultdict(set)
    for line in (folder / "lineage_events.jsonl").read_text().splitlines():
        e = json.loads(line)
        for i in e["inputs"]:
            for o in e["outputs"]:
                readers[i["name"]].add(o["name"])
    seen, todo = [], [failed_dataset]
    while todo:
        for nxt in sorted(readers[todo.pop()]):
            if nxt not in seen:
                seen.append(nxt)
                todo.append(nxt)
    return seen


# ---------- 2. Diagnose: the model reads, code checks ----------
SYSTEM = ("You diagnose data pipeline failures. Read the numbered evidence. Find the ROOT cause "
          "(the first thing that went wrong), not the loudest error. Cite evidence ids. Reply with JSON only: "
          '{"failed_step": "...", "root_cause": "...", "evidence": ["E1"], "fix": "...", "confidence": 0.0}')


def diagnose(evidence: list[dict]) -> Diagnosis:
    text = "\n".join(f"{e['id']} [{e['source']}] {e['text']}" for e in evidence)
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]
    for _ in range(2):                                         # one retry if the JSON is bad
        reply = client().chat.completions.create(model=MODEL, temperature=0, messages=messages)
        raw = reply.choices[0].message.content
        try:
            return Diagnosis.model_validate_json(re.search(r"\{.*\}", raw, re.S).group(0))
        except (ValidationError, AttributeError) as err:
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": f"That was not valid: {err}. JSON only."}]
    raise RuntimeError("No valid diagnosis")


def check(d: Diagnosis, evidence: list[dict]) -> list[str]:
    """Trust, but verify: a diagnosis that cites nothing real is a guess."""
    known = {e["id"] for e in evidence}
    problems = [f"cites unknown evidence {x}" for x in d.evidence if x not in known]
    if not set(d.evidence) & known:
        problems.append("cites no real evidence")
    if d.confidence < 0.6:
        problems.append(f"low confidence ({d.confidence:.0%})")
    return problems


# ---------- 3. Report: a note a human can act on ----------
def incident_note(d: Diagnosis, evidence: list[dict], radius: list[str], problems: list[str]) -> str:
    cited = [e for e in evidence if e["id"] in d.evidence]
    status = "NEEDS A HUMAN: " + "; ".join(problems) if problems else "Diagnosis checked against evidence"
    return "\n".join([
        f"# Incident: {d.failed_step} failed", "",
        f"**Status:** {status}", "",
        f"**Root cause:** {d.root_cause}", "",
        f"**Suggested fix (for a human to apply):** {d.fix}", "",
        "**Evidence:**", *[f"- {e['id']} `{e['source']}`: {e['text']}" for e in cited], "",
        "**Blast radius (downstream, from lineage):** " + (", ".join(radius) or "none"), "",
        f"_Drafted by the pipeline doctor ({MODEL}); confidence {d.confidence:.0%}._"])


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent / "incident").resolve()
    evidence = gather(folder)
    print(f"{len(evidence)} pieces of evidence")
    d = diagnose(evidence)
    failed = next((r["unique_id"].split(".")[-1] for r in json.loads((folder / "run_results.json").read_text())["results"]
                   if r["status"] == "error"), d.failed_step)
    note = incident_note(d, evidence, blast_radius(folder, failed), check(d, evidence))
    out = HERE.parent / ".state" / "incident_note.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(note)
    print(note)
