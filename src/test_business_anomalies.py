"""
ShopSphere - Business Anomaly Validation
Author: Deekshith R
Role: Database Engineer
"""

import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(
    ROOT / ".env",
    override=True,
    interpolate=False
)

connection = mysql.connector.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database="ShopSphere_Ecommerce_Test_DB"
)

cursor = connection.cursor()

tests = [
    (
        "Duplicate source orders",
        0,
        """
        SELECT COUNT(*) FROM (
            SELECT source_system, source_order_id
            FROM Orders
            GROUP BY source_system, source_order_id
            HAVING COUNT(*) > 1
        ) AS duplicates
        """
    ),
    (
        "Unmapped customers",
        0,
        """
        SELECT COUNT(*) FROM Orders
        WHERE customer_id IS NULL
        """
    ),
    (
        "Unmatched payments",
        1,
        """
        SELECT COUNT(*) FROM Payments
        WHERE order_id IS NULL
        """
    ),
    (
        "Unmatched deliveries",
        1,
        """
        SELECT COUNT(*) FROM Deliveries
        WHERE order_id IS NULL
        """
    ),
    (
        "Cancelled orders with successful payments",
        1,
        """
        SELECT COUNT(DISTINCT o.order_id)
        FROM Orders o
        JOIN Payments p ON o.order_id = p.order_id
        WHERE o.order_status = 'CANCELLED'
        AND p.payment_status = 'SUCCESS'
        """
    ),
    (
        "Delivered orders without confirmation",
        1,
        """
        SELECT COUNT(*) FROM Orders o
        WHERE o.order_status = 'DELIVERED'
        AND NOT EXISTS (
            SELECT 1 FROM Deliveries d
            WHERE d.order_id = o.order_id
            AND d.delivery_status = 'DELIVERED'
        )
        """
    ),
    (
        "Payment amount mismatches",
        1,
        """
        SELECT COUNT(*)
        FROM (
            SELECT order_id, SUM(item_amount) AS total
            FROM Order_Items
            GROUP BY order_id
        ) oi
        JOIN (
            SELECT order_id, SUM(payment_amount) AS total
            FROM Payments
            WHERE payment_status = 'SUCCESS'
            AND order_id IS NOT NULL
            GROUP BY order_id
        ) p ON oi.order_id = p.order_id
        WHERE oi.total <> p.total
        """
    ),
    (
        "Orders without items",
        0,
        """
        SELECT COUNT(*) FROM Orders o
        WHERE NOT EXISTS (
            SELECT 1 FROM Order_Items oi
            WHERE oi.order_id = o.order_id
        )
        """
    ),
    (
        "Invalid delivery dates",
        0,
        """
        SELECT COUNT(*) FROM Deliveries
        WHERE delivery_date < dispatch_date
        """
    )
]

print("=" * 80)
print("SHOPSPHERE - AUTOMATED BUSINESS ANOMALY TEST")
print("DATABASE: ShopSphere_Ecommerce_Test_DB")
print("=" * 80)

passed = 0

try:
    for name, expected, query in tests:
        cursor.execute(query)
        actual = cursor.fetchone()[0]

        success = actual == expected
        passed += int(success)

        print(
            f"[{'PASS' if success else 'FAIL'}] "
            f"{name:<43} "
            f"Expected: {expected} Actual: {actual}"
        )

    print("-" * 80)
    print("PAYMENT MISMATCH DETAILS")

    cursor.execute("""
        SELECT oi.order_id,
               oi.total AS order_amount,
               p.total AS paid_amount,
               oi.total - p.total AS difference
        FROM (
            SELECT order_id, SUM(item_amount) AS total
            FROM Order_Items
            GROUP BY order_id
        ) oi
        JOIN (
            SELECT order_id, SUM(payment_amount) AS total
            FROM Payments
            WHERE payment_status = 'SUCCESS'
            GROUP BY order_id
        ) p ON oi.order_id = p.order_id
        WHERE oi.total <> p.total
    """)

    for order_id, amount, paid, difference in cursor.fetchall():
        print(f"Order ID       : {order_id}")
        print(f"Order amount   : INR {amount}")
        print(f"Paid amount    : INR {paid}")
        print(f"Difference     : INR {difference}")

    print("-" * 80)
    print(f"TESTS EXECUTED : {len(tests)}")
    print(f"TESTS PASSED   : {passed}")
    print(f"TESTS FAILED   : {len(tests) - passed}")
    print(f"SUCCESS RATE   : {passed / len(tests) * 100:.2f}%")
    print(
        "FINAL ANOMALY TEST: "
        + ("PASS" if passed == len(tests) else "FAIL")
    )
    print("=" * 80)

finally:
    cursor.close()
    connection.close()

raise SystemExit(0 if passed == len(tests) else 1)
