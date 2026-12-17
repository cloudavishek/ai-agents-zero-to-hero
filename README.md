# The AI-Powered Data Engineer

*A Free-Stack Guide to Building and Shipping AI Agents · Zero to Hero in 12 Weeks*

Companion code for the book by **Avishek Chowdhury**. Every chapter has a hands-on lab; everything runs on free LLMs (local with Ollama, or free APIs).

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

## Start here

1. Follow the step-by-step **[Laptop Setup guide](setup/README.md)**, Chapter 1 (the book's Chapter 1 has the short version).
   Not sure your laptop can run models? The book's Appendix H covers hardware and free APIs.
2. Check your laptop:
   ```bash
   python labs/ch01-agents-in-one-chapter/check_setup.py
   ```
3. Run Yantra's first shift:
   ```bash
   python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py
   ```

## Installing libraries

Each chapter's Laptop Setup installs only what that chapter needs, always with `-c constraints.txt` (run from the repo root), which keeps you on versions the labs were tested with. Prefer everything at once? `pip install -c constraints.txt -r requirements.txt`. Airflow (Chapter 15) is the one exception: it gets its own environment.

## Layout

| Folder | What's in it |
| --- | --- |
| `labs/chNN-*/` | One lab per chapter: `README.md` (the Lab Ticket), `starter/` to type into, `solution/` to check against |
| `setup/` | The step-by-step Laptop Setup guide, one section per chapter, for Windows, macOS and Linux |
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
| 12 | `langchain[mcp]` (brings `mcp` and `fastmcp`) |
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
