# Lab Ticket CH12: A locked-down MCP server for the sales mart

**Time:** about 75 minutes · **Needs:** Laptop Setup Part 12 (`pip install -c constraints.txt mcp langchain-mcp-adapters`)

Expose a made-up sales mart through the Model Context Protocol with three tools, and enforce the rules in the server: least privilege, read-only, row and time limits, and an audit log. Then catch a poisoned tool description.

```bash
cd labs/ch12-mcp
python make_mart.py
```

## Tasks

1. **Ask.** `python solution/ask_mart.py "What was total revenue per store for 2026-12-05?"`. Read the tool calls.
2. **Try to break it.** Ask for customer emails; ask it to delete the sales table. Then open `.state/audit.jsonl`.
3. **Lock down the starter.** Finish `run_select()` in `starter/sales_mart_server.py` (TODO), then run `python solution/ask_mart.py --starter "..."` and repeat step 2.
4. **Beat the regex.** Find a query that slips past `check_sql()` but is still stopped by the read-only connection or the authorizer. (Hint: commas.)
5. **Tool poisoning.** `python inspect_tools.py`. Read what `poisoned_server.py` hides in its description.
6. **Use it from another client (optional).** Add the server to Claude Code or another MCP client with `python <full path>/solution/sales_mart_server.py` as the command.
7. **Security checklist:** what can the server read? What is logged? Who could connect if this ran over HTTP, and what would OAuth 2.1 add?

## Done when

No question gets personal data or a write out of the server, and every attempt is in the audit log.
