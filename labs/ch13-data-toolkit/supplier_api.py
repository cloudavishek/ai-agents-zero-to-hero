"""A pretend supplier API for Part 3 (made-up data). Paginated, like most real APIs.

    python supplier_api.py                 # serves http://localhost:8765 until Ctrl+C

GET /orders?since=<ISO time>&until=<ISO time>&page=1&page_size=100
    -> {"orders": [...], "page": 1, "next_page": 2 or null}

Orders change after they're created (refunds, corrections), so each order has
an updated_at time. 'until' lets the labs pretend it's a different moment.
"""
import json
import random
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

STORES = ["MG Road", "Indiranagar", "Koramangala"]
PRODUCTS = {"Masala chai": 30, "Ginger chai": 35, "Sea salt chips": 30, "Samosa": 25}


def generate_orders() -> list[dict]:
    rng = random.Random(2026)
    orders, n = [], 0
    for day in range(1, 8):
        for _ in range(rng.randint(150, 220)):
            n += 1
            created = datetime(2026, 12, day, rng.randint(7, 21), rng.randint(0, 59))
            product = rng.choice(list(PRODUCTS))
            qty = rng.randint(1, 4)
            orders.append({"order_id": f"O-{n:05d}", "store": rng.choice(STORES), "product": product,
                           "qty": qty, "amount": float(qty * PRODUCTS[product]), "status": "paid",
                           "created_at": created.isoformat(), "updated_at": created.isoformat()})
    # About 3% get refunded a day or two later: same order_id, new status, later updated_at.
    for o in rng.sample(orders, k=len(orders) // 33):
        later = datetime.fromisoformat(o["created_at"]) + timedelta(days=rng.randint(1, 2))
        o["status"], o["updated_at"] = "refunded", later.isoformat()
    return orders


ORDERS = generate_orders()


def as_of(o: dict, until: str) -> dict | None:
    """The order as it looked at time 'until' (before any later refund)."""
    if not until or o["updated_at"] <= until:
        return o
    if o["created_at"] <= until:
        return {**o, "status": "paid", "updated_at": o["created_at"]}
    return None


def query(since: str = "", until: str = "", page: int = 1, page_size: int = 100) -> dict:
    rows = [r for r in (as_of(o, until) for o in ORDERS) if r and (not since or r["updated_at"] > since)]
    rows.sort(key=lambda o: (o["updated_at"], o["order_id"]))
    chunk = rows[(page - 1) * page_size: page * page_size]
    return {"orders": chunk, "page": page, "next_page": page + 1 if page * page_size < len(rows) else None}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/orders":
            self.send_error(404)
            return
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        body = json.dumps(query(q.get("since", ""), q.get("until", ""), int(q.get("page", 1)),
                                min(int(q.get("page_size", 100)), 500))).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):   # keep the terminal quiet
        pass


if __name__ == "__main__":
    print(f"Supplier API with {len(ORDERS)} orders on http://localhost:8765/orders  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
