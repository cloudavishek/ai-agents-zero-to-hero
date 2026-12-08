"""Poke the toolbelt directly, no LLM: see what the model sees when it gets things wrong.

    python try_tools.py
"""
import json

from platform_tools import dispatch, reset_platform, schemas

reset_platform()
yes = lambda name, args: True   # noqa: E731  (approve everything for this demo)

print("The model is shown", len(schemas()), "tools. Here is one, exactly as sent:\n")
print(json.dumps(schemas()[1], indent=2))

calls = [
    ("list_failed_tasks", "{}"),
    ("read_log", '{"task": "load_sales", "tail": 3}'),
    ("read_log", '{"task": "../../.env"}'),                 # path trick: blocked by the allowlist
    ("preview_file", '{"file": "sales_2026_12_06.csv", "rows": 500}'),   # too many rows
    ("restart_server", "{}"),                               # a tool that doesn't exist
    ("rerun_task", '{"task": "load_sales"}'),               # before the fix
    ("add_column_mapping", '{"column": "promo_code"}'),
    ("rerun_task", '{"task": "load_sales"}'),               # after the fix
]
print("\nWhat comes back for good and bad calls:\n")
for name, args in calls:
    print(f"{name}({args})\n  -> {dispatch(name, args, yes)}\n")
