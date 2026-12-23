from decimal import Decimal

import pandas as pd

from src.integration.order_mapping import (
    integrate,
    load_reference_data,
    map_mobile_orders,
    map_website_orders,
)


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
    assert result.customer_mapping_status == "MAPPED_CUSTOMER"
    assert result.product_mapping_status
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
    assert result.customer_mapping_status == "UNMAPPED_CUSTOMER"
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
    assert result["customer_mapping_status"].eq("UNMAPPED_CUSTOMER").sum() == 1
    assert (~result["product_mapping_status"]).sum() == 1


def test_processed_integration_keeps_traceability_and_reports_unmatched_rows():
    unified, quarantined, invalid, duplicates, unmatched_customers, unmatched_products, summary = integrate()
    summary_values = summary.set_index("metric")["value"].to_dict()
    assert len(unified) == 8942
    assert len(quarantined) == 15
    assert len(unified) + len(quarantined) == 8957
    assert len(unified) + len(quarantined) + len(invalid) == int(summary_values["total_source_rows"])
    assert unified["order_id"].is_unique
    assert not unified.duplicated(["source_system", "source_order_id"]).any()
    assert quarantined["order_id"].is_unique
    assert set(unified.order_id).isdisjoint(set(quarantined.order_id))
    assert unified["source_order_id"].notna().all()
    assert unified["source_system"].isin(["WEBSITE", "MOBILE"]).all()
    assert set(unified["customer_mapping_status"]).issubset({"MAPPED_CUSTOMER", "UNMAPPED_CUSTOMER"})
    assert unified.loc[unified.customer_id.notna(), "customer_mapping_status"].eq("MAPPED_CUSTOMER").all()
    assert unified.loc[unified.customer_id.isna(), "customer_mapping_status"].eq("UNMAPPED_CUSTOMER").all()
    customers, products = load_reference_data()
    customer_ids = set(customers.customer_id.dropna())
    product_ids = set(products.product_id.dropna())
    assert set(unified.customer_id.dropna()).issubset(customer_ids)
    assert set(unified.product_id.dropna()).issubset(product_ids)
    expected = unified["quantity"].map(Decimal) * unified["unit_price"]
    assert (expected == unified["order_amount"]).all()
    quarantined_amounts = quarantined["quantity"].map(Decimal) * quarantined["unit_price"]
    assert (quarantined_amounts == quarantined["order_amount"]).all()
    assert len(unmatched_customers) > 0
    cust9999 = unmatched_customers.loc[
        unmatched_customers.source_customer_reference.eq("CUST9999")
    ]
    assert len(cust9999) == 12
    cust9999_accepted = unified.loc[unified.source_order_id.isin(cust9999.source_order_id)]
    assert len(cust9999_accepted) == 12
    assert cust9999_accepted.source_system.eq("WEBSITE").all()
    assert cust9999_accepted.customer_id.isna().all()
    assert unmatched_customers["customer_mapping_status"].eq("UNMAPPED_CUSTOMER").all()
    assert unmatched_customers["validation_status"].eq("UNMAPPED_CUSTOMER").all()
    assert len(unmatched_customers) == 22
    assert unified["customer_id"].isna().sum() == 22
    assert len(unmatched_products) == 15
    assert unmatched_products["rejection_reason"].eq("INVALID_PRODUCT_REFERENCE: PROD999").all()
    assert unmatched_products["validation_status"].eq("QUARANTINED").all()
    assert unmatched_products["source_system"].value_counts().to_dict() == {"WEBSITE": 8, "MOBILE": 7}
    assert len(unmatched_customers.loc[unmatched_customers.source_system.eq("MOBILE")]) == 10
    assert unmatched_products["order_id"].isin(unified["order_id"]).sum() == 0
    assert duplicates.empty
    assert summary_values["accepted_orders_with_null_customer_id"] == 22
