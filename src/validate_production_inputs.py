import csv
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal

BASE = Path("data/staging")

SCHEMAS = {
    "customers": (1000, "customer_id",
        "customer_id customer_name email mobile_number city registration_date"),
    "products": (200, "product_id",
        "product_id product_name category brand unit_price stock_quantity"),
    "unified_orders": (8942, "order_id",
        "order_id source_order_id source_system customer_id product_id order_date quantity unit_price order_amount order_status"),
    "payments": (8482, "payment_id",
        "payment_id order_reference payment_date payment_method payment_amount payment_status"),
    "deliveries": (7652, "delivery_id",
        "delivery_id order_reference courier_partner dispatch_date delivery_date delivery_status")
}

data = {}
failures = []

def check(label, actual, expected=0):
    passed = actual == expected
    print(f"{label}: {actual} | {'PASS' if passed else 'FAIL'}")
    if not passed:
        failures.append(label)

print("===== DATASET STRUCTURAL VALIDATION =====")

for name, (expected, key, required) in SCHEMAS.items():
    with (BASE / f"{name}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        columns = set(reader.fieldnames or [])

    missing = set(required.split()) - columns

    print(f"\n--- {name.upper()} ---")
    check("Record count", len(rows), expected)
    check("Missing required columns", len(missing))
    print("Missing columns:", missing)
    print("Additional columns:", columns - set(required.split()))

    if missing:
        continue

    ids = [r[key].strip() for r in rows]
    check("Duplicate primary keys", len(ids) - len(set(ids)))
    check("Blank primary keys", sum(not x for x in ids))
    data[name] = rows

if len(data) != 5:
    raise SystemExit("STOP: Required columns missing")

customers = {r["customer_id"].strip() for r in data["customers"]}
products = {r["product_id"].strip() for r in data["products"]}
orders = data["unified_orders"]

print("\n===== REFERENTIAL VALIDATION =====")

unmapped = sum(not r["customer_id"].strip() for r in orders)
print("Unmapped customer orders (warning):", unmapped)

check("Invalid customer references", sum(
    bool(r["customer_id"].strip())
    and r["customer_id"].strip() not in customers
    for r in orders
))

check("Invalid product references", sum(
    r["product_id"].strip() not in products
    for r in orders
))

source_keys = [
    (r["source_system"], r["source_order_id"])
    for r in orders
]

check("Duplicate source order keys",
      len(source_keys) - len(set(source_keys)))

print("Source distribution:", dict(Counter(
    r["source_system"] for r in orders
)))

print("\n===== FINANCIAL VALIDATION =====")

bad_quantity = bad_price = mismatch = invalid_numeric = 0
total = Decimal("0")

for r in orders:
    try:
        q = int(r["quantity"])
        p = Decimal(r["unit_price"])
        a = Decimal(r["order_amount"])

        if not p.is_finite() or not a.is_finite():
            raise ValueError("Invalid numeric value")

        bad_quantity += q <= 0
        bad_price += p < 0
        mismatch += q * p != a
        total += a
    except (ValueError, ArithmeticError):
        invalid_numeric += 1

check("Invalid quantities", bad_quantity)
check("Negative unit prices", bad_price)
check("Invalid numeric records", invalid_numeric)
check("Order amount mismatches", mismatch)

print(f"Total order value: INR {total:,.2f}")

print("\n===== STATUS VALIDATION =====")

allowed = {
    "unified_orders": (
        "order_status",
        {"PLACED", "CONFIRMED", "SHIPPED",
         "DELIVERED", "CANCELLED", "RETURNED"}
    ),
    "payments": (
        "payment_status",
        {"SUCCESS", "PENDING", "FAILED", "REFUNDED"}
    ),
    "deliveries": (
        "delivery_status",
        {"PENDING", "DISPATCHED", "IN_TRANSIT",
         "DELIVERED", "RETURNED"}
    )
}

for name, (column, valid) in allowed.items():
    counts = Counter(r[column] for r in data[name])
    print(name, dict(counts))
    check(f"Unsupported {column}", sum(
        count for status, count in counts.items()
        if status not in valid
    ))

print("\n===== PAYMENT AND DELIVERY MAPPING =====")

canonical_ids = {r["order_id"].strip() for r in orders}
source_map = defaultdict(set)

for r in orders:
    source_map[r["source_order_id"].strip()].add(
        r["order_id"].strip()
    )

for name in ["payments", "deliveries"]:
    matched = unmatched = ambiguous = 0

    for r in data[name]:
        ref = r["order_reference"].strip()

        if ref in canonical_ids:
            matched += 1
        elif len(source_map.get(ref, set())) == 1:
            matched += 1
        elif len(source_map.get(ref, set())) > 1:
            ambiguous += 1
        else:
            unmatched += 1

    print(f"\n{name.upper()}")
    print("Matched references:", matched)
    print("Unmatched references (warning):", unmatched)
    print("Ambiguous references (warning):", ambiguous)

print("\n===== FINAL VALIDATION SUMMARY =====")
print("Total input records:", sum(map(len, data.values())))
print("Blocking failures:", len(failures))
print("Failed checks:", failures)
print("RESULT:", "PASS" if not failures else "FAIL")

raise SystemExit(1 if failures else 0)
PYcat > src/validate_production_inputs.py <<'PY'
import csv
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal

BASE = Path("data/staging")

SCHEMAS = {
    "customers": (1000, "customer_id",
        "customer_id customer_name email mobile_number city registration_date"),
    "products": (200, "product_id",
        "product_id product_name category brand unit_price stock_quantity"),
    "unified_orders": (8942, "order_id",
        "order_id source_order_id source_system customer_id product_id order_date quantity unit_price order_amount order_status"),
    "payments": (8482, "payment_id",
        "payment_id order_reference payment_date payment_method payment_amount payment_status"),
    "deliveries": (7652, "delivery_id",
        "delivery_id order_reference courier_partner dispatch_date delivery_date delivery_status")
}

data = {}
failures = []

def check(label, actual, expected=0):
    passed = actual == expected
    print(f"{label}: {actual} | {'PASS' if passed else 'FAIL'}")
    if not passed:
        failures.append(label)

print("===== DATASET STRUCTURAL VALIDATION =====")

for name, (expected, key, required) in SCHEMAS.items():
    with (BASE / f"{name}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        columns = set(reader.fieldnames or [])

    missing = set(required.split()) - columns

    print(f"\n--- {name.upper()} ---")
    check("Record count", len(rows), expected)
    check("Missing required columns", len(missing))
    print("Missing columns:", missing)
    print("Additional columns:", columns - set(required.split()))

    if missing:
        continue

    ids = [r[key].strip() for r in rows]
    check("Duplicate primary keys", len(ids) - len(set(ids)))
    check("Blank primary keys", sum(not x for x in ids))
    data[name] = rows

if len(data) != 5:
    raise SystemExit("STOP: Required columns missing")

customers = {r["customer_id"].strip() for r in data["customers"]}
products = {r["product_id"].strip() for r in data["products"]}
orders = data["unified_orders"]

print("\n===== REFERENTIAL VALIDATION =====")

unmapped = sum(not r["customer_id"].strip() for r in orders)
print("Unmapped customer orders (warning):", unmapped)

check("Invalid customer references", sum(
    bool(r["customer_id"].strip())
    and r["customer_id"].strip() not in customers
    for r in orders
))

check("Invalid product references", sum(
    r["product_id"].strip() not in products
    for r in orders
))

source_keys = [
    (r["source_system"], r["source_order_id"])
    for r in orders
]

check("Duplicate source order keys",
      len(source_keys) - len(set(source_keys)))

print("Source distribution:", dict(Counter(
    r["source_system"] for r in orders
)))

print("\n===== FINANCIAL VALIDATION =====")

bad_quantity = bad_price = mismatch = invalid_numeric = 0
total = Decimal("0")

for r in orders:
    try:
        q = int(r["quantity"])
        p = Decimal(r["unit_price"])
        a = Decimal(r["order_amount"])

        if not p.is_finite() or not a.is_finite():
            raise ValueError("Invalid numeric value")

        bad_quantity += q <= 0
        bad_price += p < 0
        mismatch += q * p != a
        total += a
    except (ValueError, ArithmeticError):
        invalid_numeric += 1

check("Invalid quantities", bad_quantity)
check("Negative unit prices", bad_price)
check("Invalid numeric records", invalid_numeric)
check("Order amount mismatches", mismatch)

print(f"Total order value: INR {total:,.2f}")

print("\n===== STATUS VALIDATION =====")

allowed = {
    "unified_orders": (
        "order_status",
        {"PLACED", "CONFIRMED", "SHIPPED",
         "DELIVERED", "CANCELLED", "RETURNED"}
    ),
    "payments": (
        "payment_status",
        {"SUCCESS", "PENDING", "FAILED", "REFUNDED"}
    ),
    "deliveries": (
        "delivery_status",
        {"PENDING", "DISPATCHED", "IN_TRANSIT",
         "DELIVERED", "RETURNED"}
    )
}

for name, (column, valid) in allowed.items():
    counts = Counter(r[column] for r in data[name])
    print(name, dict(counts))
    check(f"Unsupported {column}", sum(
        count for status, count in counts.items()
        if status not in valid
    ))

print("\n===== PAYMENT AND DELIVERY MAPPING =====")

canonical_ids = {r["order_id"].strip() for r in orders}
source_map = defaultdict(set)

for r in orders:
    source_map[r["source_order_id"].strip()].add(
        r["order_id"].strip()
    )

for name in ["payments", "deliveries"]:
    matched = unmatched = ambiguous = 0

    for r in data[name]:
        ref = r["order_reference"].strip()

        if ref in canonical_ids:
            matched += 1
        elif len(source_map.get(ref, set())) == 1:
            matched += 1
        elif len(source_map.get(ref, set())) > 1:
            ambiguous += 1
        else:
            unmatched += 1

    print(f"\n{name.upper()}")
    print("Matched references:", matched)
    print("Unmatched references (warning):", unmatched)
    print("Ambiguous references (warning):", ambiguous)

print("\n===== FINAL VALIDATION SUMMARY =====")
print("Total input records:", sum(map(len, data.values())))
print("Blocking failures:", len(failures))
print("Failed checks:", failures)
print("RESULT:", "PASS" if not failures else "FAIL")

raise SystemExit(1 if failures else 0)
