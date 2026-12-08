"""The handbook's search index: chunking, embeddings, Qdrant and hybrid search.

Used by ingest.py, ask.py and agentic_ask.py. Qdrant runs inside this Python
process by default (files in .state/qdrant), so no Docker is needed. To use a
Qdrant server instead (docker compose --profile vector up), set QDRANT_URL.
"""
import os
import re
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from rank_bm25 import BM25Okapi

from llm import embed

HERE = Path(__file__).resolve().parent
COLLECTION = "handbook"
MAX_CHARS = 600          # a chunk is roughly one short section
OVERLAP = 1              # sentences repeated between neighbouring chunks


def store() -> QdrantClient:
    url = os.getenv("QDRANT_URL")
    return QdrantClient(url=url) if url else QdrantClient(path=str(HERE / ".state" / "qdrant"))


# --- Chunking: split by heading, then by size --------------------------------------
def chunk_file(path: Path) -> list[dict]:
    chunks = []
    for section in re.split(r"\n(?=## )", path.read_text()):
        lines = section.splitlines()
        heading = lines[0].lstrip("# ").strip()
        body = " ".join(line for line in lines[1:] if not line.startswith("# ")).strip()
        if not body:
            continue                                       # the file title on its own
        pieces, current = [], []
        for sentence in re.split(r"(?<=[.!?])\s+", body):
            if current and len(" ".join(current + [sentence])) > MAX_CHARS:
                pieces.append(" ".join(current))
                current = current[-OVERLAP:]               # carry a sentence over for context
            current.append(sentence)
        pieces.append(" ".join(current))
        slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
        for i, text in enumerate(pieces):
            chunks.append({"id": f"{path.stem}#{slug}" + (f"-{i + 1}" if i else ""),
                           "source": path.name, "section": heading, "text": text})
    return chunks


# --- Ingest: embed and store ----------------------------------------------------
def ingest(folder: Path) -> int:
    chunks = [c for p in sorted(folder.glob("*.md")) for c in chunk_file(p)]
    vectors = embed([f"{c['section']}: {c['text']}" for c in chunks])
    db = store()
    if db.collection_exists(COLLECTION):
        db.delete_collection(COLLECTION)                     # rebuild from scratch: simple and safe
    db.create_collection(COLLECTION, vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE))
    db.upsert(COLLECTION, [PointStruct(id=i, vector=v, payload=c) for i, (c, v) in enumerate(zip(chunks, vectors))])
    db.close()
    return len(chunks)


# --- Search: meaning (vectors) + exact words (BM25), fused --------------------------
def search(query: str, k: int = 4) -> list[dict]:
    db = store()
    by_meaning = db.query_points(COLLECTION, query=embed([query])[0], limit=10).points
    everything = db.scroll(COLLECTION, limit=10_000)[0]
    db.close()

    docs = [p.payload for p in everything]
    bm25 = BM25Okapi([re.findall(r"\w+", d["text"].lower()) for d in docs])
    scores = bm25.get_scores(re.findall(r"\w+", query.lower()))
    by_words = [docs[i] for i in sorted(range(len(docs)), key=lambda i: -scores[i])[:10]]

    # Reciprocal Rank Fusion: a chunk ranked high by EITHER method rises to the top.
    fused: dict[str, float] = {}
    payloads = {}
    for ranking in ([p.payload for p in by_meaning], by_words):
        for rank, d in enumerate(ranking):
            fused[d["id"]] = fused.get(d["id"], 0) + 1 / (60 + rank)
            payloads[d["id"]] = d
    return [payloads[i] for i in sorted(fused, key=lambda i: -fused[i])[:k]]


def as_sources(chunks: list[dict]) -> str:
    return "\n\n".join(f"[{c['id']}]\n{c['text']}" for c in chunks)
