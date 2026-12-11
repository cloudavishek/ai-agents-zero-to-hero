# Project 3: Pipeline Failure Triage Bot

**Difficulty:** Medium · **Builds on:** Chapters 15, 21, 27 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Picks up Airflow failures, reads logs, dbt results and lineage, finds the likely root cause, and posts an incident note to the team channel.

## 1. Run the starter

```bash
cd projects/p03-failure-triage-bot
python starter.py
```

Expect:

```text
No incidents yet. Copy labs/ch21-pipeline-doctor/incident/ into sample_data/incidents/<name>/
```

## 2. Collect incidents

Copy `labs/ch21-pipeline-doctor/incident/` to `sample_data/incidents/qty-rename/`. Make two more by editing the logs (an HTTP 429, a disk-full error). Run the starter again.

**Done when:** the doctor writes a note for each incident.

## 3. Trigger it from Airflow

Needs Airflow running (setup Chapter 15).

In Chapter 15's DAG, add an `on_failure_callback` that saves the failed task's log and calls the doctor (Chapter 21's Take It to Work box has a sketch).

**Done when:** a failed task produces a note with no human involved.

## 4. Post the note

Start by writing to a local file. Then post to a Slack or Teams webhook; keep the URL in `.env`, never in git.

**Done when:** notes arrive in the channel.

## 5. Measure

Track time-to-note and how often the root cause was right (you decide, after each incident).

**Done when:** two numbers you can show.

## Stretch goal

Group repeated failures into one incident, and track mean time to recovery in Grafana.

## Services

Optional: Marquez for lineage (marquezproject.ai ships its own compose file).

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
| `No incidents yet` | Step 1: copy an incident folder into `sample_data/incidents/` |
