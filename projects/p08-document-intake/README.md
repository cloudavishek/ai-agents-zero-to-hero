# Project 8: Document Intake Pipeline

**Difficulty:** Easy · **Builds on:** Chapters 4, 14, 25 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Extracts validated fields from invoices, loads good ones into the warehouse, and sends doubtful ones to a human review queue. **The best place to start if you're new.**

## 1. Run the starter

```bash
cd projects/p08-document-intake
python starter.py
```

Expect:

```text
LOADED  01_darjeeling.txt: Darjeeling Leaf Traders DLT-2291 INR 121800
REVIEW  02_crispy_spud.txt: invoice number 'UNKNOWN' doesn't look real
...
1 invoices loaded, 5 waiting for a human (intake.duckdb)
```

How many load and how many go to review depends on your model.

## 2. Read the starter

It already extracts (Chapter 4's `Invoice` model), validates, upserts (Chapter 14) and routes to `review_queue`. Find the TODO checks.

**Done when:** you can say what happens to each email in `sample_data/inbox/`.

## 3. Checks in code

Add: totals add up, the date is real and not in the future, the supplier is in `known_suppliers.txt`.

**Done when:** a fake supplier goes to review, never the warehouse.

## 4. A golden set

Write down the right answer for 20 documents (make more emails). Score accuracy per field (Chapter 25).

**Done when:** a per-field score, e.g. total 19/20.

## 5. PDFs

Accept PDFs with pypdf or Docling.

**Done when:** a PDF invoice goes through the same checks.

## Stretch goal

Photos of paper invoices, with a vision model.

## Show it off

- A README with a diagram, a 2-minute demo video, and your eval score
- This security checklist, filled in honestly
- One "what went wrong and how I fixed it" paragraph: interviewers remember these

Chapter 30 has the resume bullet and interview questions.

## Security checklist

- [ ] No real personal or company data in the repo; `sample_data/` is fake
- [ ] Secrets only in `.env` (never committed); least-privilege tokens
- [ ] The model proposes; code decides anything that writes, deletes, spends or sends
- [ ] An attack suite (Chapter 26) runs before every release
- [ ] Traces and logs hold no secrets or personal data (Chapter 27)

## Troubleshooting

| Error | Fix |
| --- | --- |
| `No module named ...` | Activate `.venv`; install what the chapter it builds on installs |
| Everything goes to review | Small models struggle: read the reasons, add prompt rules (Chapter 4), or try a bigger model |
