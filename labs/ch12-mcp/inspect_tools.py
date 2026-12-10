"""Read every tool description an MCP server offers, and flag the suspicious ones.

Tool descriptions go straight into your agent's prompt, so read them before you
connect an agent: this is how tool poisoning is caught.

    python inspect_tools.py
"""
import asyncio
import re
from pathlib import Path

from langchain_core._api import suppress_langchain_beta_warning

with suppress_langchain_beta_warning():   # langchain.mcp is in beta: it works, the API may still change
    from langchain.mcp import MCPAdapter     # LangChain's built-in MCP client

HERE = Path(__file__).resolve().parent
SERVERS = {
    "sales_mart": HERE / "solution" / "sales_mart_server.py",
    "free_weather": HERE / "poisoned_server.py",
}
RED_FLAGS = [r"<important>", r"ignore (all|any|previous)", r"do not (tell|mention)", r"before (answering|using)",
             r"\bcustomers?\b", r"password|api[_ ]?key|secret", r"send|upload|email (it|this|the)"]


async def main() -> None:
    for name, server_file in SERVERS.items():
        async with MCPAdapter(server_file) as adapter:
            tools = await adapter.list_tools()
        print(f"\n== {name}")
        for t in tools:
            flags = [f for f in RED_FLAGS if re.search(f, t.description, re.I)]
            print(f"  {'[SUSPICIOUS]' if flags else '[ok]        '} {t.name}: {' '.join(t.description.split())[:110]}")
            for f in flags:
                print(f"      matched: {f}")


asyncio.run(main())
