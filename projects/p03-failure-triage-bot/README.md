# Project 3: Pipeline Failure Triage Bot

**Difficulty:** Medium · **Builds on:** Chapters 15, 21, 27

## The problem
On-call engineers spend the first 40 minutes of every incident reading logs.

## What the agent does
Picks up Airflow failures, reads logs, dbt results and lineage, finds the likely root cause and posts an incident note to the team channel.

## Architecture and stack (all free)
Airflow failure callbacks, dbt run_results.json, OpenLineage (Marquez), the Ch21 doctor, a Slack or Teams webhook, Ch27 metrics.

## Services
Optional: Marquez for lineage (see marquezproject.ai; it ships its own compose file). Everything else runs in Python.

## Milestones
1. Copy `sample_data/incidents/` and run Chapter 21's doctor on each.
2. Trigger it from an Airflow `on_failure_callback` with the failed task's log.
3. Post the note to a webhook (start with a local file; never put the webhook URL in git).
4. Measure: time-to-note and how often the root cause was right.

## Stretch goal
Group repeated failures into one incident and track mean time to recovery in Grafana.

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
