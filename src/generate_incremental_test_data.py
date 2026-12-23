"""
ShopSphere - Incremental Loading Test
Author: Deekshith R
"""

import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tests/fixtures/database"
TARGET = ROOT / "tests/fixtures/incremental"

TARGET.mkdir(parents=True, exist_ok=True)

for file in SOURCE.glob("*.csv"):
    shutil.copy2(file, TARGET / file.name)


def append_row(filename, row):
    with (TARGET / filename).open(
        "a", newline="", encoding="utf-8"
    ) as f:
        csv.writer(f).writerow(row)


# New customer
append_row("customers.csv", [
    "TEST-C004", "Test Customer 4",
    "c4@example.com", "9000000004",
    "Chennai", "2026-12-06"
])

# New product
append_row("products.csv", [
    "TEST-P004", "Test Smartwatch",
    "Electronics", "Test Brand", 3000, 30
])

# New order
append_row("unified_orders.csv", [
    "ORD-TEST006", "TEST006", "MOBILE",
    "TEST-C004", "TEST-P004",
    "2026-12-06 10:00:00",
    2, 3000, 6000, "DELIVERED"
])

# New payment
append_row("payments.csv", [
    "TEST-PAY006", "TEST006",
    "2026-12-06", "UPI", 6000, "SUCCESS"
])

# New delivery
append_row("deliveries.csv", [
    "TEST-DEL004", "TEST006",
    "Test Courier", "2026-12-07",
    "2026-12-09", "DELIVERED"
])

# Update existing order
path = TARGET / "unified_orders.csv"

with path.open(newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    headers = reader.fieldnames
    rows = list(reader)

for row in rows:
    if row["order_id"] == "ORD-TEST005":
        row["order_status"] = "CONFIRMED"

with path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(rows)

print("=" * 60)
print("SHOPSPHERE - INCREMENTAL TEST DATA")
print("=" * 60)

total = 0

for file in sorted(TARGET.glob("*.csv")):
    with file.open(newline="", encoding="utf-8") as f:
        count = sum(1 for _ in csv.DictReader(f))

    total += count
    print(f"{file.name:<25} {count:>5}")

print("-" * 60)
print(f"TOTAL CSV RECORDS: {total}")
print("NEW CSV RECORDS: 5")
print("EXISTING ORDER STATUS UPDATED: 1")
print("ORIGINAL FIXTURES: PRESERVED")
print("GENERATION STATUS: SUCCESS")
print("=" * 60)
