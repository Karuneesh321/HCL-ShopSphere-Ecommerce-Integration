"""
ShopSphere - Transaction Rollback Test
Author: Deekshith R
Role: Database Engineer
"""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(
    ROOT / ".env",
    override=True,
    interpolate=False
)

TABLES = [
    "Customers", "Products", "Orders",
    "Order_Items", "Payments", "Deliveries"
]

TEST_DB = "ShopSphere_Ecommerce_Test_DB"
SOURCE = ROOT / "tests/fixtures/incremental"


def snapshot():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=TEST_DB
    )

    cursor = connection.cursor()
    records = {}

    try:
        for table in TABLES:
            cursor.execute(f"SELECT * FROM `{table}`")
            records[table] = sorted(
                cursor.fetchall(), key=repr
            )

        return records

    finally:
        cursor.close()
        connection.close()


print("=" * 65)
print("SHOPSPHERE - TRANSACTION ROLLBACK TEST")
print("=" * 65)

before = snapshot()

if sum(map(len, before.values())) != 30:
    raise SystemExit(
        "FAIL: Expected 30 baseline test records"
    )

with tempfile.TemporaryDirectory(
    prefix="shopsphere_rollback_"
) as temp:

    target = Path(temp)

    for file in SOURCE.glob("*.csv"):
        shutil.copy2(file, target / file.name)

    with (target / "customers.csv").open(
        "a", newline="", encoding="utf-8"
    ) as f:
        csv.writer(f).writerow([
            "TEST-ROLLBACK-C001",
            "Rollback Test Customer",
            "rollback@example.com",
            "9000000099",
            "Bengaluru",
            "2026-12-10"
        ])

    with (target / "unified_orders.csv").open(
        "a", newline="", encoding="utf-8"
    ) as f:
        csv.writer(f).writerow([
            "ORD-ROLLBACK001",
            "ROLLBACK001",
            "WEBSITE",
            "TEST-ROLLBACK-C001",
            "INVALID-PRODUCT",
            "2026-12-10 10:00:00",
            1, 1000, 1000, "PLACED"
        ])

    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "src/import_ecommerce_data.py"),
            "--mode", "test",
            "--input-dir", str(target)
        ],
        capture_output=True,
        text=True
    )

    print(result.stdout)
    if result.stderr:
        print(result.stderr)

after = snapshot()

print("-" * 65)
print(f"{'Table':<20}{'Before':>8}{'After':>8}{'Status':>10}")

for table in TABLES:
    status = "PASS" if before[table] == after[table] else "FAIL"

    print(
        f"{table:<20}"
        f"{len(before[table]):>8}"
        f"{len(after[table]):>8}"
        f"{status:>10}"
    )

customer_absent = not any(
    row[0] == "TEST-ROLLBACK-C001"
    for row in after["Customers"]
)

expected_error = (
    result.returncode != 0
    and "Unknown product: INVALID-PRODUCT" in result.stdout
)

checks = {
    "Expected import failure": expected_error,
    "All table contents unchanged": before == after,
    "Temporary customer rolled back": customer_absent
}

print("-" * 65)

for name, passed in checks.items():
    print(f"[{'PASS' if passed else 'FAIL'}] {name}")

passed = all(checks.values())

print("-" * 65)
print(f"TOTAL RECORDS BEFORE: {sum(map(len, before.values()))}")
print(f"TOTAL RECORDS AFTER : {sum(map(len, after.values()))}")
print(f"FINAL ROLLBACK TEST: {'PASS' if passed else 'FAIL'}")
print("=" * 65)

raise SystemExit(0 if passed else 1)
