# Project 8: Document Intake Pipeline

**Difficulty:** Easy · **Builds on:** Chapters 4, 14, 25

## The problem
Someone types invoice details into a spreadsheet by hand, and mistakes slip through.

## What the agent does
Extracts validated fields from invoices, contracts or forms, loads them into the warehouse, and sends low-confidence ones to a human.

## Architecture and stack (all free)
Pydantic structured output (Ch4), DuckDB upserts (Ch14), a review queue, a golden set (Ch25).

## Services
No services needed: everything runs in Python with DuckDB. Add services to `compose.yaml` (profile `pNN`) when you need them.

## Milestones
1. Run `starter.py` on `sample_data/inbox/`: it already extracts, validates and loads.
2. Add checks in code: totals add up, dates are real, supplier is known.
3. Route anything that fails a check to `review_queue` instead of the warehouse.
4. Make a golden set of 20 documents and track accuracy per field.

## Stretch goal
Accept PDFs (Docling or pypdf) and photos (a vision model).

## Show it in your portfolio
- A README with a diagram, a 2-minute demo video, and your eval score.
- The security checklist below, filled in honestly.
- One "what went wrong and how I fixed it" paragraph. Hiring managers love these.

## Security checklist
- [ ] No real personal or company data in the repo; `sample_data/` is fake.
- [ ] Secrets only in `.env` (never committed); least-privilege tokens.
- [ ] The model proposes; code decides anything that writes, deletes, spends or sends.
- [ ] An attack suite (Chapter 26) runs before every release.
- [ ] Traces and logs hold no secrets or personal data (Chapter 27).

`starter.py` loads the sample data and marks where to start. Run it from this folder: `python starter.py`.
