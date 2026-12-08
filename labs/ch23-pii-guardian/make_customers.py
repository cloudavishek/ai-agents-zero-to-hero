"""Make a FAKE customer table for the lab (Faker, seed 2026). No real person is in it.

Some columns are honest about what they hold; some are not (c7 is really an email column,
and notes is free text that sometimes contains a phone number). That's real life.
"""
import random
from pathlib import Path

import duckdb
from faker import Faker

HERE = Path(__file__).resolve().parent
fake = Faker("en_IN")
Faker.seed(2026)
random.seed(2026)

NOTES = ["Prefers less sugar", "Allergic to peanuts", "Regular at the Koramangala stall",
         "Call me on {phone} when the order is ready", "Wants a GST invoice", "Birthday next week",
         "", "", ""]


def phone() -> str:
    return f"+91 {random.choice('6789')}{random.randint(1000, 9999)} {random.randint(10000, 99999)}"


rows = []
for i in range(1, 201):
    p = phone()
    rows.append((f"C{i:04d}", fake.name(), fake.email(), p, fake.city(),
                 random.randint(0, 900), random.choice(NOTES).format(phone=phone()),
                 fake.free_email(), fake.date_between("-3y", "-1d")))

(HERE / ".state").mkdir(exist_ok=True)
con = duckdb.connect(str(HERE / ".state" / "crm.duckdb"))
con.execute("""CREATE OR REPLACE TABLE customers (customer_id VARCHAR, full_name VARCHAR, email VARCHAR,
               mobile VARCHAR, city VARCHAR, loyalty_points INTEGER, notes VARCHAR, c7 VARCHAR, signup_date DATE)""")
con.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
print(f"200 fake customers in {HERE / '.state' / 'crm.duckdb'}")
