"""
ShopSphere E-Commerce Data Integration
Author: Deekshith R
Role: Database Engineer
Purpose: Automated database integrity validation.
"""

import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parents[1] / ".env",
    override=True,
    interpolate=False
)

TABLES = [
    "Customers",
    "Products",
    "Orders",
    "Order_Items",
    "Payments",
    "Deliveries"
]

CHECKS = {
    "Duplicate source orders": """
        SELECT COUNT(*) FROM (
            SELECT source_system, source_order_id
            FROM Orders
            GROUP BY source_system, source_order_id
            HAVING COUNT(*) > 1
        ) AS duplicates
    """,

    "Invalid customer references": """
        SELECT COUNT(*)
        FROM Orders o
        LEFT JOIN Customers c
        ON o.customer_id = c.customer_id
        WHERE o.customer_id IS NOT NULL
        AND c.customer_id IS NULL
    """,

    "Invalid product references": """
        SELECT COUNT(*)
        FROM Order_Items oi
        LEFT JOIN Products p
        ON oi.product_id = p.product_id
        WHERE p.product_id IS NULL
    """,

    "Orphan order items": """
        SELECT COUNT(*)
        FROM Order_Items oi
        LEFT JOIN Orders o
        ON oi.order_id = o.order_id
        WHERE o.order_id IS NULL
    """,

    "Invalid payment references": """
        SELECT COUNT(*)
        FROM Payments p
        LEFT JOIN Orders o
        ON p.order_id = o.order_id
        WHERE p.order_id IS NOT NULL
        AND o.order_id IS NULL
    """,

    "Invalid delivery references": """
        SELECT COUNT(*)
        FROM Deliveries d
        LEFT JOIN Orders o
        ON d.order_id = o.order_id
        WHERE d.order_id IS NOT NULL
        AND o.order_id IS NULL
    """,

    "Invalid item quantities": """
        SELECT COUNT(*) FROM Order_Items
        WHERE quantity <= 0
    """,

    "Invalid item amounts": """
        SELECT COUNT(*) FROM Order_Items
        WHERE item_amount <> quantity * unit_price
    """
}

AUDIT_CHECKS = {
    "Unmapped customers": """
        SELECT COUNT(*) FROM Orders
        WHERE customer_id IS NULL
    """,

    "Unmatched payments": """
        SELECT COUNT(*) FROM Payments
        WHERE order_id IS NULL
    """,

    "Unmatched deliveries": """
        SELECT COUNT(*) FROM Deliveries
        WHERE order_id IS NULL
    """,

    "Orders without items": """
        SELECT COUNT(*) FROM Orders o
        WHERE NOT EXISTS (
            SELECT 1 FROM Order_Items oi
            WHERE oi.order_id = o.order_id
        )
    """,

    "Cancelled orders with successful payments": """
        SELECT COUNT(DISTINCT o.order_id)
        FROM Orders o
        JOIN Payments p ON o.order_id = p.order_id
        WHERE o.order_status = 'CANCELLED'
        AND p.payment_status = 'SUCCESS'
    """,

    "Delivered orders without delivery confirmation": """
        SELECT COUNT(*) FROM Orders o
        WHERE o.order_status = 'DELIVERED'
        AND NOT EXISTS (
            SELECT 1 FROM Deliveries d
            WHERE d.order_id = o.order_id
            AND d.delivery_status = 'DELIVERED'
        )
    """,

    "Invalid delivery dates": """
        SELECT COUNT(*) FROM Deliveries
        WHERE delivery_date < dispatch_date
    """
}


