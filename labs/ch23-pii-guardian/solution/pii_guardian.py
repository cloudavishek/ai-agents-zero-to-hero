"""SOLUTION. The PII guardian: find personal data, tag it, mask it, and write down why.

    python ../make_customers.py      # once: 200 FAKE customers
    python pii_guardian.py

1. SCAN     Presidio looks at a sample of every column (code, on your laptop)
2. PROPOSE  the model suggests a tag and action per column, seeing only MASKED samples
3. FLOOR    code overrules the model: if Presidio found PII, "keep" is not allowed
4. APPLY    write customers_safe (hash / mask / redact / drop) + catalog tags
5. AUDIT    every decision, with its reason and who made it, goes to an append-only log
"""
import datetime as dt
import hashlib
import json
import logging
import os
import re
import sys
from pathlib import Path

import duckdb
import yaml
from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine

logging.getLogger("tldextract").setLevel(logging.CRITICAL)      # offline is fine
logging.getLogger("presidio-analyzer").setLevel(logging.ERROR)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from llm import MODEL, client    # noqa: E402

STATE = HERE.parent / ".state"
DB = STATE / "crm.duckdb"
WATCH = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IN_MOBILE", "CREDIT_CARD", "IN_PAN", "IN_AADHAAR"]
FLOOR = 0.3          # share of sampled values with PII above which "keep" is forbidden
SALT = os.getenv("PII_SALT", "change-me")   # real life: a secret, never in code or git
ACTIONS = {"keep", "hash", "mask", "redact", "drop"}


