"""Map cleaned website and mobile orders into the unified order format."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
UNIFIED_DIR = BASE_DIR / "data" / "unified"

UNIFIED_COLUMNS = [
    "order_id", "source_order_id", "source_system", "customer_id",
    "product_id", "order_date", "quantity", "unit_price", "order_amount",
    "order_status", "customer_mapping_status", "product_mapping_status",
]
ID_DTYPES = {"customer_id": "string", "product_id": "string"}
CENT = Decimal("0.01")


def _read_csv(path: Path, dtype=None) -> pd.DataFrame:
    """Read a CSV without converting blank strings to the literal 'nan'."""
    return pd.read_csv(path, dtype=dtype, keep_default_na=True)


def load_reference_data(processed_dir: Path = PROCESSED_DIR):
    customers = _read_csv(
        processed_dir / "customers.csv",
        dtype={"customer_id": "string", "mobile_number": "string"},
    )
    products = _read_csv(
        processed_dir / "products.csv", dtype={"product_id": "string"}
    )
    for column in ("customer_id", "mobile_number"):
        customers[column] = customers[column].str.strip()
    products["product_id"] = products["product_id"].str.strip()
    return customers, products


def _clean_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().replace("", pd.NA)


def _decimal_value(value):
    if pd.isna(value):
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def _money(value):
    amount = _decimal_value(value)
    return None if amount is None else amount.quantize(CENT, rounding=ROUND_HALF_UP)


def _standardize_orders(df, customers, products, source_system):
    df = df.copy()
    df["source_system"] = source_system
    df["source_order_id"] = _clean_text(df["source_order_id"])
    df["customer_id"] = _clean_text(df["customer_id"])
    df["product_id"] = _clean_text(df["product_id"])
    df["order_status"] = _clean_text(df["order_status"]).str.upper()
    df["order_id"] = "ORD-" + df["source_order_id"].fillna("")
    df.loc[df["source_order_id"].isna(), "order_id"] = pd.NA

    # Processed cleaning outputs use ISO timestamps for both order sources.
    df["order_date"] = pd.to_datetime(
        df["order_date"], format="%Y-%m-%d %H:%M:%S", errors="coerce"
    )
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = df["unit_price"].map(_money)
    df["order_amount"] = [
        None
        if pd.isna(quantity) or price is None
        else (Decimal(str(quantity)) * price).quantize(CENT, rounding=ROUND_HALF_UP)
        for quantity, price in zip(df["quantity"], df["unit_price"])
    ]

    customer_ids = set(customers["customer_id"].dropna().astype(str).str.strip())
    product_ids = set(products["product_id"].dropna().astype(str).str.strip())
    customer_is_mapped = df["customer_id"].isin(customer_ids)
    df["customer_mapping_status"] = customer_is_mapped.map(
        {True: "MAPPED_CUSTOMER", False: "UNMAPPED_CUSTOMER"}
    )
    df["product_mapping_status"] = df["product_id"].isin(product_ids)

    duplicate_id = df["source_order_id"].notna() & df["source_order_id"].duplicated(keep=False)
    reasons = [[] for _ in range(len(df))]
    checks = [
        (df["source_order_id"].isna(), "missing_source_order_id"),
        (duplicate_id, "duplicate_source_order_id"),
        (df["customer_reference_missing"], "missing_customer_reference"),
        (df["product_id"].isna(), "missing_product_id"),
        (df["order_date"].isna(), "invalid_order_date"),
        (df["quantity"].isna() | (df["quantity"] <= 0) | (df["quantity"] % 1 != 0), "invalid_quantity"),
        (df["unit_price"].isna() | (df["unit_price"].map(lambda x: x is not None and x < 0)), "invalid_unit_price"),
        (df["order_status"].isna(), "missing_order_status"),
    ]
    for mask, reason in checks:
        for index in mask.fillna(False).to_numpy().nonzero()[0]:
            reasons[index].append(reason)
    df["validation_errors"] = [";".join(items) for items in reasons]
    df["is_valid"] = df["validation_errors"].eq("")
    return df


def map_website_orders(orders, customers, products):
    df = orders.copy()
    df["source_order_id"] = _clean_text(df["website_order_id"])
    df["source_customer_reference"] = _clean_text(df["customer_id"])
    df["source_product_reference"] = _clean_text(df["product_id"])
    df["customer_reference_missing"] = df["source_customer_reference"].isna()
    df["customer_id"] = _clean_text(df["customer_id"])
    df["product_id"] = _clean_text(df["product_id"])
    df["order_date"] = df["order_date"]
    df["quantity"] = df["quantity"]
    df["unit_price"] = df["unit_price"]
    df["order_status"] = df["order_status"]
    return _standardize_orders(df, customers, products, "WEBSITE")


def map_mobile_orders(orders, customers, products):
    df = orders.copy()
    df["source_order_id"] = _clean_text(df["mobile_order_id"])
    phone_lookup = customers.dropna(subset=["mobile_number"]).copy()
    phone_lookup["mobile_number"] = _clean_text(phone_lookup["mobile_number"])
    # A non-unique registered number cannot safely identify one customer.
    phone_lookup = phone_lookup[~phone_lookup["mobile_number"].duplicated(keep=False)]
    df["customer_mobile"] = _clean_text(df["customer_mobile"])
    df["source_customer_reference"] = df["customer_mobile"]
    df["source_product_reference"] = _clean_text(df["item_code"])
    df["customer_reference_missing"] = df["customer_mobile"].isna()
    customer_lookup = phone_lookup.set_index("mobile_number")["customer_id"]
    df["customer_id"] = df["customer_mobile"].map(customer_lookup)
    df["product_id"] = (
        _clean_text(df["item_code"])
        .str.replace(r"^ITEM", "PROD", regex=True)
    )
    df["order_date"] = df["purchase_date"]
    df["quantity"] = df["item_quantity"]
    df["unit_price"] = df["selling_price"]
    df["order_status"] = df["status"]
    return _standardize_orders(df, customers, products, "MOBILE")


def integrate(processed_dir: Path = PROCESSED_DIR):
    customers, products = load_reference_data(processed_dir)
    website = _read_csv(
        processed_dir / "website_orders.csv",
        dtype={"website_order_id": "string", **ID_DTYPES},
    )
    mobile = _read_csv(
        processed_dir / "mobile_orders.csv",
        dtype={"mobile_order_id": "string", "customer_mobile": "string", "item_code": "string"},
    )
    website_orders = map_website_orders(website, customers, products)
    mobile_orders = map_mobile_orders(mobile, customers, products)
    all_orders = pd.concat([website_orders, mobile_orders], ignore_index=True)

    # Quarantine invalid product references; preserve all other valid source orders.
    product_invalid = ~all_orders["product_mapping_status"]
    quarantined = all_orders.loc[product_invalid].copy()
    quarantined["rejection_reason"] = (
        "INVALID_PRODUCT_REFERENCE: "
        + quarantined["product_id"].fillna("<MISSING>").astype("string")
    )
    quarantined["validation_status"] = "QUARANTINED"
    quarantine_columns = UNIFIED_COLUMNS + [
        "source_customer_reference", "source_product_reference",
        "rejection_reason", "validation_status",
    ]
    quarantined = quarantined[quarantine_columns].copy()

    accepted_mask = all_orders["is_valid"] & all_orders["product_mapping_status"]
    unified = all_orders.loc[accepted_mask, UNIFIED_COLUMNS].copy()
    unified.loc[
        unified["customer_mapping_status"].eq("UNMAPPED_CUSTOMER"), "customer_id"
    ] = pd.NA
    unified["order_date"] = unified["order_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
    report_columns = UNIFIED_COLUMNS + [
        "source_customer_reference", "source_product_reference", "validation_errors"
    ]
    exceptions = all_orders.loc[~all_orders["is_valid"] & ~product_invalid, report_columns].copy()
    duplicates = all_orders.loc[
        all_orders["validation_errors"].str.contains("duplicate_source_order_id", regex=False)
    , report_columns].copy()
    unmatched_customers = all_orders.loc[
        all_orders["customer_mapping_status"].eq("UNMAPPED_CUSTOMER"), report_columns
    ].copy()
    unmatched_customers["mapping_reason"] = (
        "UNMAPPED_CUSTOMER_REFERENCE: "
        + unmatched_customers["source_customer_reference"].fillna("<MISSING>").astype("string")
    )
    unmatched_customers["validation_status"] = "UNMAPPED_CUSTOMER"
    unmatched_products = quarantined.copy()

    summary = pd.DataFrame([
        ("website_source_rows", len(website_orders)),
        ("mobile_source_rows", len(mobile_orders)),
        ("total_source_rows", len(all_orders)),
        ("accepted_website_orders", int((unified["source_system"] == "WEBSITE").sum())),
        ("accepted_mobile_orders", int((unified["source_system"] == "MOBILE").sum())),
        ("accepted_orders", len(unified)),
        ("successfully_integrated_rows", len(unified)),
        ("fully_mapped_integrated_rows", int((unified["customer_mapping_status"].eq("MAPPED_CUSTOMER") & unified["product_mapping_status"]).sum())),
        ("quarantined_orders", len(quarantined)),
        ("quarantined_website_orders", int((quarantined["source_system"] == "WEBSITE").sum())),
        ("quarantined_mobile_orders", int((quarantined["source_system"] == "MOBILE").sum())),
        ("accepted_orders_with_null_customer_id", int(unified["customer_id"].isna().sum())),
        ("invalid_rows", len(exceptions)),
        ("duplicate_id_rows", len(duplicates)),
        ("unmatched_customer_rows", len(unmatched_customers)),
        ("invalid_product_reference_rows", len(unmatched_products)),
    ], columns=["metric", "value"])
    return unified, quarantined, exceptions, duplicates, unmatched_customers, unmatched_products, summary


def main():
    UNIFIED_DIR.mkdir(parents=True, exist_ok=True)
    outputs = integrate()
    names = [
        "unified_orders.csv", "quarantined_orders.csv", "invalid_order_records.csv",
        "duplicate_order_ids.csv", "unmatched_customer_records.csv",
        "unmatched_product_records.csv", "order_mapping_summary.csv",
    ]
    for frame, name in zip(outputs, names):
        frame.to_csv(UNIFIED_DIR / name, index=False)
    print(outputs[-1].to_string(index=False))


if __name__ == "__main__":
    main()
