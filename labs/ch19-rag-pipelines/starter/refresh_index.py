"""STARTER. Finish plan() (TODO), then run it like the solution. The index that never goes stale: refresh only what changed, delete what's gone.

    python refresh_index.py                 # first run: embeds everything
    python refresh_index.py                 # second run: nothing to do
    (edit or delete a file in ../docs, then run again)
    python refresh_index.py --ask "What's the on-call allowance?" --role everyone
    python refresh_index.py --ask "What's the on-call allowance?" --role engineering

Ideas in this file:
  STABLE IDS       each chunk's id comes from where it lives, so edits update in place
  CONTENT HASHES   unchanged chunks are skipped: no re-embedding, no cost
  DELETES          chunks whose source vanished are removed from the index
  MODEL VERSION    the embedding model is stored with every chunk; a new model means re-embed all
  ACCESS METADATA  every chunk carries who may read it; search filters on it
"""
import argparse
import hashlib
import re
import sys
import uuid
from pathlib import Path

import yaml
from qdrant_client import QdrantClient
from qdrant_client.models import (Distance, FieldCondition, Filter, MatchAny,
                                  PointStruct, VectorParams)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "solution"))
sys.path.append(str(HERE.parent.parent / "ch11-rag"))
from llm import EMBED_MODEL, embed            # noqa: E402
from rag_store import chunk_file              # noqa: E402  (Chapter 11's chunker)

DOCS = HERE.parent / "docs"
ACCESS = yaml.safe_load((HERE.parent / "access.yml").read_text())
COLLECTION = "handbook_live"
NAMESPACE = uuid.UUID("8f0c5a4e-2b1d-4c7a-9e57-6a1b2c3d4e5f")


def store() -> QdrantClient:
    return QdrantClient(path=str(HERE.parent / ".state" / "qdrant-starter"))


def desired_chunks() -> dict[str, dict]:
    """Every chunk the index SHOULD contain right now, keyed by a stable id."""
    out = {}
    for path in sorted(DOCS.glob("*.md")):
        roles = ACCESS["documents"].get(path.name, ACCESS["default"])
        for c in chunk_file(path):
            pid = str(uuid.uuid5(NAMESPACE, c["id"]))          # same place -> same id, every run
            c.update(roles=roles, embed_model=EMBED_MODEL,
                     content_hash=hashlib.sha256(f"{c['section']}|{c['text']}".encode()).hexdigest()[:16])
            out[pid] = c
    return out


def plan(want: dict, have: dict) -> tuple[list[str], list[str], bool]:
    """Return (ids to embed, ids to delete, did the embedding model change?).

    want: id -> chunk the index SHOULD contain (has "content_hash", "embed_model")
    have: id -> payload the index DOES contain
    """
    # TODO 1: model_changed = True if any stored chunk has a different embed_model
    # TODO 2: to_embed = ids that are new, or whose content_hash changed (all of them if the model changed)
    # TODO 3: to_delete = ids in have but not in want
    raise NotImplementedError("finish plan()")


def refresh() -> None:
    db = store()
    want = desired_chunks()
    if not db.collection_exists(COLLECTION):
        size = len(embed(["probe"])[0])
        db.create_collection(COLLECTION, vectors_config=VectorParams(size=size, distance=Distance.COSINE))
    have = {str(p.id): p.payload for p in db.scroll(COLLECTION, limit=100_000)[0]}

    to_embed, to_delete, model_changed = plan(want, have)
    if to_embed:
        vectors = embed([f"{want[p]['section']}: {want[p]['text']}" for p in to_embed])
        db.upsert(COLLECTION, [PointStruct(id=p, vector=v, payload=want[p]) for p, v in zip(to_embed, vectors)])
    if to_delete:
        db.delete(COLLECTION, points_selector=to_delete)
    unchanged = len(want) - len(to_embed)
    print(f"index: {len(want)} chunks wanted | embedded {len(to_embed)} | deleted {len(to_delete)} | "
          f"unchanged {unchanged}" + (" | NEW EMBEDDING MODEL: re-embedded all" if model_changed else ""))
    db.close()


def ask(question: str, role: str, k: int = 3) -> list[dict]:
    db = store()
    allowed = Filter(must=[FieldCondition(key="roles", match=MatchAny(any=[role, "everyone"]))])
    hits = db.query_points(COLLECTION, query=embed([question])[0], query_filter=allowed, limit=k).points
    db.close()
    return [h.payload for h in hits]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ask")
    ap.add_argument("--role", default="everyone")
    args = ap.parse_args()
    if args.ask:
        for c in ask(args.ask, args.role):
            print(f"[{c['id']}] (readable by {', '.join(c['roles'])}) {c['text'][:90]}")
    else:
        refresh()