def analyzer() -> AnalyzerEngine:
    nlp = NlpEngineProvider(nlp_configuration={
        "nlp_engine_name": "spacy", "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]}).create_engine()
    engine = AnalyzerEngine(nlp_engine=nlp, supported_languages=["en"])
    engine.registry.add_recognizer(PatternRecognizer(           # Indian mobile numbers, our own rule
        supported_entity="IN_MOBILE",
        patterns=[Pattern("in_mobile", r"(\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}\b", 0.7)]))
    return engine


# ---------- 1. Scan ----------
def scan(con, engine, sample: int = 40) -> dict:
    cols = con.sql("select column_name, data_type from information_schema.columns "
                   "where table_name = 'customers' order by ordinal_position").fetchall()
    found = {}
    for col, dtype in cols:
        values = [str(v[0]) for v in con.execute(
            f'select "{col}" from customers where "{col}" is not null using sample {sample} rows (reservoir, 42)'
        ).fetchall()]
        counts = {}
        for v in values:
            for r in engine.analyze(v, language="en", entities=WATCH, score_threshold=0.5):
                counts[r.entity_type] = counts.get(r.entity_type, 0) + 1
                break                                        # count each value once
        share = {k: round(n / max(len(values), 1), 2) for k, n in counts.items()}
        found[col] = {"type": dtype, "pii_share": share, "values": values}
    return found


def masked_examples(values: list[str], engine, anonymizer, n: int = 3) -> list[str]:
    """The model never sees raw personal data, only shapes like <EMAIL_ADDRESS>."""
    out = []
    for v in values[:n]:
        res = engine.analyze(v, language="en", entities=WATCH, score_threshold=0.5)
        out.append(anonymizer.anonymize(text=v, analyzer_results=res).text)
    return out


# ---------- 2. Propose ----------
SYSTEM = ("You propose masking policies for a customer table. For each column you get its name, type, "
          "the share of sampled values where a PII detector fired, and masked examples. Actions: keep, hash "
          "(still joinable), mask (show a little), redact (remove PII inside free text), drop. Reply with JSON "
          'only: {"columns": {"<name>": {"tag": "pii.email|pii.phone|pii.name|pii.free_text|none", '
          '"action": "...", "reason": "..."}}}')


def propose(found: dict, engine, anonymizer) -> dict:
    brief = {c: {"type": f["type"], "pii_share": f["pii_share"],
                 "examples": masked_examples(f["values"], engine, anonymizer)} for c, f in found.items()}
    raw = client().chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": json.dumps(brief, indent=1)}]).choices[0].message.content
    match = re.search(r"\{.*\}", raw, re.S)
    try:
        columns = json.loads(match.group(0))["columns"]
    except (AttributeError, ValueError, KeyError, TypeError):
        columns = {}                  # no usable proposal: the floor decides every column
    return columns if isinstance(columns, dict) else {}


# ---------- 3. Floor: code has the last word ----------
def enforce_floor(found: dict, policy: dict) -> list[dict]:
    decisions = []
    for col, f in found.items():
        p = policy.get(col, {"tag": "none", "action": "keep", "reason": "model said nothing"})
        decided_by = "model"
        if p.get("action") not in ACTIONS:
            p, decided_by = {**p, "action": "drop"}, "floor: unknown action"
        top = max(f["pii_share"].values(), default=0)
        if p["action"] == "keep" and top >= FLOOR:
            p = {**p, "action": "redact" if f["type"] == "VARCHAR" else "drop",
                 "tag": p.get("tag") if p.get("tag") not in (None, "none") else "pii.detected"}
            decided_by = f"floor: detector saw PII in {top:.0%} of samples"
        decisions.append({"column": col, **p, "decided_by": decided_by, "pii_share": f["pii_share"]})
    return decisions


# ---------- 4. Apply ----------
def apply(con, decisions: list[dict], engine, anonymizer) -> None:
    rows = con.sql("select * from customers").fetchall()
    names = [d[0] for d in con.sql("select * from customers limit 0").description]
    keep = [d for d in decisions if d["action"] != "drop"]

    def transform(value, action):
        if value is None or action == "keep":
            return value
        s = str(value)
        if action == "hash":
            return hashlib.sha256((SALT + "|" + s).encode()).hexdigest()[:16]
        if action == "mask":
            return s[:2] + "***" + (s[s.find("@"):] if "@" in s else s[-2:])
        res = engine.analyze(s, language="en", entities=WATCH, score_threshold=0.5)   # redact
        return anonymizer.anonymize(text=s, analyzer_results=res).text

    safe = [tuple(transform(r[names.index(d["column"])], d["action"]) for d in keep) for r in rows]
    con.execute("create or replace table customers_safe (" +
                ", ".join(f'"{d["column"]}" VARCHAR' for d in keep) + ")")
    con.executemany(f"insert into customers_safe values ({', '.join('?' * len(keep))})", safe)
    tags = {"customers": {d["column"]: {"tags": [d["tag"]], "action": d["action"]} for d in decisions}}
    (STATE / "catalog_tags.yml").write_text(yaml.safe_dump(tags, sort_keys=False))


# ---------- 5. Audit ----------
def audit(decisions: list[dict]) -> None:
    with open(STATE / "pii_audit.jsonl", "a") as f:                  # append-only
        when = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        for d in decisions:
            f.write(json.dumps({"at": when, "table": "customers", "model": MODEL, **d}) + "\n")


if __name__ == "__main__":
    engine, anonymizer = analyzer(), AnonymizerEngine()
    con = duckdb.connect(str(DB))
    found = scan(con, engine)
    decisions = enforce_floor(found, propose(found, engine, anonymizer))
    apply(con, decisions, engine, anonymizer)
    audit(decisions)
    print(f"{'column':15} {'detector saw':28} {'action':7} decided by")
    for d in decisions:
        seen = ", ".join(f"{k} {v:.0%}" for k, v in d["pii_share"].items()) or "-"
        print(f"{d['column']:15} {seen:28} {d['action']:7} {d['decided_by']}")
    print("\nSafe sample:", con.sql("select * from customers_safe limit 2").fetchall())
    print("Wrote customers_safe, .state/catalog_tags.yml and .state/pii_audit.jsonl")
