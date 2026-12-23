"""
ShopSphere E-Commerce Data Integration
Author: Deekshith R
Role: Database Engineer
Purpose: Verify Python-to-MySQL connectivity.
"""

import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True, interpolate=False)

connection = None
cursor = None

try:
    print("=" * 60)
    print("SHOPSPHERE - DATABASE CONNECTION TEST")
    print("=" * 60)

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    cursor.execute("SELECT VERSION(), DATABASE()")
    version, database = cursor.fetchone()

    print(f"MySQL Version : {version}")
    print(f"Database      : {database}")
    print("Connection    : SUCCESS")

    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]

    print(f"\nTotal Tables  : {len(tables)}")

    for table in tables:
        print(f"  [PASS] {table}")

    expected = {
        "customers", "products", "orders",
        "order_items", "payments", "deliveries"
    }

    if not expected.issubset({t.lower() for t in tables}):
        raise RuntimeError("Required database tables are missing.")

    print("\nFINAL STATUS: PASS")
    print("=" * 60)

except (mysql.connector.Error, RuntimeError) as error:
    print(f"ERROR: {error}")
    print("FINAL STATUS: FAIL")
    raise SystemExit(1)

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None and connection.is_connected():
        connection.close()
        print("Database connection closed safely.")
