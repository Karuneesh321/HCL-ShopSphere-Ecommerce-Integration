from decimal import Decimal

import pandas as pd

from src.integration.order_mapping import integrate, map_mobile_orders, map_website_orders


def reference_data():
    customers = pd.DataFrame({
        "customer_id": pd.Series(["C001", "C002"], dtype="string"),
        "mobile_number": pd.Series(["0012345678", "9876543210"], dtype="string"),
    })
    products = pd.DataFrame({"product_id": pd.Series(["PROD001"], dtype="string")})
    return customers, products


def test_website_mapping_preserves_ids_and_calculates_amount():
    customers, products = reference_data()
    orders = pd.DataFrame({
        "website_order_id": ["WEB0001"], "customer_id": ["C001"],
        "product_id": ["PROD001"], "order_date": ["2026-12-01 10:30:00"],
        "quantity": [3], "unit_price": ["10.25"], "order_status": ["placed"],
    })
    result = map_website_orders(orders, customers, products).iloc[0]
    assert result.order_id == "ORD-WEB0001"
    assert result.source_order_id == "WEB0001"
    assert result.source_system == "WEBSITE"
    assert result.customer_mapping_status and result.product_mapping_status
    assert result.order_amount == Decimal("30.75")


def test_mobile_mapping_uses_registered_phone_and_item_conversion():
    customers, products = reference_data()
    orders = pd.DataFrame({
        "mobile_order_id": ["MOB0001"], "customer_mobile": ["0012345678"],
        "item_code": ["ITEM001"], "purchase_date": ["2026-12-01 10:30:00"],
        "item_quantity": [2], "selling_price": ["4.10"], "status": ["DELIVERED"],
    })
    result = map_mobile_orders(orders, customers, products).iloc[0]
    assert result.customer_id == "C001"
    assert result.product_id == "PROD001"
    assert result.order_id == "ORD-MOB0001"
    assert result.source_order_id == "MOB0001"
    assert result.source_system == "MOBILE"
    assert result.order_amount == Decimal("8.20")


def test_unmatched_mobile_customer_is_not_an_invalid_order():
    customers, products = reference_data()
    orders = pd.DataFrame({
        "mobile_order_id": ["MOB0002"], "customer_mobile": ["0000000000"],
        "item_code": ["ITEM001"], "purchase_date": ["2026-12-01 10:30:00"],
        "item_quantity": [1], "selling_price": ["4.10"], "status": ["PLACED"],
    })
    result = map_mobile_orders(orders, customers, products).iloc[0]
    assert pd.isna(result.customer_id)
    assert not result.customer_mapping_status
    assert result.is_valid
    assert result.validation_errors == ""


def test_invalid_date_quantity_and_duplicate_ids_are_reported():
    customers, products = reference_data()
    orders = pd.DataFrame({
        "website_order_id": ["WEB0001", "WEB0001"],
        "customer_id": ["C001", "UNKNOWN"], "product_id": ["PROD001", "PROD999"],
        "order_date": ["not-a-date", "2026-12-01 10:30:00"],
        "quantity": [0, 1], "unit_price": ["2.00", "3.00"],
        "order_status": ["PLACED", "PLACED"],
    })
    result = map_website_orders(orders, customers, products)
    assert result["validation_errors"].str.contains("invalid_order_date").any()
    assert result["validation_errors"].str.contains("invalid_quantity").any()
    assert result["validation_errors"].str.contains("duplicate_source_order_id").all()
    assert (~result["customer_mapping_status"]).sum() == 1
    assert (~result["product_mapping_status"]).sum() == 1


def test_processed_integration_keeps_traceability_and_reports_unmatched_rows():
    unified, invalid, duplicates, unmatched_customers, unmatched_products, summary = integrate()
    assert len(unified) + len(invalid) == int(summary.loc[summary.metric == "total_source_rows", "value"].iloc[0])
    assert unified["order_id"].is_unique
    assert not unified.duplicated(["source_system", "source_order_id"]).any()
    assert unified["source_order_id"].notna().all()
    assert unified["source_system"].isin(["WEBSITE", "MOBILE"]).all()
    expected = unified["quantity"].map(Decimal) * unified["unit_price"]
    assert (expected == unified["order_amount"]).all()
    assert len(unmatched_customers) > 0
    assert len(unmatched_products) > 0
    assert duplicates.empty
    unresolved_valid_ids = set(
        unmatched_customers.loc[unmatched_customers.validation_errors.eq(""), "order_id"]
    )
    assert unresolved_valid_ids.issubset(set(unified.order_id))
