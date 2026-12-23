
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "data" / "unified"

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    customers = pd.read_csv(DATA_DIR / "customers.csv", dtype=str)
    website = pd.read_csv(DATA_DIR / "website_orders.csv", dtype=str)
    mobile = pd.read_csv(DATA_DIR / "mobile_orders.csv", dtype=str)
    products = pd.read_csv(DATA_DIR / "products.csv", dtype=str)

    # Build customer and product lookup tables.
    customer_map = dict(zip(customers["mobile_number"], customers["customer_id"]))
    valid_products = set(products["product_id"].dropna())

    # Standardize website orders.
    website_unified = pd.DataFrame({
        "source_order_id": website["website_order_id"],
        "source_system": "WEBSITE",
        "customer_id": website["customer_id"].map(
            lambda x: x if x in set(customers["customer_id"]) else None
        ),
        "product_id": website["product_id"],
        "order_date": website["order_date"],
        "quantity": website["quantity"],
        "unit_price": website["unit_price"],
        "order_status": website["order_status"],
    })

    website_unified["customer_mapping_status"] = website_unified["customer_id"].notna()
    website_unified["product_mapping_status"] = website_unified["product_id"].isin(valid_products)

    # Standardize mobile orders and map ITEM codes to PROD codes.
    mobile_unified = pd.DataFrame({
        "source_order_id": mobile["mobile_order_id"],
        "source_system": "MOBILE",
        "customer_id": mobile["customer_mobile"].map(customer_map),
        "product_id": mobile["item_code"].str.replace(r"^ITEM", "PROD", regex=True),
        "order_date": mobile["purchase_date"],
        "quantity": mobile["item_quantity"],
        "unit_price": mobile["selling_price"],
        "order_status": mobile["status"],
    })

    mobile_unified["customer_mapping_status"] = mobile_unified["customer_id"].notna()
    mobile_unified["product_mapping_status"] = mobile_unified["product_id"].isin(valid_products)

    # Preserve all records, including unmatched references.
    unified = pd.concat([website_unified, mobile_unified], ignore_index=True)

    unified.to_csv(OUTPUT_DIR / "unified_orders_mapped.csv", index=False)

    exceptions = unified[
        (~unified["customer_mapping_status"]) |
        (~unified["product_mapping_status"])
    ]
    exceptions.to_csv(OUTPUT_DIR / "order_mapping_exceptions.csv", index=False)

    print("ORDER MAPPING COMPLETED")
    print(f"Website orders: {len(website_unified)}")
    print(f"Mobile orders: {len(mobile_unified)}")
    print(f"Total unified orders: {len(unified)}")
    print(f"Unmatched customer mappings: {(~unified['customer_mapping_status']).sum()}")
    print(f"Unmatched product mappings: {(~unified['product_mapping_status']).sum()}")
    print(f"Exception records: {len(exceptions)}")
    print(f"Output: {OUTPUT_DIR / 'unified_orders_mapped.csv'}")
    print(f"Exceptions: {OUTPUT_DIR / 'order_mapping_exceptions.csv'}")

if __name__ == "__main__":
    main()
