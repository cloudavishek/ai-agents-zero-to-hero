# Laptop Setup

One section per chapter, grouped by the book's six Parts. Do them in order: each builds on the one before. Every chapter's **Laptop Setup** box in the book matches its section here.

Run commands from the repo root with `(.venv)` active, unless a step says otherwise. Windows commands are for PowerShell (VS Code's default terminal on Windows).

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

## What to keep running

Some chapters need a service running in its own terminal. Stop one too early and later steps fail. Each chapter below starts with a **Keep running** line.

| Service | Chapters | Start it (each in its own terminal) |
| --- | --- | --- |
| Ollama | 2–12, 19–30 | Windows and macOS: the Ollama app (tray or menu bar icon). Linux: `ollama serve` |
| AI gateway | 5–12, 19–30, **only if** `.env` has `LLM_BASE_URL=http://localhost:4000` | `.venv` active: `python labs/ch05-ai-gateway/start_gateway.py` |
| Supplier API | 13, 14, 15 | `.venv` active: `python labs/ch13-data-toolkit/supplier_api.py` |
| Airflow | 15 (and one step in 19, 29, project 3) | In Ubuntu or your Mac/Linux terminal: activate `.venv-airflow`, the three `export` lines from Chapter 15, then `airflow standalone` |

Don't want to run the gateway? In `.env` set `LLM_BASE_URL=http://localhost:11434/v1`, `LLM_API_KEY=ollama`, `LLM_MODEL=qwen3:4b-instruct`: every lab then talks to Ollama directly. Using a free API instead of Ollama? You don't need Ollama running.

| Book Part | Chapter | Adds |
| --- | --- | --- |
| 1. Foundations | [1](#chapter-1-python-git-vs-code-and-the-repo) | Python, Git, VS Code, the repo, `.venv` |
| | [2](#chapter-2-ollama-and-your-first-local-model) | Ollama, `qwen3:4b-instruct` |
| | [3](#chapter-3-the-openai-library-and-your-env-file) | `openai`, `litellm`, `.env` |
| | [4](#chapter-4-pydantic-and-instructor) | `pydantic`, `instructor` |
| | [5](#chapter-5-the-ai-gateway) | `tenacity`, `litellm[proxy]`, a gateway key |
| 2. Building AI Agents | [6](#chapter-6-tools) · [7](#chapter-7-agent-patterns) | nothing new |
| | [8](#chapter-8-langchain-and-langgraph) | `langchain`, `langchain-openai`, `langgraph` |
| | [9](#chapter-9-memory) | `langgraph-checkpoint-sqlite` |
| | [10](#chapter-10-long-running-agents) | nothing new |
| | [11](#chapter-11-rag) | `qdrant-client`, `rank-bm25`, `nomic-embed-text` |
| | [12](#chapter-12-mcp) | `langchain[mcp]` |
| 3. Data Engineering Essentials | [13](#chapter-13-the-data-toolkit) | `duckdb`, `polars`, `pyarrow`, `requests` |
| | [14](#chapter-14-pipelines-that-dont-break) | nothing new |
| | [15](#chapter-15-apache-airflow) | Airflow, in its own environment |
| | [16](#chapter-16-dbt-and-iceberg) | `dbt-duckdb`, `pyiceberg` |
| | [17](#chapter-17-quality-gates) · [18](#chapter-18-training-ready-data) | nothing new |
| 4. AI Agents for Data Engineering | [19](#chapter-19-self-refreshing-rag) | nothing new |
| | [20](#chapter-20-text-to-sql) | `sqlglot` |
| | [21](#chapter-21-pipeline-doctor) · [22](#chapter-22-dbt-builder) | nothing new |
| | [23](#chapter-23-pii-guardian) | `presidio-analyzer`, `presidio-anonymizer`, `faker`, spaCy model |
| | [24](#chapter-24-multi-agent-team) | nothing new |
| 5. Shipping to Production | [25](#chapter-25-evals-and-tests) | `pytest` |
| | [26](#chapter-26-security) | optional `llama-guard3:1b` |
| | [27](#chapter-27-observability) | OpenTelemetry, `prometheus-client`; optional Docker |
| | [28](#chapter-28-ship-it) | `fastapi`, `uvicorn`, `httpx`; Docker, kind, kubectl, Helm |
| 6. Capstone and Beyond | [29](#chapter-29-capstone) · [30](#chapter-30-your-project) | nothing new |

---

## Part 1: Foundations

### Chapter 1: Python, Git, VS Code and the repo

**Keep running:** nothing

#### 1.1 Python 3.12+

- **Windows:** installer from python.org/downloads. **Check "Add python.exe to PATH"**. Or `winget install Python.Python.3.12`
- **macOS:** installer from python.org/downloads, or `brew install python@3.12`
- **Linux:** `sudo apt install -y python3 python3-venv python3-pip`

> 📸 *Windows installer with "Add python.exe to PATH" checked.*

Check in a new terminal: `python --version` (macOS/Linux: `python3 --version`).

#### 1.2 Git

- **Windows:** git-scm.com, accept defaults. Or `winget install Git.Git`
- **macOS:** `xcode-select --install`
- **Linux:** `sudo apt install -y git`

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

#### 1.3 VS Code

1. Install from code.visualstudio.com.
   - **Windows:** check **Add to PATH**.
   - **macOS:** Cmd+Shift+P → **Shell Command: Install 'code' command in PATH**.
2. Extensions (Ctrl+Shift+X) → search `python` → install **Python** by Microsoft (blue check mark). It adds Pylance and Python Debugger too.

![The Python extension by Microsoft in the Extensions panel](img/p1-python-extension-win.png)

#### 1.4 Clone the repo

In VS Code: **File → Open Folder** → pick (or make) a folder for your work. Then **Terminal → New Terminal**:

```bash
git clone https://github.com/cloudavishek/ai-agents-zero-to-hero.git
cd ai-agents-zero-to-hero
```

![Cloning the repo in the VS Code terminal (Windows)](img/p1-clone-win.png)

#### 1.5 Virtual environment

Same terminal, still inside `ai-agents-zero-to-hero`:

```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

```powershell
# Windows
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Prompt should start with `(.venv)`. Windows error *"running scripts is disabled"*:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Now open the repo in its own window:

```bash
code .
```

1. Choose **Yes, I trust the authors**.
2. Ctrl+Shift+P → **Python: Select Interpreter** → `.venv`. Not listed? Click ↻ (top right of the list).
3. **Terminal → New Terminal**. It starts with `(.venv)` on its own.

```bash
python -m pip install --upgrade pip
```

![Select Interpreter with .venv selected (Windows)](img/p1-interpreter-venv-win.png)

#### 1.6 Check

```bash
python labs/ch01-agents-in-one-chapter/check_setup.py
```

Expect four `[ OK ]` lines.

![check_setup.py with four OK lines (Windows)](img/p1-check-win.png)

#### Troubleshooting

| Error | Fix |
| --- | --- |
| `python is not recognized` (Windows) | Reinstall Python with "Add to PATH"; reopen VS Code |
| `python` opens the Microsoft Store | Settings → Apps → App execution aliases → turn off Python |
| `code: command not found` | See 1.3, or use File → Open Folder |
| `.venv` missing from Select Interpreter | Click ↻ in the list, or **Enter interpreter path…** → `.venv\Scripts\python.exe` (macOS/Linux: `.venv/bin/python`). Happens if VS Code opened before `.venv` existed |
| ⚠ on the terminal tab | Hover it → **Relaunch Terminal** |
| Wrong Python in VS Code | Python: Select Interpreter → `.venv`; open a new terminal |
| `venv` fails on Ubuntu | `sudo apt install -y python3-venv` |

<details><summary>Screenshot: <code>.venv</code> missing from the list</summary>

![Select Interpreter without .venv](img/p1-interpreter-missing-win.png)

</details>

---

### Chapter 2: Ollama and your first local model

**Keep running:** Ollama

Needs about 5 GB disk. 8 GB RAM works; 16 GB is better.

#### 2.1 Install

- **Windows/macOS:** ollama.com/download
- **Linux:** `curl -fsSL https://ollama.com/install.sh | sh`

#### 2.2 Start it

- **Windows:** starts automatically; icon in the system tray.
- **macOS:** open Ollama from Applications; icon in the menu bar.
- **Linux:** runs as a service, or `ollama serve`.

Check: http://localhost:11434 shows **Ollama is running**.

![Ollama's llama icon in the Windows system tray (click ^ to see it)](img/p2-ollama-tray-win.png)

#### 2.3 Get the model

```bash
ollama pull qwen3:4b-instruct
python labs/ch02-how-llms-think/check_ollama.py
```

Expect `All set for Chapter 2.`

#### Troubleshooting

| Error | Fix |
| --- | --- |
| `ollama: command not found` | Reopen the terminal |
| localhost:11434 won't open | Start Ollama (2.2) |
| Download stalls | Run `ollama pull` again; it resumes |
| Very slow | Close apps, or use `llama3.2:3b` or a free API |

---

### Chapter 3: The openai library and your .env file

**Keep running:** Ollama

```bash
pip install -c constraints.txt openai litellm python-dotenv
cp .env.example .env            # Windows: Copy-Item .env.example .env
```

`-c constraints.txt` keeps tested versions. Always run `pip install` from the repo root.

`.env` defaults to the local model:

```text
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen3:4b-instruct
```

![.env open in VS Code (Windows)](img/p3-env-win.png)

**Optional free API:** get a key at console.groq.com. In `.env`, comment out the Ollama lines, uncomment the Groq lines, paste the key. Fake or public data only.

Check:

```bash
python labs/ch03-your-free-llm-stack/hello_llm.py
git status          # .env must NOT be listed
```

| Error | Fix |
| --- | --- |
| `No module named 'openai'` | Activate `.venv`, rerun `pip install` |
| `.env.example` not found | `cd` to the repo root |
| `401` | Key wrong, or has quotes/spaces |

---

### Chapter 4: Pydantic and Instructor

**Keep running:** Ollama

```bash
pip install -c constraints.txt pydantic instructor
python labs/ch04-prompts-that-return-json/naive_extract.py
```

Expect ten result lines.

---

### Chapter 5: The AI gateway

**Keep running:** Ollama · gateway (you start it in this chapter)

From here you'll often use **two terminals**: one runs the gateway, one for work. Both use `.venv`.

```bash
pip install -c constraints.txt tenacity "litellm[proxy]"
python -c "import secrets; print('sk-' + secrets.token_urlsafe(24))"
```

1. In `.env`: `LITELLM_MASTER_KEY=<what it printed>` (and `GROQ_API_KEY` if you have one).
2. Terminal 2: `python labs/ch05-ai-gateway/start_gateway.py`
3. In `.env`: `LLM_BASE_URL=http://localhost:4000`, `LLM_API_KEY=<master key>`, `LLM_MODEL=yantra-brain`
4. Terminal 1: `python labs/ch05-ai-gateway/chaos_test.py`

| Error | Fix |
| --- | --- |
| `LITELLM_MASTER_KEY is missing` | Step 1 |
| `No module named ...` when starting the gateway | `pip install -c constraints.txt "litellm[proxy]"` in `.venv` |
| Port 4000 busy | Another gateway is running: close that terminal |

---

## Part 2: Building AI Agents

### Chapter 6: Tools

**Keep running:** Ollama · gateway (if used)

Nothing to install. Check your model can call tools:

```bash
python labs/ch06-giving-yantra-hands/solution/yantra_hands.py --approve all
```

No tool calls at all? Try `qwen3:8b` or a free API.

### Chapter 7: Agent patterns

**Keep running:** Ollama · gateway (if used)

Nothing to install.

```bash
python labs/ch07-agent-patterns/solution/sidekick.py "When does the nightly pipeline start?"
```

### Chapter 8: LangChain and LangGraph

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt langchain langchain-openai langgraph
python labs/ch08-langgraph/solution/yantra_graph.py --approve all
```

### Chapter 9: Memory

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt langgraph-checkpoint-sqlite
python labs/ch09-memory/solution/coffee_bot.py --demo
```

Optional: VS Code extension **SQLite Viewer**, to look inside the `.sqlite` files.

### Chapter 10: Long-running agents

**Keep running:** Ollama · gateway (if used)

Nothing to install. The lab crashes the job on purpose with `CRASH_ON`:

| | Set | Remove |
| --- | --- | --- |
| macOS/Linux | `CRASH_ON=2026-12-04 python ...` | not needed |
| Windows | `$env:CRASH_ON="2026-12-04"` | `Remove-Item Env:CRASH_ON` |

### Chapter 11: RAG

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt qdrant-client rank-bm25
ollama pull nomic-embed-text          # embedding model, about 274 MB
cd labs/ch11-rag
python ingest.py
python solution/ask.py "How much is my learning budget?"
```

### Chapter 12: MCP

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt "langchain[mcp]"
cd labs/ch12-mcp
python make_mart.py
python solution/ask_mart.py "Revenue per store on 2026-12-05?"
```

---

## Part 3: Data Engineering Essentials

### Chapter 13: The data toolkit

**Keep running:** supplier API (you start it in this chapter)

```bash
pip install -c constraints.txt duckdb polars pyarrow requests
cd labs/ch13-data-toolkit
python supplier_api.py          # terminal 2: leave it running for Part 3
python solution/ingest.py       # terminal 1
python explore.py
```

### Chapter 14: Pipelines that don't break

**Keep running:** supplier API

Nothing to install. Keep `supplier_api.py` (Chapter 13) running.

### Chapter 15: Apache Airflow

**Keep running:** supplier API · Airflow (you start it in this chapter)

Airflow gets its own environment. About 15 minutes.

**Windows:** Airflow doesn't run on Windows directly. Install WSL2 first (PowerShell as administrator), restart, then do the rest in the **Ubuntu** terminal:

```powershell
wsl --install
```

**Windows:** in Ubuntu, your Windows drives are under `/mnt`. `C:\Users\you\...\ai-agents-zero-to-hero` is `/mnt/c/Users/you/.../ai-agents-zero-to-hero`, so go there first (use your own path):

```bash
cd /mnt/c/Users/you/code/ai-agents-zero-to-hero
sudo apt update
sudo apt install -y python3-venv python3-pip
```

Ubuntu has its own Python, so `.venv-airflow` is a Linux environment, separate from your Windows `.venv`.

**All systems** (macOS/Linux terminal, or Ubuntu on Windows), from the repo root:

```bash
python3 -m venv .venv-airflow && source .venv-airflow/bin/activate
pip install "apache-airflow>=3.1,<4" dbt-duckdb duckdb polars pyarrow requests pyyaml
export AIRFLOW_HOME=$PWD/labs/ch15-airflow/.state/airflow
export AIRFLOW__CORE__DAGS_FOLDER=$PWD/labs/ch15-airflow/dags
export AIRFLOW__CORE__LOAD_EXAMPLES=False
airflow standalone
```

UI at http://localhost:8080; the login is printed in the terminal. Use `.venv-airflow` only for Airflow; everything else stays in `.venv`.

### Chapter 16: dbt and Iceberg

**Keep running:** nothing

```bash
pip install -c constraints.txt dbt-duckdb "pyiceberg[sql-sqlite,pyarrow]"
cd labs/ch16-dbt-lakehouse
dbt build --project-dir chai_chips --profiles-dir chai_chips
python export_iceberg.py
```

Expect `PASS=12`.

### Chapter 17: Quality gates

**Keep running:** nothing

Nothing to install.

```bash
cd labs/ch17-quality-gates/solution
python quality_gate.py ../batches/good_batch.json
python quality_gate.py ../batches/bad_batch.json
```

### Chapter 18: Training-ready data

**Keep running:** nothing

Nothing required. Optional: `pip install dvc` and `pip install feast`.

```bash
python labs/ch18-training-ready-data/build_training_set.py
```

---

## Part 4: AI Agents for Data Engineering

### Chapter 19: Self-refreshing RAG

**Keep running:** Ollama · gateway (if used) · Airflow for step 7 only

Nothing new. Needs `nomic-embed-text` (Chapter 11) and, for the DAG, the Airflow environment (Chapter 15).

### Chapter 20: Text-to-SQL

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt sqlglot
cd labs/ch16-dbt-lakehouse
dbt build --project-dir chai_chips --profiles-dir chai_chips
cd ../ch20-text-to-sql/solution
python sql_agent.py "Which store sold the most on 5 December?"
```

### Chapter 21: Pipeline doctor

**Keep running:** Ollama · gateway (if used)

Nothing to install.

```bash
cd labs/ch21-pipeline-doctor/solution
python doctor.py ../incident
```

### Chapter 22: dbt builder

**Keep running:** Ollama · gateway (if used)

Nothing to install. Needs `git` (Chapter 1).

```bash
cd labs/ch22-dbt-builder/solution
python dbt_builder.py ../tickets/DATA-142.md
```

### Chapter 23: PII guardian

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt presidio-analyzer presidio-anonymizer faker
python -m spacy download en_core_web_sm       # about 15 MB
cd labs/ch23-pii-guardian
python make_customers.py
cd solution
python pii_guardian.py
```

### Chapter 24: Multi-agent team

**Keep running:** Ollama · gateway (if used)

Nothing to install. Optional: `pip install crewai`, in a **separate** venv (it pins its own versions).

```bash
cd labs/ch24-multi-agent/solution
python data_team.py ../DATA-143.md
```

---

## Part 5: Shipping to Production

### Chapter 25: Evals and tests

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt pytest
cd labs/ch25-evals
pytest -q tests
python run_evals.py
```

### Chapter 26: Security

**Keep running:** Ollama · gateway (if used)

Nothing required. Optional safety model (about 1 GB):

```bash
ollama pull llama-guard3:1b
```

Then in `.env`: `GUARD_MODEL=llama-guard3:1b`.

```bash
cd labs/ch26-security/solution
python run_attacks.py --no-defenses
```

### Chapter 27: Observability

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt opentelemetry-sdk opentelemetry-exporter-otlp prometheus-client
cd labs/ch27-observability/solution
python observed_agent.py
```

Optional: Docker Desktop (Windows/macOS) or Docker Engine (Linux), 16 GB RAM recommended, for the Grafana and Phoenix dashboards.

### Chapter 28: Ship it

**Keep running:** Ollama · gateway (if used)

```bash
pip install -c constraints.txt fastapi "uvicorn[standard]" httpx
```

For stops 2–4 (about 30 minutes, 16 GB RAM recommended):

| Tool | Needed for | Get it |
| --- | --- | --- |
| Docker Desktop / Engine | Stop 2 onward | docker.com |
| kind | Stop 3 | kind.sigs.k8s.io |
| kubectl | Stop 3 | kubernetes.io/docs/tasks/tools |
| Helm | Stop 4 | helm.sh |
| Terraform | Stop 4 (optional) | developer.hashicorp.com/terraform/install |

Windows: `winget install Docker.DockerDesktop Kubernetes.kind Kubernetes.kubectl Helm.Helm Hashicorp.Terraform`

---

## Part 6: Capstone and Beyond

### Chapter 29: Capstone

**Keep running:** Ollama · gateway (if used). `run_capstone.py` starts the supplier API itself. The Airflow step also needs Airflow and the supplier API.

Nothing new. The capstone runs labs 13–28, so do each of those at least once first. To run it: [lab 29](../labs/ch29-capstone/README.md).

### Chapter 30: Your project

**Keep running:** Ollama · gateway (if used) · Airflow for project 3's step 3 only

Nothing new for most projects. Some have an optional service, started from the repo root (needs Docker, [Chapter 28](#chapter-28-ship-it)):

| Project | Optional service | Start | Stop |
| --- | --- | --- | --- |
| p01, p09 | Qdrant server | `docker compose --profile vector up -d` | `docker compose --profile vector down` |
| p10 | Prometheus + Grafana | `docker compose --profile observability up -d` | `docker compose --profile observability down` |
| p03 | Marquez (lineage) | its own compose file, from marquezproject.ai | |

Without them, each starter still runs (Qdrant runs inside Python). To run a project: [projects/README.md](../projects/README.md).
