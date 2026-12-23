
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
UNIFIED_DIR = BASE_DIR / "data" / "unified"


def load_reference_data():
    customers = pd.read_csv(RAW_DIR / "customers.csv")
    products = pd.read_csv(RAW_DIR / "products.csv")

    customers["mobile_number"] = (
        customers["mobile_number"].astype("string").str.strip()
    )

    return customers, products


def map_website_orders(orders, customers, products):
    df = orders.copy()

    df["source_order_id"] = df["website_order_id"].astype("string").str.strip()
    df["order_id"] = "ORD-" + df["source_order_id"]
    df["source_system"] = "WEBSITE"

    df["customer_id"] = df["customer_id"].astype("string").str.strip()
    df["product_id"] = df["product_id"].astype("string").str.strip()

    return standardize_orders(df, customers, products)


def map_mobile_orders(orders, customers, products):
    df = orders.copy()

    df["source_order_id"] = df["mobile_order_id"].astype("string").str.strip()
    df["order_id"] = "ORD-" + df["source_order_id"]
    df["source_system"] = "MOBILE"

    customer_lookup = customers.set_index(
        customers["mobile_number"]
    )["customer_id"]

    df["customer_mobile"] = (
        df["customer_mobile"].astype("string").str.strip()
    )
    df["customer_id"] = df["customer_mobile"].map(customer_lookup)

    df["product_id"] = (
        df["item_code"].astype("string").str.strip()
        .str.replace(r"^ITEM", "PROD", regex=True)
    )

    df = df.rename(columns={
        "purchase_date": "order_date",
        "item_quantity": "quantity",
        "selling_price": "unit_price",
        "status": "order_status"
    })

    return standardize_orders(df, customers, products)


def standardize_orders(df, customers, products):
    df = df.copy()

    customer_ids = set(customers["customer_id"].astype("string"))
    product_ids = set(products["product_id"].astype("string"))

    df["customer_id"] = df["customer_id"].astype("string").str.strip()
    df["product_id"] = df["product_id"].astype("string").str.strip()

    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce", dayfirst=True)

    df["order_amount"] = df["quantity"] * df["unit_price"]

    df["customer_mapping_status"] = df["customer_id"].isin(customer_ids)
    df["product_mapping_status"] = df["product_id"].isin(product_ids)

    columns = [
        "order_id", "source_order_id", "source_system",
        "customer_id", "product_id", "order_date",
        "quantity", "unit_price", "order_amount", "order_status",
        "customer_mapping_status", "product_mapping_status"
    ]

    return df[columns]


def main():
    UNIFIED_DIR.mkdir(parents=True, exist_ok=True)

    customers, products = load_reference_data()

    website = pd.read_csv(RAW_DIR / "website_orders.csv")
    mobile = pd.read_csv(RAW_DIR / "mobile_orders.csv")

    website_unified = map_website_orders(website, customers, products)
    mobile_unified = map_mobile_orders(mobile, customers, products)

    unified = pd.concat(
        [website_unified, mobile_unified],
        ignore_index=True
    )

    # Remove only completely identical records
    before_deduplication = len(unified)

    unified = unified.drop_duplicates().reset_index(drop=True)

    duplicates_removed = before_deduplication - len(unified)

    print(f"Exact duplicate records removed: {duplicates_removed}")

    unified.to_csv(
        UNIFIED_DIR / "unified_orders.csv",
        index=False
    )

    print("Order integration completed.")
    print(f"Website records: {len(website_unified)}")
    print(f"Mobile records: {len(mobile_unified)}")
    print(f"Unified records: {len(unified)}")


if __name__ == "__main__":
    main()
