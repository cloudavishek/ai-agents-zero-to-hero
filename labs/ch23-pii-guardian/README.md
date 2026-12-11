# Lab CH23: The PII guardian

**Time:** 60 min · **Setup:** [Chapter 23](../../setup/README.md#chapter-23-pii-guardian) · **Model:** `qwen3:4b-instruct` or a free API

**[Keep running](../../setup/README.md#what-to-keep-running):** Ollama · gateway (if used)

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Find personal data in a fake customer table, tag it, mask it, and keep an audit trail. Presidio finds PII on your laptop. The model only **proposes** a tag and action per column, and only sees masked samples like `<EMAIL_ADDRESS>`. Code has the last word: if the detector found PII, "keep" is overruled.

```bash
cd labs/ch23-pii-guardian
python make_customers.py
```

Expect `200 fake customers in .../.state/crm.duckdb`.

## 1. Run the guardian

```bash
cd solution
python pii_guardian.py
```

Expect a decision per column:

```text
column          detector saw                 action  decided by
full_name       PERSON 80%                   mask    model
email           EMAIL_ADDRESS 100%           hash    model
mobile          IN_MOBILE 100%               mask    model
notes           IN_MOBILE 10%                redact  model
c7              EMAIL_ADDRESS 100%           redact  floor: detector saw PII in 100% of samples
...
Wrote customers_safe, .state/catalog_tags.yml and .state/pii_audit.jsonl
```

Which column did the floor overrule, and why did its name fool the model?

<details><summary>Answer</summary>

`c7`: the name says nothing, so the model guessed "keep". The detector saw emails in every sample, so code overruled it.
</details>

## 2. Finish the floor

Run the starter first:

```bash
python ../starter/pii_guardian.py
```

Its `Safe sample:` shows names, emails and phone numbers in clear text: nothing is enforced yet. Finish `enforce_floor()` in `../starter/pii_guardian.py` (TODO) and run it again. Your decisions should match step 1 (the starter writes `customers_safe_starter`).

<details><summary>Answer</summary>

```python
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
```
</details>

## 3. Free text

Look at the `Safe sample:` line from step 1. `notes` was redacted, yet `Allergic to peanuts` is still there. Why didn't the detector catch it? What should happen to free-text columns?

<details><summary>Answer</summary>

Presidio looks for patterns like phone numbers and emails. Health details are sensitive but have no pattern. Free text is risky: drop it, or keep it only for people who need it. A floor of 0.3 also misses a phone number in 1 of 10 notes (10%); for free-text columns, a much lower floor (any hit) is safer.
</details>

## 4. The salt

Hashed emails stay joinable (the same email always gives the same hash). Add `PII_SALT=<some random text>` to `.env` and run step 1 again. The hashes change. Why must the salt be secret?

<details><summary>Answer</summary>

Without a secret salt, anyone can hash a list of known emails and match them to your table. That undoes the masking.
</details>

## 5. Who uses the safe table?

Chapter 20's agent may only read allow-listed tables. If you added `customers_safe` to its list, what could it answer? What could it never answer?

## 6. Security check

What leaves your laptop? (Read what `propose()` sends.) Who can read `crm.duckdb`, the audit log and the tags? How long do you keep the raw table?

## Done when

- [ ] No column with detected PII is kept in clear text
- [ ] Every decision is in `.state/pii_audit.jsonl`, with who made it

## Troubleshooting

| Error | Fix |
| --- | --- |
| `Can't find model 'en_core_web_sm'` | `python -m spacy download en_core_web_sm` |
| `No module named 'presidio_analyzer'` | Redo setup Chapter 23 |
| A city shows as `PERSON` | The small spaCy model makes mistakes; the floor is why that's acceptable |
