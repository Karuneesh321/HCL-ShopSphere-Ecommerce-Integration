"""
ShopSphere Database Testing
Author: Deekshith R
Purpose: Generate isolated synthetic database test fixtures.
"""

import csv
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "tests/fixtures/database"
OUTPUT.mkdir(parents=True, exist_ok=True)


def write_csv(filename, headers, rows):
    path = OUTPUT / filename

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"{filename:<25} {len(rows):>5} records")
    return len(rows)


print("=" * 60)
print("SHOPSPHERE - SYNTHETIC DATABASE TEST DATA")
print("=" * 60)

total = 0

total += write_csv(
    "customers.csv",
    [
        "customer_id", "customer_name", "email",
        "mobile_number", "city", "registration_date"
    ],
    [
        ["TEST-C001", "Test Customer 1", "c1@example.com",
         "9000000001", "Bengaluru", "2026-01-01"],
        ["TEST-C002", "Test Customer 2", "c2@example.com",
         "9000000002", "Mumbai", "2026-01-02"],
        ["TEST-C003", "Test Customer 3", "c3@example.com",
         "9000000003", "Delhi", "2026-01-03"]
    ]
)

total += write_csv(
    "products.csv",
    [
        "product_id", "product_name", "category",
        "brand", "unit_price", "stock_quantity"
    ],
    [
        ["TEST-P001", "Test Laptop", "Electronics",
         "Test Brand", 50000, 20],
        ["TEST-P002", "Test Headphones", "Electronics",
         "Test Brand", 2000, 100],
        ["TEST-P003", "Test Shoes", "Fashion",
         "Test Brand", 1500, 50]
    ]
)

total += write_csv(
    "unified_orders.csv",
    [
        "order_id", "source_order_id", "source_system",
        "customer_id", "product_id", "order_date",
        "quantity", "unit_price", "order_amount",
        "order_status"
    ],
    [
        ["ORD-TEST001", "TEST001", "WEBSITE",
         "TEST-C001", "TEST-P001", "2026-12-01 10:00:00",
         1, 50000, 50000, "DELIVERED"],

        ["ORD-TEST002", "TEST002", "MOBILE",
         "TEST-C002", "TEST-P002", "2026-12-02 11:00:00",
         2, 2000, 4000, "DELIVERED"],

        ["ORD-TEST003", "TEST003", "WEBSITE",
         "TEST-C003", "TEST-P003", "2026-12-03 12:00:00",
         1, 1500, 1500, "CANCELLED"],

        ["ORD-TEST004", "TEST004", "MOBILE",
         "TEST-C001", "TEST-P002", "2026-12-04 13:00:00",
         1, 2000, 2000, "DELIVERED"],

        ["ORD-TEST005", "TEST005", "WEBSITE",
         "TEST-C002", "TEST-P003", "2026-12-05 14:00:00",
         2, 1500, 3000, "PLACED"]
    ]
)

total += write_csv(
    "payments.csv",
    [
        "payment_id", "order_reference", "payment_date",
        "payment_method", "payment_amount", "payment_status"
    ],
    [
        ["TEST-PAY001", "TEST001", "2026-12-01",
         "UPI", 50000, "SUCCESS"],

        ["TEST-PAY002", "TEST002", "2026-12-02",
         "CARD", 3500, "SUCCESS"],

        ["TEST-PAY003", "TEST003", "2026-12-03",
         "UPI", 1500, "SUCCESS"],

        ["TEST-PAY004", "TEST004", "2026-12-04",
         "CARD", 2000, "SUCCESS"],

        ["TEST-PAY005", "UNKNOWN001", "2026-12-05",
         "UPI", 1000, "SUCCESS"]
    ]
)

total += write_csv(
    "deliveries.csv",
    [
        "delivery_id", "order_reference", "courier_partner",
        "dispatch_date", "delivery_date", "delivery_status"
    ],
    [
        ["TEST-DEL001", "TEST001", "Test Courier",
         "2026-12-02", "2026-12-04", "DELIVERED"],

        ["TEST-DEL002", "TEST002", "Test Courier",
         "2026-12-03", "2026-12-05", "DELIVERED"],

        ["TEST-DEL003", "UNKNOWN002", "Test Courier",
         "2026-12-05", "", "DISPATCHED"]
    ]
)

print("-" * 60)
print(f"TOTAL CSV RECORDS: {total}")
print("DATA TYPE: SYNTHETIC TEST FIXTURES")
print("TARGET: ShopSphere_Ecommerce_Test_DB ONLY")
print("GENERATION STATUS: SUCCESS")
print("=" * 60)
