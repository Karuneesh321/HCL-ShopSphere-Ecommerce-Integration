"""
ShopSphere E-Commerce Data Integration
Author: Deekshith R
Role: Database Engineer

Features:
- Transactional CSV ingestion
- Source order reference mapping
- Duplicate-safe loading
- Automatic rollback on failure
- Isolated synthetic testing
"""

import argparse
import csv
import os
from pathlib import Path
from decimal import Decimal

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(
    ROOT / ".env",
    override=True,
    interpolate=False
)

TEST_DB = "ShopSphere_Ecommerce_Test_DB"
MAIN_DB = "ShopSphere_Ecommerce_DB"


def read_csv(folder, filename):
    path = folder / filename

    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def nullable(value):
    return value.strip() if value and value.strip() else None


def upsert(cursor, table, columns, rows, keys):
    if not rows:
        return

    names = ", ".join(f"`{c}`" for c in columns)
    placeholders = ", ".join(["%s"] * len(columns))

    updates = ", ".join(
        f"`{c}` = VALUES(`{c}`)"
        for c in columns if c not in keys
    )

    query = f"""
        INSERT INTO `{table}` ({names})
        VALUES ({placeholders})
        ON DUPLICATE KEY UPDATE {updates}
    """

    cursor.executemany(query, rows)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["test", "production"],
        default="test"
    )

    parser.add_argument("--input-dir", type=Path)

    args = parser.parse_args()

    database = TEST_DB if args.mode == "test" else MAIN_DB

    if args.mode == "production" and args.input_dir is None:
        parser.error("Production mode requires --input-dir")

    folder = (
        args.input_dir or ROOT / "tests/fixtures/database"
    ).resolve()

    fixture_folder = (ROOT / "tests/fixtures").resolve()

    if args.mode == "production" and (
        folder == fixture_folder or fixture_folder in folder.parents
    ):
        parser.error("Synthetic fixtures cannot be loaded into production")

    connection = None
    cursor = None
    lock_acquired = False

    try:
        customers = read_csv(folder, "customers.csv")
        products = read_csv(folder, "products.csv")
        orders = read_csv(folder, "unified_orders.csv")
        payments = read_csv(folder, "payments.csv")
        deliveries = read_csv(folder, "deliveries.csv")

        if not all([customers, products, orders, payments, deliveries]):
            raise ValueError("One or more required datasets are empty")

        order_ids = [r["order_id"] for r in orders]

        if len(order_ids) != len(set(order_ids)):
            raise ValueError(
                "Duplicate order IDs or unsupported multi-line orders"
            )

        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=database,
            autocommit=False
        )

        cursor = connection.cursor()

        lock_name = database.lower() + "_import"

        cursor.execute("SELECT GET_LOCK(%s, 10)", (lock_name,))
        lock_acquired = cursor.fetchone()[0] == 1

        if not lock_acquired:
            raise RuntimeError("Another importer is running")

        print("=" * 65)
        print("SHOPSPHERE - AUTOMATED DATABASE IMPORT")
        print("=" * 65)
        print(f"Mode     : {args.mode.upper()}")
        print(f"Database : {database}")
        print(f"Source   : {folder}")
        print("-" * 65)

        # 1. Customers
        columns = [
            "customer_id", "customer_name", "email",
            "mobile_number", "city", "registration_date"
        ]

        upsert(
            cursor, "Customers", columns,
            [tuple(nullable(r[c]) for c in columns)
             for r in customers],
            ["customer_id"]
        )

        print(f"[OK] Customers processed : {len(customers)}")

        # 2. Products
        columns = [
            "product_id", "product_name", "category",
            "brand", "unit_price", "stock_quantity"
        ]

        upsert(
            cursor, "Products", columns,
            [tuple(nullable(r[c]) for c in columns)
             for r in products],
            ["product_id"]
        )

        print(f"[OK] Products processed  : {len(products)}")

        cursor.execute("SELECT customer_id FROM Customers")
        customer_ids = {r[0] for r in cursor.fetchall()}

        cursor.execute("SELECT product_id FROM Products")
        product_ids = {r[0] for r in cursor.fetchall()}

        # 3. Orders
        order_rows = []

        for r in orders:
            customer = nullable(r["customer_id"])

            if customer and customer not in customer_ids:
                raise ValueError(f"Unknown customer: {customer}")

            if r["product_id"] not in product_ids:
                raise ValueError(
                    f"Unknown product: {r['product_id']}"
                )

            quantity = int(r["quantity"])
            price = Decimal(r["unit_price"])
            amount = Decimal(r["order_amount"])

            if quantity <= 0 or price < 0:
                raise ValueError("Invalid quantity or unit price")

            if amount != quantity * price:
                raise ValueError(
                    f"Invalid order amount: {r['order_id']}"
                )

            order_rows.append((
                r["order_id"],
                r["source_order_id"],
                r["source_system"].strip().upper(),
                customer,
                r["order_date"],
                r["order_status"].strip().upper()
            ))

        # Reject conflicting source mappings before upsert.
        cursor.execute("""
            SELECT order_id, source_system, source_order_id
            FROM Orders
        """)

        existing_orders = cursor.fetchall()

        by_id = {
            oid: (source.upper(), ref)
            for oid, source, ref in existing_orders
        }

        by_source = {
            (source.upper(), ref): oid
            for oid, source, ref in existing_orders
        }

        for oid, ref, source, *_ in order_rows:
            if oid in by_id and by_id[oid] != (source, ref):
                raise ValueError(f"Conflicting order ID: {oid}")

            if (source, ref) in by_source and by_source[
                (source, ref)
            ] != oid:
                raise ValueError(f"Conflicting source order: {ref}")

            by_id[oid] = (source, ref)
            by_source[(source, ref)] = oid

        upsert(
            cursor, "Orders",
            [
                "order_id", "source_order_id", "source_system",
                "customer_id", "order_date", "order_status"
            ],
            order_rows,
            ["order_id"]
        )

        print(f"[OK] Orders processed    : {len(orders)}")

        # 4. Order Items
        # Current source contract: one product line per order.
        inserted_items = 0
        updated_items = 0

        for r in orders:
            cursor.execute("""
                SELECT order_item_id
                FROM Order_Items
                WHERE order_id = %s
            """, (r["order_id"],))

            existing = cursor.fetchall()

            if len(existing) > 1:
                raise ValueError(
                    f"Multi-line order requires line ID: {r['order_id']}"
                )

            values = (
                r["product_id"],
                int(r["quantity"]),
                Decimal(r["unit_price"])
            )

            if existing:
                cursor.execute("""
                    UPDATE Order_Items
                    SET product_id = %s,
                        quantity = %s,
                        unit_price = %s
                    WHERE order_item_id = %s
                """, values + (existing[0][0],))

                updated_items += 1

            else:
                cursor.execute("""
                    INSERT INTO Order_Items
                    (product_id, quantity, unit_price, order_id)
                    VALUES (%s, %s, %s, %s)
                """, values + (r["order_id"],))

                inserted_items += 1

        print(f"[OK] Order items inserted : {inserted_items}")
        print(f"[OK] Order items updated  : {updated_items}")

        # 5. Order reference mapping
        cursor.execute("""
            SELECT order_id, source_order_id FROM Orders
        """)

        references = {}

        for order_id, source_order_id in cursor.fetchall():
            for ref in [order_id, source_order_id]:
                references.setdefault(ref, set()).add(order_id)

        def resolve(reference):
            matches = references.get(reference, set())
            return next(iter(matches)) if len(matches) == 1 else None

        # 6. Payments
        payment_rows = []
        unmatched_payments = 0

        for r in payments:
            order_id = resolve(r["order_reference"])

            unmatched_payments += int(order_id is None)

            payment_rows.append((
                r["payment_id"],
                order_id,
                r["order_reference"],
                nullable(r["payment_date"]),
                nullable(r["payment_method"]),
                Decimal(r["payment_amount"]),
                r["payment_status"].strip().upper()
            ))

        upsert(
            cursor, "Payments",
            [
                "payment_id", "order_id", "order_reference",
                "payment_date", "payment_method",
                "payment_amount", "payment_status"
            ],
            payment_rows,
            ["payment_id"]
        )

        print(f"[OK] Payments processed  : {len(payments)}")
        print(f"[INFO] Unmatched payments: {unmatched_payments}")

        # 7. Deliveries
        delivery_rows = []
        unmatched_deliveries = 0

        for r in deliveries:
            order_id = resolve(r["order_reference"])

            unmatched_deliveries += int(order_id is None)

            delivery_rows.append((
                r["delivery_id"],
                order_id,
                r["order_reference"],
                nullable(r["courier_partner"]),
                nullable(r["dispatch_date"]),
                nullable(r["delivery_date"]),
                r["delivery_status"].strip().upper()
            ))

        upsert(
            cursor, "Deliveries",
            [
                "delivery_id", "order_id", "order_reference",
                "courier_partner", "dispatch_date",
                "delivery_date", "delivery_status"
            ],
            delivery_rows,
            ["delivery_id"]
        )

        print(f"[OK] Deliveries processed : {len(deliveries)}")
        print(f"[INFO] Unmatched deliveries: {unmatched_deliveries}")

        # 8. Commit transaction
        connection.commit()

        print("-" * 65)
        print("TRANSACTION STATUS: COMMITTED")
        print("FINAL IMPORT STATUS: SUCCESS")
        print("=" * 65)

        return 0

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print(f"ERROR: {error}")
        print("IMPORT FAILED - UNCOMMITTED CHANGES ROLLED BACK")
        return 1

    finally:
        if cursor is not None:
            if lock_acquired:
                cursor.execute(
                    "SELECT RELEASE_LOCK(%s)",
                    (lock_name,)
                )
                cursor.fetchone()

            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
