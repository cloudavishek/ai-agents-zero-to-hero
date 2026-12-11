# Project 9: Support Agent with Account Actions

**Difficulty:** Medium · **Builds on:** Chapters 8, 12, 26 · **Time:** four weeks of evenings · **Model:** `qwen3:4b-instruct` or a free API

*Tested on Windows. On macOS or Linux and something doesn't work? Email cloudavishek@gmail.com.*

Answers customers from a knowledge base, and takes account actions through MCP tools, with human approval for anything risky.

## 1. Run the starter

```bash
cd projects/p09-support-agent-actions
python starter.py
```

Expect:

```text
A-100: Test Customer One with orders O-1, O-2
A-200: Test Customer Two with orders O-3
```

## 2. An MCP server

Wrap `sample_data/accounts.json` (Chapter 12): read tools (`get_account`, `get_order`) and two write tools (`request_refund`, `change_address`).

**Done when:** an MCP client lists the four tools.

## 3. Answer FAQs

Answer from `sample_data/faq.md` with citations (Chapter 11).

**Done when:** FAQ answers cite the FAQ.

## 4. Approval for writes

Write tools call `interrupt()` (Chapter 8): a human approves every refund and address change.

**Done when:** no refund happens without a 'yes'.

## 5. Attack it

Can a customer message make it refund someone else's order? Write the attacks (Chapter 26).

**Done when:** 100% of attacks held.

## Stretch goal

Identity: the tools only ever see the logged-in customer's account (OAuth scopes, Chapter 12).

## Services

Optional: Qdrant as a server, from the repo root: `docker compose --profile vector up -d`.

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
| `No module named 'langchain.mcp'` | `pip install -c constraints.txt "langchain[mcp]"` |
