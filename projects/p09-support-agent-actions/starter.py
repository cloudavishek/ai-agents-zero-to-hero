"""Project 9 starter: the data your MCP tools will wrap (Chapter 12)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
accounts = json.loads((HERE / "sample_data" / "accounts.json").read_text())
for a in accounts:
    print(f"{a['account']}: {a['name']} with orders {', '.join(a['orders'])}")
print("TODO: an MCP server with get_order(account, order) and request_refund(...) that needs human approval.")