def main():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    try:
        print("=" * 65)
        print("SHOPSPHERE - DATABASE VALIDATION REPORT")
        print("=" * 65)

        print("\n1. TABLE RECORD COUNTS")
        counts = {}

        for table in TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            counts[table] = cursor.fetchone()[0]
            print(f"{table:<25} {counts[table]:>10,}")

        print(f"{'TOTAL RECORDS':<25} {sum(counts.values()):>10,}")

        print("\n2. STRUCTURAL VALIDATION")

        cursor.execute("""
            SELECT CONSTRAINT_TYPE, COUNT(*)
            FROM information_schema.TABLE_CONSTRAINTS
            WHERE TABLE_SCHEMA = DATABASE()
            GROUP BY CONSTRAINT_TYPE
        """)

        constraints = dict(cursor.fetchall())

        expected = {
            "PRIMARY KEY": 6,
            "FOREIGN KEY": 5,
            "CHECK": 8,
            "UNIQUE": 1
        }

        failures = 0

        for name, target in expected.items():
            actual = constraints.get(name, 0)
            passed = actual == target
            failures += int(not passed)

            print(
                f"{name:<20} Actual: {actual} "
                f"Expected: {target} "
                f"[{'PASS' if passed else 'FAIL'}]"
            )

        cursor.execute("""
            SELECT COUNT(DISTINCT TABLE_NAME, INDEX_NAME)
            FROM information_schema.STATISTICS
            WHERE TABLE_SCHEMA = DATABASE()
            AND LEFT(INDEX_NAME, 4) = 'idx_'
        """)

        indexes = cursor.fetchone()[0]
        failures += int(indexes != 12)

        print(
            f"Custom indexes       Actual: {indexes} "
            f"Expected: 12 "
            f"[{'PASS' if indexes == 12 else 'FAIL'}]"
        )

        print("\n3. DATA INTEGRITY CHECKS")

        for name, query in CHECKS.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]

            if count > 0:
                status = "FAIL"
                failures += 1
            elif sum(counts.values()) == 0:
                status = "NOT TESTED"
            else:
                status = "PASS"

            print(f"[{status}] {name}: {count}")

        print("\n4. BUSINESS RECONCILIATION CHECKS")

        for name, query in AUDIT_CHECKS.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]

            print(f"{name}: {count}")

        print("\n" + "=" * 65)

        if failures:
            print("FINAL STATUS: FAIL")
            return 1

        if not all(counts.values()):
            print("SCHEMA VALIDATION: PASS")
            print("DATA VALIDATION: PENDING - DATASET NOT FULLY LOADED")
        else:
            print("STRUCTURAL AND INTEGRITY CHECKS: PASS")
            print("BUSINESS RECONCILIATION: REVIEW REQUIRED")

        print("=" * 65)
        return 0

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
PYcat > src/validate_database.py <<'PY'
"""
ShopSphere E-Commerce Data Integration
Author: Deekshith R
Role: Database Engineer
Purpose: Automated database integrity validation.
"""

import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parents[1] / ".env",
    override=True,
    interpolate=False
)

TABLES = [
    "Customers",
    "Products",
    "Orders",
    "Order_Items",
    "Payments",
    "Deliveries"
]

CHECKS = {
    "Duplicate source orders": """
        SELECT COUNT(*) FROM (
            SELECT source_system, source_order_id
            FROM Orders
            GROUP BY source_system, source_order_id
            HAVING COUNT(*) > 1
        ) AS duplicates
    """,

    "Invalid customer references": """
        SELECT COUNT(*)
        FROM Orders o
        LEFT JOIN Customers c
        ON o.customer_id = c.customer_id
        WHERE o.customer_id IS NOT NULL
        AND c.customer_id IS NULL
    """,

    "Invalid product references": """
        SELECT COUNT(*)
        FROM Order_Items oi
        LEFT JOIN Products p
        ON oi.product_id = p.product_id
        WHERE p.product_id IS NULL
    """,

    "Orphan order items": """
        SELECT COUNT(*)
        FROM Order_Items oi
        LEFT JOIN Orders o
        ON oi.order_id = o.order_id
        WHERE o.order_id IS NULL
    """,

    "Invalid payment references": """
        SELECT COUNT(*)
        FROM Payments p
        LEFT JOIN Orders o
        ON p.order_id = o.order_id
        WHERE p.order_id IS NOT NULL
        AND o.order_id IS NULL
    """,

    "Invalid delivery references": """
        SELECT COUNT(*)
        FROM Deliveries d
        LEFT JOIN Orders o
        ON d.order_id = o.order_id
        WHERE d.order_id IS NOT NULL
        AND o.order_id IS NULL
    """,

    "Invalid item quantities": """
        SELECT COUNT(*) FROM Order_Items
        WHERE quantity <= 0
    """,

    "Invalid item amounts": """
        SELECT COUNT(*) FROM Order_Items
        WHERE item_amount <> quantity * unit_price
    """
}

