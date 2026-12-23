
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_FILE = BASE_DIR / "data" / "raw" / "deliveries.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"


def clean_deliveries():
    print("Starting Delivery Data Cleaning...\n")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(
        RAW_FILE,
        dtype={
            "delivery_id": "string",
            "order_reference": "string"
        }
    )

    original_count = len(df)

    # Remove extra whitespace
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    # Standardize text values
    df["courier_partner"] = df["courier_partner"].str.upper()
    df["delivery_status"] = df["delivery_status"].str.upper()

    # Convert dates
    df["dispatch_date"] = pd.to_datetime(
        df["dispatch_date"], errors="coerce"
    )

    df["delivery_date"] = pd.to_datetime(
        df["delivery_date"], errors="coerce"
    )

    # Identify invalid records
    required_columns = [
        "delivery_id",
        "order_reference",
        "courier_partner",
        "dispatch_date",
        "delivery_status"
    ]

    invalid = df[required_columns].isna().any(axis=1)

    for col in ["delivery_id", "order_reference",
                "courier_partner", "delivery_status"]:
        invalid |= df[col].eq("")

    # Check unique identifiers
    invalid |= df["delivery_id"].duplicated(keep=False)
    invalid |= df["order_reference"].duplicated(keep=False)

    # Allowed delivery statuses and courier partners
    valid_statuses = {
        "DELIVERED", "IN_TRANSIT",
        "DISPATCHED", "PENDING", "RETURNED"
    }

    valid_couriers = {
        "DELHIVERY", "ECOM EXPRESS",
        "BLUE DART", "INDIA POST", "DTDC"
    }

    invalid |= ~df["delivery_status"].isin(valid_statuses)
    invalid |= ~df["courier_partner"].isin(valid_couriers)

    # Completed deliveries must have a delivery date
    completed = df["delivery_status"].isin(["DELIVERED", "RETURNED"])
    invalid |= completed & df["delivery_date"].isna()

    # Delivery date cannot be earlier than dispatch date
    invalid |= (
        df["delivery_date"].notna()
        & (df["delivery_date"] < df["dispatch_date"])
    )

    # Preserve missing delivery dates for ongoing deliveries
    rejected = df[invalid].copy()
    cleaned = df[~invalid].copy()

    # Format dates
    cleaned["dispatch_date"] = cleaned["dispatch_date"].dt.strftime(
        "%Y-%m-%d"
    )
    cleaned["delivery_date"] = cleaned["delivery_date"].dt.strftime(
        "%Y-%m-%d"
    )

    # Save cleaned dataset
    cleaned.to_csv(OUTPUT_DIR / "deliveries.csv", index=False)

    rejected_dir = OUTPUT_DIR / "rejected"
    rejected_dir.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(rejected_dir / "deliveries.csv", index=False)

    print("DELIVERY CLEANING REPORT")
    print("-" * 35)
    print("Original records:", original_count)
    print("Rejected records:", len(rejected))
    print("Cleaned records:", len(cleaned))
    print("Output:", OUTPUT_DIR / "deliveries.csv")
    print("Rejected:", rejected_dir / "deliveries.csv")


if __name__ == "__main__":
    clean_deliveries()
