"""Build the handbook index: chunk, embed (locally), store in Qdrant.

    python ingest.py
"""
from rag_store import HERE, chunk_file, ingest

for p in sorted((HERE / "handbook").glob("*.md")):
    print(f"{p.name:<26} {len(chunk_file(p))} chunks")
print(f"\nIndexed {ingest(HERE / 'handbook')} chunks into Qdrant.")
example = chunk_file(HERE / "handbook" / "learning-budget.md")[0]
print(f"\nOne chunk, as stored:\n  id: {example['id']}\n  text: {example['text'][:100]}...")
