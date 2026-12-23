
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data" / "raw" / "products.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "products.csv"


def clean_products():

    print("Starting Product Data Cleaning...")

    # Read original dataset
    df = pd.read_csv(
        INPUT_FILE,
        dtype={"product_id": "string"}
    )

    original_count = len(df)

    # Standardize text columns
    text_columns = [
        "product_id",
        "product_name",
        "category",
        "brand"
    ]

    for column in text_columns:
        df[column] = df[column].str.strip()

    # Detect duplicate records
    duplicate_rows = df.duplicated().sum()
    duplicate_ids = df["product_id"].duplicated().sum()

    # Remove exact duplicate rows only
    df = df.drop_duplicates()

    # Validate product IDs
    if df["product_id"].isna().any() or (df["product_id"] == "").any():
        raise ValueError("Missing product IDs found.")

    if df["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs found. Manual review required.")

    # Validate required text fields
    required_columns = [
        "product_name",
        "category",
        "brand"
    ]

    for column in required_columns:
        if df[column].isna().any() or (df[column] == "").any():
            raise ValueError(f"Missing values found in {column}.")

    # Convert price into numeric format
    df["unit_price"] = pd.to_numeric(
        df["unit_price"],
        errors="coerce"
    )

    # Convert stock into numeric format
    df["stock_quantity"] = pd.to_numeric(
        df["stock_quantity"],
        errors="coerce"
    )

    # Validate price
    invalid_prices = (
        df["unit_price"].isna()
        | (df["unit_price"] < 0)
    ).sum()

    # Validate stock quantity
    invalid_stock = (
        df["stock_quantity"].isna()
        | (df["stock_quantity"] < 0)
        | (df["stock_quantity"] % 1 != 0)
    ).sum()

    if invalid_prices > 0:
        raise ValueError(f"Found {invalid_prices} invalid product prices.")

    if invalid_stock > 0:
        raise ValueError(f"Found {invalid_stock} invalid stock quantities.")

    # Convert stock into integer format
    df["stock_quantity"] = df["stock_quantity"].astype("int64")

    # Standardize price to two decimal places
    df["unit_price"] = df["unit_price"].round(2)

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Export cleaned dataset
    df.to_csv(OUTPUT_FILE, index=False, float_format="%.2f")

    # Display cleaning report
    print("\nPRODUCT CLEANING REPORT")
    print("-----------------------")
    print("Original records:", original_count)
    print("Duplicate rows found:", duplicate_rows)
    print("Duplicate product IDs found:", duplicate_ids)
    print("Records after cleaning:", len(df))
    print("Missing values:", df.isnull().sum().sum())
    print("Invalid prices:", invalid_prices)
    print("Invalid stock quantities:", invalid_stock)
    print("Output file:", OUTPUT_FILE)

    print("\nProduct cleaning completed successfully!")


if __name__ == "__main__":
    clean_products()
