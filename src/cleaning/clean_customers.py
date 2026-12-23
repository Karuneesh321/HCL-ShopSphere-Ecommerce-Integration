
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data" / "raw" / "customers.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "customers.csv"


def clean_customers():

    print("Starting Customer Data Cleaning...")

    # Read original dataset
    df = pd.read_csv(
        INPUT_FILE,
        dtype={
            "customer_id": "string",
            "mobile_number": "string",
            "email": "string"
        }
    )

    original_count = len(df)

    # Remove unnecessary spaces from text columns
    text_columns = [
        "customer_id",
        "customer_name",
        "email",
        "mobile_number",
        "city"
    ]

    for column in text_columns:
        df[column] = df[column].str.strip()

    # Standardize email addresses
    df["email"] = df["email"].str.lower()

    # Convert empty emails into missing values
    df["email"] = df["email"].replace("", pd.NA)

    # Check duplicate records
    duplicate_rows = df.duplicated().sum()
    duplicate_ids = df["customer_id"].duplicated().sum()

    # Remove exact duplicate rows only
    df = df.drop_duplicates()

    # Stop if customer IDs are duplicated
    if df["customer_id"].duplicated().any():
        raise ValueError(
            "Duplicate customer IDs found. Manual review required."
        )

    # Validate email format without deleting invalid records
    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    invalid_emails = (
        df["email"].notna()
        & ~df["email"].str.match(email_pattern, na=False)
    ).sum()

    # Standardize registration dates
    df["registration_date"] = pd.to_datetime(
        df["registration_date"],
        errors="coerce"
    )

    invalid_dates = df["registration_date"].isna().sum()

    # Format dates for MySQL compatibility
    df["registration_date"] = (
        df["registration_date"].dt.strftime("%Y-%m-%d")
    )

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Export cleaned dataset
    df.to_csv(OUTPUT_FILE, index=False)

    # Display cleaning report
    print("\nCUSTOMER CLEANING REPORT")
    print("-----------------------")
    print("Original records:", original_count)
    print("Duplicate rows found:", duplicate_rows)
    print("Duplicate customer IDs found:", duplicate_ids)
    print("Records after cleaning:", len(df))
    print("Missing emails:", df["email"].isna().sum())
    print("Invalid email addresses:", invalid_emails)
    print("Invalid registration dates:", invalid_dates)
    print("Output file:", OUTPUT_FILE)
    print("\nCustomer cleaning completed successfully!")


if __name__ == "__main__":
    clean_customers()
