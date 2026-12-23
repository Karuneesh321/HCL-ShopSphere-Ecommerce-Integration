
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_FILE = BASE_DIR / "data" / "raw" / "payments.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"


def clean_payments():
    print("Starting Payment Data Cleaning...\n")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(
        RAW_FILE,
        dtype={
            "payment_id": "string",
            "order_reference": "string",
            "payment_date": "string"
        }
    )

    original_count = len(df)

    # Remove extra whitespace from text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    # Standardize text values
    df["payment_method"] = df["payment_method"].str.upper()
    df["payment_status"] = df["payment_status"].str.upper()

    # Convert date and amount
    df["payment_date"] = pd.to_datetime(
        df["payment_date"], errors="coerce"
    )

    df["payment_amount"] = pd.to_numeric(
        df["payment_amount"], errors="coerce"
    )

    # Validate required fields and identifiers
    required_columns = [
        "payment_id", "order_reference", "payment_date",
        "payment_method", "payment_amount", "payment_status"
    ]

    invalid = df[required_columns].isna().any(axis=1)

    for col in ["payment_id", "order_reference",
                "payment_method", "payment_status"]:
        invalid |= df[col].eq("")

    # Validate unique payment IDs and order references
    invalid |= df["payment_id"].duplicated(keep=False)
    invalid |= df["order_reference"].duplicated(keep=False)

    # Validate payment amounts
    invalid |= df["payment_amount"] <= 0

    # Validate payment methods and statuses
    valid_methods = {
        "COD", "WALLET", "NET BANKING",
        "CREDIT CARD", "DEBIT CARD", "UPI"
    }

    valid_statuses = {
        "SUCCESS", "PENDING", "FAILED", "REFUNDED"
    }

    invalid |= ~df["payment_method"].isin(valid_methods)
    invalid |= ~df["payment_status"].isin(valid_statuses)

    rejected = df[invalid].copy()
    cleaned = df[~invalid].copy()

    # Format dates and amounts
    cleaned["payment_date"] = cleaned["payment_date"].dt.strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    cleaned["payment_amount"] = cleaned["payment_amount"].round(2)

    # Save output files
    cleaned.to_csv(OUTPUT_DIR / "payments.csv", index=False)

    rejected_dir = OUTPUT_DIR / "rejected"
    rejected_dir.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(rejected_dir / "payments.csv", index=False)

    print("PAYMENT CLEANING REPORT")
    print("-" * 35)
    print("Original records:", original_count)
    print("Rejected records:", len(rejected))
    print("Cleaned records:", len(cleaned))
    print("Output:", OUTPUT_DIR / "payments.csv")
    print("Rejected:", rejected_dir / "payments.csv")


if __name__ == "__main__":
    clean_payments()
