# Lab Ticket CH23: The PII guardian

**Time:** about 60 minutes · **Needs:** `pip install -c constraints.txt presidio-analyzer presidio-anonymizer faker` and `python -m spacy download en_core_web_sm` (about 15 MB), plus your LLM `.env`

Find personal data in a (fake) customer table, tag it, mask it, and keep an audit trail. Presidio does the detecting on your laptop. The model only *proposes* a tag and action per column, and only ever sees masked examples like `<EMAIL_ADDRESS>`. Code has the last word: if the detector found PII, "keep" is overruled.

```bash
cd labs/ch23-pii-guardian
python make_customers.py               # 200 FAKE customers (Faker, en_IN)
cd solution && python pii_guardian.py
```

Outputs in `.state/`: the `customers_safe` table in `crm.duckdb`, `catalog_tags.yml` and the append-only `pii_audit.jsonl`.

## Tasks

1. Run it. Which column did the floor overrule, and why did its name fool the model?
2. Finish `enforce_floor()` in `starter/pii_guardian.py` (TODO) and compare your table with the solution's.
3. `notes` is free text: only about 1 in 10 values has a phone number. Should free-text columns use a lower floor? Change it and rerun.
4. Set `PII_SALT` in `.env` and rerun: hashed emails change but stay joinable. Why must the salt be secret?
5. Make the Chapter 20 agent use `customers_safe` instead of the raw table (allow-list it). What can it now answer, and what can't it?
6. **Security checklist:** what leaves your laptop (check what `propose()` sends)? Who can read `crm.duckdb`, the audit log and the tags? How long do you keep raw data?

## Done when

No column with detected PII is kept in clear text, and every decision is in the audit log with who made it.

**Note:** `en_core_web_sm` is small and makes mistakes (it may call a city a PERSON). Larger spaCy models are better and much bigger. The floor rule is why that's acceptable.
