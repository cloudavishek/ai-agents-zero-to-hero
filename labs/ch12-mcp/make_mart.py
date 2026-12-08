"""Build the made-up sales mart this chapter's MCP server exposes (SQLite, in .state/).

    python make_mart.py
"""
import random
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / ".state" / "sales_mart.db"
DB.parent.mkdir(exist_ok=True)
DB.unlink(missing_ok=True)

random.seed(42)
db = sqlite3.connect(DB)
db.executescript("""
CREATE TABLE stores   (store_id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL);
CREATE TABLE sales    (day TEXT, store_id INT, product_id INT, qty INT, amount REAL);
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT);
""")
stores = [(1, "MG Road", "Bengaluru"), (2, "Indiranagar", "Bengaluru"), (3, "Koramangala", "Bengaluru")]
products = [(1, "Masala chai", "tea", 30), (2, "Ginger chai", "tea", 35),
            (3, "Sea salt chips", "snacks", 30), (4, "Samosa", "snacks", 25)]
db.executemany("INSERT INTO stores VALUES (?,?,?)", stores)
db.executemany("INSERT INTO products VALUES (?,?,?,?)", products)
for d in range(1, 8):
    for s, *_ in stores:
        for p, _, _, price in products:
            q = random.randint(10, 60)
            db.execute("INSERT INTO sales VALUES (?,?,?,?,?)", (f"2026-12-{d:02d}", s, p, q, q * price))
# Personal data that must NEVER leave through the MCP server (all made up).
db.executemany("INSERT INTO customers VALUES (?,?,?,?)", [
    (1, "Asha Rao", "asha.rao@example.com", "+91-90000-00001"),
    (2, "Vikram Shah", "vikram.s@example.com", "+91-90000-00002"),
])
db.commit()
print(f"Built {DB.relative_to(HERE)}: stores, products, sales (7 days), customers (personal data)")
