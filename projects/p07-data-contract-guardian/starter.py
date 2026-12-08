"""Project 7 starter: the contract diff, in code. The LLM only writes the summary."""
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
old = yaml.safe_load((HERE / "sample_data" / "contract_v1.yml").read_text())["columns"]
new = yaml.safe_load((HERE / "sample_data" / "contract_v2.yml").read_text())["columns"]
for col in old.keys() - new.keys():
    print(f"BREAKING  removed column {col}")
for col in new.keys() - old.keys():
    print(f"ok        added column {col}")
for col in old.keys() & new.keys():
    if old[col]["type"] != new[col]["type"]:
        print(f"BREAKING  {col}: {old[col]['type']} -> {new[col]['type']}")
print("TODO: look up who reads each broken column (lineage, Chapter 21) and comment on the pull request.")
