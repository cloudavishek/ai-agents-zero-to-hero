"""Project 1 starter: load the documents and their access rules. Start here, then reuse
labs/ch19-rag-pipelines/solution/refresh_index.py (point DOCS and ACCESS at sample_data)."""
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
acl = yaml.safe_load((HERE / "sample_data" / "acl.yml").read_text())
for doc in sorted((HERE / "sample_data" / "docs").glob("*.md")):
    roles = acl["documents"].get(doc.name, acl["default"])
    print(f"{doc.name:22} readable by {', '.join(roles):12} {len(doc.read_text().split())} words")
print("\nTODO: chunk, embed and index these with roles on every chunk (Chapter 19), then answer with citations.")
