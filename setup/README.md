# Laptop Setup

Do the parts in order. Windows commands are for PowerShell (VS Code's default terminal on Windows).

| Part | Chapter | Adds |
| --- | --- | --- |
| [1](#part-1-python-git-vs-code-and-the-repo) | 1 | Python, Git, VS Code, the repo, `.venv` |
| [2](#part-2-ollama-and-your-first-local-model) | 2 | Ollama, `qwen3:4b-instruct` |
| [3](#part-3-the-openai-library-and-your-env-file) | 3 | `openai`, `.env` |
| [4](#part-4-pydantic-and-instructor) | 4 | `pydantic`, `instructor` |
| 5–28 | 5–28 | Coming soon; use each chapter's Laptop Setup box |

---

## Part 1: Python, Git, VS Code and the repo

### 1.1 Python 3.12+

- **Windows:** installer from python.org/downloads. **Check "Add python.exe to PATH"**. Or `winget install Python.Python.3.12`
- **macOS:** installer from python.org/downloads, or `brew install python@3.12`
- **Linux:** `sudo apt install -y python3 python3-venv python3-pip`

> 📸 *Windows installer with "Add python.exe to PATH" checked.*

Check in a new terminal: `python --version` (macOS/Linux: `python3 --version`).

### 1.2 Git

- **Windows:** git-scm.com, accept defaults. Or `winget install Git.Git`
- **macOS:** `xcode-select --install`
- **Linux:** `sudo apt install -y git`

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

### 1.3 VS Code

1. Install from code.visualstudio.com.
   - **Windows:** tick **Add to PATH**.
   - **macOS:** Cmd+Shift+P → **Shell Command: Install 'code' command in PATH**.
2. Extensions (Ctrl+Shift+X) → search `python` → install **Python** by Microsoft (blue tick). It adds Pylance and Python Debugger too.

![The Python extension by Microsoft in the Extensions panel](img/p1-python-extension-win.png)

### 1.4 Clone the repo

In VS Code: **File → Open Folder** → pick (or make) a folder for your work. Then **Terminal → New Terminal**:

```bash
git clone https://github.com/cloudavishek/ai-agents-zero-to-hero.git
cd ai-agents-zero-to-hero
```

![Cloning the repo in the VS Code terminal (Windows)](img/p1-clone-win.png)

### 1.5 Virtual environment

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

### 1.6 Check

```bash
python labs/ch01-agents-in-one-chapter/check_setup.py
```

Expect four `[ OK ]` lines.

![check_setup.py with four OK lines (Windows)](img/p1-check-win.png)

### Troubleshooting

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

## Part 2: Ollama and your first local model

Needs about 5 GB disk. 8 GB RAM works; 16 GB is better.

### 2.1 Install

- **Windows/macOS:** ollama.com/download
- **Linux:** `curl -fsSL https://ollama.com/install.sh | sh`

### 2.2 Start it

- **Windows:** starts automatically; icon in the system tray.
- **macOS:** open Ollama from Applications; icon in the menu bar.
- **Linux:** runs as a service, or `ollama serve`.

Check: http://localhost:11434 shows **Ollama is running**.

![Ollama's llama icon in the Windows system tray (click ^ to see it)](img/p2-ollama-tray-win.png)

### 2.3 Get the model

```bash
ollama pull qwen3:4b-instruct
python labs/ch02-how-llms-think/check_ollama.py
```

Expect `All set for Chapter 2.`

### Troubleshooting

| Error | Fix |
| --- | --- |
| `ollama: command not found` | Reopen the terminal |
| localhost:11434 won't open | Start Ollama (2.2) |
| Download stalls | Run `ollama pull` again; it resumes |
| Very slow | Close apps, or use `llama3.2:3b` or a free API |

---

## Part 3: The openai library and your .env file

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

## Part 4: Pydantic and Instructor

```bash
pip install -c constraints.txt pydantic instructor
python labs/ch04-prompts-that-return-json/naive_extract.py
```

Expect ten result lines.
