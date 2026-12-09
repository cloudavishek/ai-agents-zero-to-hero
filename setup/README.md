# Laptop Setup, step by step

Each chapter of the book ends with a short **Laptop Setup** box. This guide is the long version: every click and command, for **Windows**, **macOS** and **Linux**, with what you should see after each step.

**Do the parts in order.** Each part starts from where the previous one finished. Most chapters add only a package or two; a few (marked below) add a bigger tool.

| Part | Chapter | What you add | Time |
| --- | --- | --- | --- |
| [1](#part-1-python-git-vs-code-and-the-repo) | 1 | Python, Git, VS Code, the repo, a virtual environment | 30 min |
| [2](#part-2-ollama-and-your-first-local-model) | 2 | Ollama and `qwen3:4b-instruct` | 20 min + download |
| [3](#part-3-the-openai-library-and-your-env-file) | 3 | The `openai` library and your `.env` file | 10 min |
| [4](#part-4-pydantic-and-instructor) | 4 | Pydantic and Instructor | 5 min |
| 5–28 | 5–28 | Coming next in this guide; until then, follow each chapter's Laptop Setup box | |

**How to read the commands.** Lines starting with `#` are comments; don't type them. Where Windows differs, it's shown separately. Windows commands are for **PowerShell**, which is what VS Code's terminal uses on Windows.

---

## Part 1: Python, Git, VS Code and the repo

**You'll finish with:** Python 3.12+, Git and VS Code installed; the book's repo open in VS Code; a virtual environment called `.venv` that VS Code uses automatically; and the setup check printing four `[ OK ]` lines.

### Step 1.1: Install Python 3.12 or newer

**Windows**
1. Go to **python.org/downloads** and download the latest Python 3 installer.
2. Run it. On the **first screen, tick "Add python.exe to PATH"**, then click **Install Now**.
3. Or, in PowerShell: `winget install Python.Python.3.12`

> 📸 *Screenshot to add: the Windows Python installer's first screen, with "Add python.exe to PATH" ticked and circled.*

**macOS**
- Download the installer from **python.org/downloads** and run it, or with Homebrew: `brew install python@3.12`

**Linux (Ubuntu/Debian)**
- `sudo apt update && sudo apt install -y python3 python3-venv python3-pip`

**Check it.** Open a **new** terminal (old ones don't see the new install) and run:

```bash
python --version          # macOS/Linux: python3 --version
```

**You should see** `Python 3.12.x` or newer. On macOS and Linux, use `python3` wherever this guide says `python` if `python` isn't found.

### Step 1.2: Install Git

- **Windows:** download from **git-scm.com** and accept every default, or `winget install Git.Git`
- **macOS:** `xcode-select --install` (Apple's command-line tools include Git), or `brew install git`
- **Linux:** `sudo apt install -y git`

Then tell Git who you are (once per laptop):

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

**Check it:** `git --version` prints `git version 2.x`.

### Step 1.3: Install VS Code and the Python extension

1. Download VS Code from **code.visualstudio.com** and install it.
   - **Windows:** on the *Select Additional Tasks* screen, tick **Add to PATH**.
   - **macOS:** drag VS Code into Applications and open it. Then open the Command Palette (**Cmd+Shift+P**), type `shell command` and choose **Shell Command: Install 'code' command in PATH**.
   - **Linux:** install the `.deb` or `.rpm` package from the download page.
2. In VS Code, open the **Extensions** panel (**Ctrl+Shift+X**, macOS **Cmd+Shift+X**), search for **Python**, and install the one **published by Microsoft**. It brings Pylance and the debugger with it.

> 📸 *Screenshot to add: the Extensions panel with Microsoft's "Python" extension selected and the Install button visible.*

### Step 1.4: Clone the book's repo and open it

1. In VS Code: **Terminal → New Terminal**. A terminal opens at the bottom.
2. Go to the folder where you keep projects (for example `cd ~/projects`, or on Windows `cd $HOME\projects`; create it first if needed), then:
   ```bash
   git clone https://github.com/cloudavishek/ai-agents-zero-to-hero.git
   cd ai-agents-zero-to-hero
   code .
   ```
3. A new VS Code window opens on the repo. If it asks **"Do you trust the authors of the files in this folder?"**, choose **Yes, I trust the authors**.

Prefer clicking? Command Palette (**Ctrl+Shift+P** / **Cmd+Shift+P**) → **Git: Clone** → paste the URL above → pick a folder → **Open**.

**You should see** the Explorer (left side) showing `labs/`, `projects/`, `setup/` and `README.md`.

> 📸 *Screenshot to add: VS Code with the repo open, Explorer showing labs/, projects/, setup/ and README.md.*

### Step 1.5: Create a virtual environment

A virtual environment (`.venv`) is a private box of Python packages for this project, so the book's libraries never clash with anything else on your laptop.

1. Open a terminal in the repo window: **Terminal → New Terminal**. Check that it's in the repo folder (the prompt ends in `ai-agents-zero-to-hero`).
2. Create and activate the environment:

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   **Windows (PowerShell)**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. **You should see** `(.venv)` at the start of your prompt.
   - **Windows:** if you see *"running scripts is disabled on this system"*, run this once, then activate again:
     ```powershell
     Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
     ```
4. Tell VS Code to use it: Command Palette → type `select interpreter` → **Python: Select Interpreter** → choose the entry that shows **`.venv`** (often marked *Recommended*).
5. Close the terminal (trash-can icon) and open a new one. **You should see** `(.venv)` appear by itself: VS Code now activates it for you in every new terminal.
6. Update pip, the package installer:
   ```bash
   python -m pip install --upgrade pip
   ```

> 📸 *Screenshot to add: the Command Palette on "Python: Select Interpreter" with the .venv entry highlighted, and a terminal whose prompt starts with (.venv).*

**Every time you come back to the book:** open the repo folder in VS Code and open a new terminal. If the prompt doesn't show `(.venv)`, activate it again (step 2).

### Step 1.6: Run the setup check

```bash
python labs/ch01-agents-in-one-chapter/check_setup.py
```

**You should see:**

```text
[ OK ] Python 3.12.x (need 3.11 or newer)
[ OK ] Running inside a virtual environment (.venv)
[ OK ] Git installed git version 2.x
[ OK ] VS Code 'code' command on PATH

All good. Yantra is ready for its first shift.
```

Any `[FAIL]` line prints a tip. The table below covers the usual causes.

> 📸 *Screenshot to add: the VS Code terminal with (.venv) in the prompt and the four [ OK ] lines.*

### Step 1.7: Yantra's first shift

```bash
python labs/ch01-agents-in-one-chapter/starter/yantra_loop.py
```

**You should see** five numbered laps, ending with `Yantra: Stopping. Here are my notes.` Now open [the Chapter 1 lab](../labs/ch01-agents-in-one-chapter/README.md).

### If something goes wrong in Part 1

| Problem | Fix |
| --- | --- |
| `python is not recognized` (Windows) | Reinstall Python with **Add python.exe to PATH** ticked, then close and reopen VS Code |
| `python` opens the Microsoft Store (Windows) | Settings → Apps → Advanced app settings → **App execution aliases**: turn off the two Python entries |
| `running scripts is disabled` (Windows) | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| `code: command not found` | macOS: Command Palette → **Shell Command: Install 'code' command in PATH**. Windows: reinstall VS Code with **Add to PATH** ticked. Or open the folder with **File → Open Folder** |
| VS Code uses the wrong Python | Command Palette → **Python: Select Interpreter** → `.venv`, then open a new terminal |
| `python3 -m venv` fails (Ubuntu) | `sudo apt install -y python3-venv`, then try again |
| `git clone` asks for a password | Sign in to GitHub when prompted, or use GitHub Desktop |

---

## Part 2: Ollama and your first local model

**You'll finish with:** Ollama running on your laptop, the `qwen3:4b-instruct` model downloaded (about 2.5 GB), and the Chapter 2 check passing.

**Laptop size:** 8 GB of RAM works; 16 GB is comfortable. You need about 5 GB of free disk.

### Step 2.1: Install Ollama

- **Windows and macOS:** download from **ollama.com/download** and run the installer.
- **Linux:** `curl -fsSL https://ollama.com/install.sh | sh`

### Step 2.2: Make sure it's running

- **Windows:** Ollama starts by itself after installing; its llama icon sits in the system tray (bottom right, near the clock; it may be under the **^** arrow). If it isn't there, open **Ollama** from the Start menu.
- **macOS:** open **Ollama** from Applications once; its icon appears in the menu bar (top right).
- **Linux:** it runs as a background service. If not: `ollama serve` in a separate terminal.

**Check it:** open **http://localhost:11434** in your browser. **You should see** the words **Ollama is running**.

> 📸 *Screenshot to add: the Ollama icon in the Windows tray or macOS menu bar, and the browser showing "Ollama is running".*

### Step 2.3: Download the model and say hello

In VS Code's terminal:

```bash
ollama pull qwen3:4b-instruct
ollama run qwen3:4b-instruct "Say hello to Yantra in five words."
```

**You should see** a download progress bar (a few minutes), then a short greeting. The first answer can take up to a minute while the model loads into memory.

### Step 2.4: Run the Chapter 2 check

From the repo root, with `(.venv)` active:

```bash
python labs/ch02-how-llms-think/check_ollama.py
```

**You should see** three `[ OK ]` lines and `All set for Chapter 2.`

### If something goes wrong in Part 2

| Problem | Fix |
| --- | --- |
| `ollama: command not found` | Close and reopen VS Code (or the terminal) after installing |
| Browser can't open localhost:11434 | Ollama isn't running: open the app, or `ollama serve` |
| Download stalls | Run the same `ollama pull` again; it resumes |
| Answers are very slow, or the laptop freezes | Close other apps. On 8 GB laptops try `llama3.2:3b`, or use a free API from Chapter 3 |

---

## Part 3: The openai library and your .env file

**You'll finish with:** the `openai`, `litellm` and `python-dotenv` packages installed, and a `.env` file telling every lab which model to use.

### Step 3.1: Install the packages

From the repo root, with `(.venv)` active:

```bash
pip install -c constraints.txt openai litellm python-dotenv
```

`-c constraints.txt` keeps you on the library versions the labs were tested with. Every Laptop Setup from now on uses it, always from the repo root.

### Step 3.2: Create your .env file

```bash
cp .env.example .env              # Windows: Copy-Item .env.example .env
```

Open `.env` in VS Code (it's in the Explorer at the repo root). For the local model, the first three settings are already right:

```text
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen3:4b-instruct
```

`.env` is listed in `.gitignore`, so Git never uploads it. Run `git status` to check: `.env` should **not** appear.

> 📸 *Screenshot to add: .env open in VS Code with the three LLM_ lines (any API keys blurred).*

### Step 3.3 (optional): a free API key

If your laptop is slow, or you'd like to compare a bigger model:

1. Sign up at **console.groq.com** and create an API key.
2. In `.env`, put `#` in front of the three Ollama lines, and remove the `#` from the three Groq lines below them. Paste your key after `LLM_API_KEY=` (no quotes, no spaces).
3. **Use fake or public data only** with free APIs. All the book's labs do.

### Step 3.4: Check it

```bash
python labs/ch03-your-free-llm-stack/hello_llm.py
```

**You should see** one sentence from the model and a line like `[qwen3:4b-instruct via http://localhost:11434/v1]  3.2s  tokens in/out: 30/25`.

### If something goes wrong in Part 3

| Problem | Fix |
| --- | --- |
| `No module named 'openai'` | `(.venv)` isn't active; activate it (Step 1.5) and run the `pip install` again |
| `cp` or `Copy-Item` can't find `.env.example` | You're not in the repo root: `cd` back to `ai-agents-zero-to-hero` |
| `Connection refused` | Ollama isn't running (Step 2.2) |
| `401 Unauthorized` | The API key in `.env` is wrong or has quotes or spaces around it |

---

## Part 4: Pydantic and Instructor

From the repo root, with `(.venv)` active:

```bash
pip install -c constraints.txt pydantic instructor
python labs/ch04-prompts-that-return-json/naive_extract.py
```

**You should see** ten lines, one per email (`[ OK ]` or `[BROKEN JSON]`), then a count of invalid replies. Now open [the Chapter 4 lab](../labs/ch04-prompts-that-return-json/README.md).
