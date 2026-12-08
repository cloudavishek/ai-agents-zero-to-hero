"""STARTER. Supplier API -> Parquet lake, one page at a time.

    python ingest.py          # (start ../supplier_api.py in another terminal first)

Writes lake/raw/orders/day=YYYY-MM-DD/*.parquet next to this lab.
"""
import time
from collections.abc import Iterator
from pathlib import Path

import polars as pl
import requests

API = "http://localhost:8765/orders"
LAKE = Path(__file__).resolve().parent.parent / "lake" / "raw" / "orders"


def fetch_pages(since: str = "", until: str = "", page_size: int = 100) -> Iterator[list[dict]]:
    """TODO (Lab CH13, step 2): a generator that yields one page of orders at a time.
    Start at page 1; call requests.get(API, params={...}, timeout=10); yield body["orders"];
    move to body["next_page"] and stop when it is None."""
    raise NotImplementedError("Write fetch_pages() - see the TODO above")


def to_frame(rows: list[dict]) -> pl.DataFrame:
    return (pl.DataFrame(rows)
              .with_columns(pl.col("created_at").str.to_datetime(),
                            pl.col("updated_at").str.to_datetime())
              .with_columns(day=pl.col("created_at").dt.date()))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--page-size", type=int, default=100)
    rows = [order for page in fetch_pages(page_size=ap.parse_args().page_size) for order in page]
    df = to_frame(rows)
    import shutil
    shutil.rmtree(LAKE, ignore_errors=True)                   # rebuild the lake from scratch
    LAKE.mkdir(parents=True, exist_ok=True)
    df.write_parquet(LAKE, partition_by="day")                # one folder per day
    print(f"Wrote {df.height} orders into {len(df['day'].unique())} day partitions under {LAKE}")
