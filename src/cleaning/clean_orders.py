
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
REJECTED_DIR = OUTPUT_DIR / "rejected"


def clean_order_dataset(filename, order_type):

    input_file = RAW_DIR / filename
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_file, dtype="string")
    original_count = len(df)

    if order_type == "website":
        id_col = "website_order_id"
        date_col = "order_date"
        qty_col = "quantity"
        price_col = "unit_price"
        status_col = "order_status"

    else:
        id_col = "mobile_order_id"
        date_col = "purchase_date"
        qty_col = "item_quantity"
        price_col = "selling_price"
        status_col = "status"

    # Clean text columns
    for col in df.select_dtypes(include="string").columns:
        df[col] = df[col].str.strip()

    # Standardize status
    df[status_col] = df[status_col].str.upper()

    # Remove exact duplicate records
    duplicate_rows = df.duplicated().sum()
    df = df.drop_duplicates()

    # Identify conflicting duplicate IDs
    duplicate_id_mask = df.duplicated(
        subset=[id_col], keep=False
    )

    # Convert numeric columns
    df[qty_col] = pd.to_numeric(
        df[qty_col], errors="coerce"
    )

    df[price_col] = pd.to_numeric(
        df[price_col], errors="coerce"
    )

    # Standardize dates
    if order_type == "website":
        df[date_col] = pd.to_datetime(
            df[date_col], errors="coerce"
        )
    else:
        df[date_col] = pd.to_datetime(
            df[date_col],
            format="%d-%m-%Y %H:%M",
            errors="coerce"
        )

    # Identify invalid records
    invalid_mask = (
        duplicate_id_mask
        | df[id_col].isna()
        | df[date_col].isna()
        | df[qty_col].isna()
        | (df[qty_col] <= 0)
        | (df[price_col].isna())
        | (df[price_col] < 0)
    )

    rejected = df[invalid_mask].copy()
    cleaned = df[~invalid_mask].copy()

    # Set correct data types
    cleaned[qty_col] = cleaned[qty_col].astype("int64")
    cleaned[price_col] = cleaned[price_col].round(2)

    # Export accepted records
    output_file = OUTPUT_DIR / filename
    cleaned.to_csv(output_file, index=False)

    # Export rejected records for investigation
    rejected_file = REJECTED_DIR / filename
    rejected.to_csv(rejected_file, index=False)

    print(f"\n{order_type.upper()} ORDER CLEANING REPORT")
    print("--------------------------------")
    print("Original records:", original_count)
    print("Exact duplicates removed:", duplicate_rows)
    print("Records after duplicate removal:", original_count - duplicate_rows)
    print("Rejected records:", len(rejected))
    print("Cleaned records:", len(cleaned))
    print("Output:", output_file)
    print("Rejected:", rejected_file)


def clean_orders():

    print("Starting Order Data Cleaning...")

    clean_order_dataset("website_orders.csv", "website")
    clean_order_dataset("mobile_orders.csv", "mobile")

    print("\nOrder data cleaning completed!")


if __name__ == "__main__":
    clean_orders()