AUDIT_CHECKS = {
    "Unmapped customers": """
        SELECT COUNT(*) FROM Orders
        WHERE customer_id IS NULL
    """,

    "Unmatched payments": """
        SELECT COUNT(*) FROM Payments
        WHERE order_id IS NULL
    """,

    "Unmatched deliveries": """
        SELECT COUNT(*) FROM Deliveries
        WHERE order_id IS NULL
    """,

    "Orders without items": """
        SELECT COUNT(*) FROM Orders o
        WHERE NOT EXISTS (
            SELECT 1 FROM Order_Items oi
            WHERE oi.order_id = o.order_id
        )
    """,

    "Cancelled orders with successful payments": """
        SELECT COUNT(DISTINCT o.order_id)
        FROM Orders o
        JOIN Payments p ON o.order_id = p.order_id
        WHERE o.order_status = 'CANCELLED'
        AND p.payment_status = 'SUCCESS'
    """,

    "Delivered orders without delivery confirmation": """
        SELECT COUNT(*) FROM Orders o
        WHERE o.order_status = 'DELIVERED'
        AND NOT EXISTS (
            SELECT 1 FROM Deliveries d
            WHERE d.order_id = o.order_id
            AND d.delivery_status = 'DELIVERED'
        )
    """,

    "Invalid delivery dates": """
        SELECT COUNT(*) FROM Deliveries
        WHERE delivery_date < dispatch_date
    """
}


def main():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    try:
        print("=" * 65)
        print("SHOPSPHERE - DATABASE VALIDATION REPORT")
        print("=" * 65)

        print("\n1. TABLE RECORD COUNTS")
        counts = {}

        for table in TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            counts[table] = cursor.fetchone()[0]
            print(f"{table:<25} {counts[table]:>10,}")

        print(f"{'TOTAL RECORDS':<25} {sum(counts.values()):>10,}")

        print("\n2. STRUCTURAL VALIDATION")

        cursor.execute("""
            SELECT CONSTRAINT_TYPE, COUNT(*)
            FROM information_schema.TABLE_CONSTRAINTS
            WHERE TABLE_SCHEMA = DATABASE()
            GROUP BY CONSTRAINT_TYPE
        """)

        constraints = dict(cursor.fetchall())

        expected = {
            "PRIMARY KEY": 6,
            "FOREIGN KEY": 5,
            "CHECK": 8,
            "UNIQUE": 1
        }

        failures = 0

        for name, target in expected.items():
            actual = constraints.get(name, 0)
            passed = actual == target
            failures += int(not passed)

            print(
                f"{name:<20} Actual: {actual} "
                f"Expected: {target} "
                f"[{'PASS' if passed else 'FAIL'}]"
            )

        cursor.execute("""
            SELECT COUNT(DISTINCT TABLE_NAME, INDEX_NAME)
            FROM information_schema.STATISTICS
            WHERE TABLE_SCHEMA = DATABASE()
            AND LEFT(INDEX_NAME, 4) = 'idx_'
        """)

        indexes = cursor.fetchone()[0]
        failures += int(indexes != 12)

        print(
            f"Custom indexes       Actual: {indexes} "
            f"Expected: 12 "
            f"[{'PASS' if indexes == 12 else 'FAIL'}]"
        )

        print("\n3. DATA INTEGRITY CHECKS")

        for name, query in CHECKS.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]

            if count > 0:
                status = "FAIL"
                failures += 1
            elif sum(counts.values()) == 0:
                status = "NOT TESTED"
            else:
                status = "PASS"

            print(f"[{status}] {name}: {count}")

        print("\n4. BUSINESS RECONCILIATION CHECKS")

        for name, query in AUDIT_CHECKS.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]

            print(f"{name}: {count}")

        print("\n" + "=" * 65)

        if failures:
            print("FINAL STATUS: FAIL")
            return 1

        if not all(counts.values()):
            print("SCHEMA VALIDATION: PASS")
            print("DATA VALIDATION: PENDING - DATASET NOT FULLY LOADED")
        else:
            print("STRUCTURAL AND INTEGRITY CHECKS: PASS")
            print("BUSINESS RECONCILIATION: REVIEW REQUIRED")

        print("=" * 65)
        return 0

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
