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

## Found a broken lab?

Open an issue or write an email to cloudavishek@gmail.com with the chapter number, your OS, and the full error. Small models and free APIs change often; reports help everyone.

## License

Code: MIT (see `LICENSE`). The book's text is not included in this repository.
