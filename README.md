# The AI-Powered Data Engineer

*A Free-Stack Guide to Building and Shipping AI Agents · Zero to Hero in 12 Weeks*

Companion code for the book by **Avi Chowdhury**. Every chapter has a hands-on lab; everything runs on free LLMs (local with Ollama, or free APIs).

## Start here

1. Follow **Chapter 1's Laptop Setup** (in the book), or the full guide with screenshots: [`setup/Chapter-01-Laptop-Setup.docx`](setup/Chapter-01-Laptop-Setup.docx).
2. Check your laptop:
   ```bash
   python labs/ch01-agents-in-one-chapter/check_setup.py
   ```
3. Run Yantra's first shift:
   ```bash
   python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py
   ```


## Test every lab with one command

`scripts/run_labs.py` runs the solution code of any chapter and writes a report to `lab-results/`.

```bash
# from the repo root, with .venv active and Ollama running
python scripts/run_labs.py 13            # one chapter
python scripts/run_labs.py 13-18 20      # ranges and lists
python scripts/run_labs.py all --keep-going
python scripts/run_labs.py --list        # what each chapter runs
python scripts/run_labs.py 2-4 --model gemma4:e4b    # try another model
```

Chapter 5 needs `--gateway-python .venv-gateway/bin/python` and Chapter 15 needs `--airflow-python .venv-airflow/bin/python` (on Windows, `Scripts\python.exe`). Chapter 28's image builds only with `--docker`. It starts the supplier API, builds the lake and lakehouse, and stops what it started.

**PASS means it ran and exited the way it should, not that the model's answer was good.** Read the logs in `lab-results/logs/`, and use Chapter 25's evals for quality. Commit your `lab-results/*.md` report if you'd like to share which model and laptop you tested on.

## Layout

| Folder | What's in it |
| --- | --- |
| `labs/chNN-*/` | One lab per chapter: `README.md` (the Lab Ticket), `starter/` to type into, `solution/` to check against |
| `setup/` | Setup guides (Word, with VS Code screenshots) when a chapter's setup is too long for the book |
| `projects/` | Starter folders for the ten projects in Chapter 30 |

## Versions

Tool versions are pinned in `requirements.txt` as chapters add them. **When the book and this repo disagree, trust the repo.**

| Chapter | Adds |
| --- | --- |
| 1 | Python 3.12+, Git, VS Code + Python extension |
| 2 | Ollama, with `qwen3:4b-instruct` (optional: `llama3.2:3b`, `qwen3:4b-thinking`) |
| 3 | `openai`, `litellm`, `python-dotenv`; your `.env` file; optional free API keys |
| 4 | `pydantic`, `instructor` |
| 5 | `litellm[proxy]`, `tenacity`; the gateway in `labs/ch05-ai-gateway/` |
| 6–7 | Nothing new |
| 8 | `langchain`, `langchain-openai`, `langgraph` |
| 9–10 | `langgraph-checkpoint-sqlite` |
| 11 | `qdrant-client`, `rank-bm25`; Ollama model `nomic-embed-text`; optional Docker (`docker compose --profile vector up`) |
| 12 | `mcp`, `langchain-mcp-adapters` |
| 13 | `duckdb`, `polars`, `pyarrow`, `requests` |
| 14 | Nothing new |
| 15 | Apache Airflow 3 in its own environment (WSL2 on Windows) |
| 16 | `dbt-core`, `dbt-duckdb`, `pyiceberg` |
| 17–18 | Nothing new (optional: `dvc`, `feast`) |
| 19 | Nothing new (Airflow from 15 for the refresh DAG) |
| 20 | `sqlglot` |
| 21–22 | Nothing new (`git` for the builder) |
| 23 | `presidio-analyzer`, `presidio-anonymizer`, `faker`; spaCy model `en_core_web_sm` |
| 24 | Nothing new (optional: `crewai` in a separate environment) |
| 25 | `pytest`; GitHub Actions workflow in `.github/workflows/labs-ci.yml` |
| 26 | Optional Ollama model `llama-guard3:1b` |
| 27 | `opentelemetry-sdk`, `opentelemetry-exporter-otlp`, `prometheus-client`; optional Docker (`--profile observability`) |
| 28 | `fastapi`, `uvicorn`, `httpx`; Docker, kind, kubectl, Helm; optional Terraform |
| 29–30 | Nothing new |

## Found a broken lab?

Open an issue or write an email to cloudavishek@gmail.com with the chapter number, your OS, and the full error. Small models and free APIs change often; reports help everyone.

## License

Code: MIT (see `LICENSE`). The book's text is not included in this repository.
