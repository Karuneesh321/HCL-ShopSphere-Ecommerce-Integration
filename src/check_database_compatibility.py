import csv
from pathlib import Path
from datetime import datetime
from decimal import Decimal

BASE = Path("data/staging")
failures = []

def read(name):
    with (BASE / f"{name}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))

def check(label, errors):
    print(f"{label}: {errors} | "
          f"{'PASS' if errors == 0 else 'FAIL'}")
    if errors:
        failures.append(label)

def valid_date(value, nullable=True):
    value = value.strip()

    if not value:
        return nullable

    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S"):
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.year >= 1000
        except ValueError:
            pass

    return False

def valid_decimal(value, precision, scale):
    try:
        number = Decimal(value)

        if not number.is_finite() or number < 0:
            return False

        return (
            number < Decimal(10) ** (precision - scale)
            and number == number.quantize(
                Decimal(10) ** -scale
            )
        )
    except (ValueError, ArithmeticError):
        return False

def valid_stock(value):
    try:
        return 0 <= int(value) <= 2147483647
    except ValueError:
        return False

data = {
    name: read(name)
    for name in [
        "customers", "products", "unified_orders",
        "payments", "deliveries"
    ]
}

print("===== DATABASE COMPATIBILITY AUDIT =====")

print("\n===== DATE VALIDATION =====")

date_fields = {
    "customers": [("registration_date", True)],
    "unified_orders": [("order_date", False)],
    "payments": [("payment_date", True)],
    "deliveries": [
        ("dispatch_date", True),
        ("delivery_date", True)
    ]
}

for name, fields in date_fields.items():
    for field, nullable in fields:
        check(f"{name}.{field}", sum(
            not valid_date(r[field], nullable)
            for r in data[name]
        ))

print("\n===== NUMERIC VALIDATION =====")

check("Invalid product prices", sum(
    not valid_decimal(r["unit_price"], 12, 2)
    for r in data["products"]
))

check("Invalid stock quantities", sum(
    not valid_stock(r["stock_quantity"])
    for r in data["products"]
))

check("Invalid payment amounts", sum(
    not valid_decimal(r["payment_amount"], 14, 2)
    for r in data["payments"]
))

check("Invalid order unit prices", sum(
    not valid_decimal(r["unit_price"], 12, 2)
    for r in data["unified_orders"]
))

check("Invalid order amounts", sum(
    not valid_decimal(r["order_amount"], 14, 2)
    for r in data["unified_orders"]
))

print("\n===== FIELD LENGTH VALIDATION =====")

limits = {
    "customers": {
        "customer_id": 20,
        "customer_name": 100,
        "email": 150,
        "mobile_number": 20,
        "city": 100
    },
    "products": {
        "product_id": 20,
        "product_name": 150,
        "category": 100,
        "brand": 100
    },
    "unified_orders": {
        "order_id": 30,
        "source_order_id": 30,
        "source_system": 20,
        "customer_id": 20,
        "product_id": 20,
        "order_status": 30
    },
    "payments": {
        "payment_id": 30,
        "order_reference": 30,
        "payment_method": 30,
        "payment_status": 30
    },
    "deliveries": {
        "delivery_id": 30,
        "order_reference": 30,
        "courier_partner": 100,
        "delivery_status": 30
    }
}

for name, fields in limits.items():
    for field, limit in fields.items():
        check(f"{name}.{field}", sum(
            len(r[field]) > limit
            for r in data[name]
        ))

print("\n===== FINAL SUMMARY =====")
print("Failed compatibility checks:", len(failures))
print("Failed checks:", failures)
print("RESULT:", "PASS" if not failures else "FAIL")

raise SystemExit(1 if failures else 0)
