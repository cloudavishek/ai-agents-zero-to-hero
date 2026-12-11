# Ten projects you can build next (Chapter 30)

Each folder has a one-page brief (`README.md`), fake sample data, a `starter.py` that runs today, and a `compose.yaml` for any services. Pick one that matches a problem at your own work, build it on free models, and put it in your portfolio.

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

| # | Project | Difficulty | Builds on |
| --- | --- | --- | --- |
| 1 | [Enterprise Knowledge Assistant](p01-knowledge-assistant/) | Medium | Ch 11, 19, 26 |
| 2 | [Ask-Your-Data Analytics Agent](p02-ask-your-data/) | Medium | Ch 16, 20, 25 |
| 3 | [Pipeline Failure Triage Bot](p03-failure-triage-bot/) | Medium | Ch 15, 21, 27 |
| 4 | [Requirements-to-dbt Builder](p04-requirements-to-dbt/) | Hard | Ch 16, 22, 25 |
| 5 | [Legacy ETL Migration Assistant](p05-legacy-etl-migration/) | Hard | Ch 14, 22, 24 |
| 6 | [PII Scanner & Test Data Service](p06-pii-test-data/) | Medium | Ch 23, 26 |
| 7 | [Data Contract Guardian](p07-data-contract-guardian/) | Medium | Ch 17, 21, 28 |
| 8 | [Document Intake Pipeline](p08-document-intake/) | Easy | Ch 4, 14, 25 |
| 9 | [Support Agent with Account Actions](p09-support-agent-actions/) | Medium | Ch 8, 12, 26 |
| 10 | [AI & Data FinOps Agent](p10-finops-agent/) | Medium | Ch 20, 27 |

**Start with Project 8** if you're new: its starter already extracts, validates, loads and routes invoices to a review queue.

## Before you start

- Do the labs in the project's **Builds on** column first.
- Setup: nothing new ([Chapter 30](../setup/README.md#chapter-30-your-project) lists the optional services).
- **Keep running:** Ollama (or a free API in `.env`) · the gateway if `.env` points to it. Project 3's step 3 also needs Airflow ([what to keep running](../setup/README.md#what-to-keep-running)).

## Run a project

From the repo root, with `.venv` active:

```bash
cd projects/p08-document-intake
python starter.py
```

Swap `p08-document-intake` for your project's folder. Then follow its `README.md`: run the starter, read it, then the four steps.

All sample data is fake (made by hand or with Faker). Never commit real company or personal data to a portfolio repo.
