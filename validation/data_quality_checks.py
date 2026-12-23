"""Reusable ShopSphere dataset checks and privacy-safe QA report generation.

Author: Karunesh Pandey
Role: Data Integration Engineer | BI & QA Engineer
Project: ShopSphere E-Commerce Data Integration Platform
Organization: HCL Hackathon
Date: 23 December 2026
"""

from __future__ import annotations

import argparse
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
UNIFIED = ROOT / "data" / "unified"
REPORTS = ROOT / "reports" / "qa"
EXPECTED = {
    "customers": 1000,
    "products": 200,
    "website_orders": 4986,
    "mobile_orders": 3971,
    "accepted_orders": 8942,
    "quarantined_orders": 15,
    "source_orders": 8957,
    "unmapped_customers": 22,
}
CENT = Decimal("0.01")


def _read(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Required dataset not found: {path}")
    return pd.read_csv(path, dtype="string", keep_default_na=False)


def _add(checks: list[dict[str, Any]], check_id: str, category: str,
         passed: bool, expected: Any, actual: Any, details: str = "") -> None:
    checks.append({
        "check_id": check_id,
        "category": category,
        "status": "PASS" if passed else "FAIL",
        "expected": expected,
        "actual": actual,
        "details": details,
    })


def _amount_mismatches(frame: pd.DataFrame) -> list[str]:
    bad: list[str] = []
    required = {"order_id", "quantity", "unit_price", "order_amount"}
    if not required.issubset(frame.columns):
        return ["<missing required amount columns>"]
    for row in frame.to_dict("records"):
        order_id = str(row.get("order_id", ""))
        try:
            quantity = Decimal(str(row["quantity"]))
            unit_price = Decimal(str(row["unit_price"]))
            recorded = Decimal(str(row["order_amount"]))
            expected = (quantity * unit_price).quantize(CENT, rounding=ROUND_HALF_UP)
            actual = recorded.quantize(CENT, rounding=ROUND_HALF_UP)
            if not quantity.is_finite() or not unit_price.is_finite() or not recorded.is_finite() or expected != actual:
                bad.append(order_id)
        except (InvalidOperation, ValueError, TypeError):
            bad.append(order_id)
    return bad


def run_quality_checks(root: Path = ROOT) -> dict[str, Any]:
    """Run file-based QA checks and return privacy-safe checks/findings."""
    processed = root / "data" / "processed"
    unified_dir = root / "data" / "unified"
    data = {name: _read(processed / f"{name}.csv") for name in (
        "customers", "products", "website_orders", "mobile_orders", "payments", "deliveries"
    )}
    accepted = _read(unified_dir / "unified_orders.csv")
    quarantined = _read(unified_dir / "quarantined_orders.csv")

    checks: list[dict[str, Any]] = []
    findings: dict[str, list[dict[str, Any]]] = {
        "duplicates": [], "invalid_references": [], "financial_mismatches": [],
        "payment_exceptions": [], "delivery_exceptions": [], "missing_values": [],
    }

    expected_files = {
        "customers": EXPECTED["customers"], "products": EXPECTED["products"],
        "website_orders": EXPECTED["website_orders"], "mobile_orders": EXPECTED["mobile_orders"],
        "accepted_orders": EXPECTED["accepted_orders"], "quarantined_orders": EXPECTED["quarantined_orders"],
    }
    all_frames = {**data, "accepted_orders": accepted, "quarantined_orders": quarantined}
    for name, frame in all_frames.items():
        if name in expected_files:
            _add(checks, f"row_count.{name}", "record_count", len(frame) == expected_files[name], expected_files[name], len(frame))

    specs = {
        "customers": ("customer_id", ["customer_id", "customer_name"]),
        "products": ("product_id", ["product_id", "product_name", "unit_price", "stock_quantity"]),
        "website_orders": ("website_order_id", ["website_order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price", "order_status"]),
        "mobile_orders": ("mobile_order_id", ["mobile_order_id", "customer_mobile", "item_code", "purchase_date", "item_quantity", "selling_price", "status"]),
        "payments": ("payment_id", ["payment_id", "payment_amount", "payment_status"]),
        "deliveries": ("delivery_id", ["delivery_id", "delivery_status"]),
        "accepted_orders": ("order_id", ["order_id", "source_order_id", "source_system", "product_id", "order_date", "quantity", "unit_price", "order_amount", "order_status"]),
        "quarantined_orders": ("order_id", ["order_id", "source_order_id", "source_system", "product_id", "order_date", "quantity", "unit_price", "order_amount", "rejection_reason", "validation_status"]),
    }
    for name, (key, required) in specs.items():
        frame = all_frames[name]
        missing_columns = sorted(set(required) - set(frame.columns))
        _add(checks, f"columns.{name}", "schema", not missing_columns, "required columns present", missing_columns or "all present")
        if missing_columns:
            continue
        blank = frame[required].apply(lambda col: col.str.strip().eq("")).any(axis=1)
        _add(checks, f"required_values.{name}", "missing_values", not bool(blank.any()), 0, int(blank.sum()))
        if blank.any():
            findings["missing_values"].extend({"dataset": name, "row_number": int(idx) + 2} for idx in frame.index[blank])
        dupes = frame.loc[frame[key].duplicated(keep=False), key].tolist()
        _add(checks, f"unique_id.{name}", "duplicates", not dupes, 0, len(dupes))
        findings["duplicates"].extend({"dataset": name, "key_type": key, "record_id": str(value)} for value in sorted(set(dupes)))

    customer_ids = set(data["customers"]["customer_id"].str.strip())
    product_ids = set(data["products"]["product_id"].str.strip())
    bad_products = accepted.loc[~accepted["product_id"].isin(product_ids), ["order_id", "source_system", "product_id"]]
    bad_customers = accepted.loc[accepted["customer_id"].str.strip().ne("") & ~accepted["customer_id"].isin(customer_ids), ["order_id", "source_system", "customer_id"]]
    _add(checks, "references.accepted_products", "referential_integrity", bad_products.empty, 0, len(bad_products))
    _add(checks, "references.accepted_customers", "referential_integrity", bad_customers.empty, 0, len(bad_customers))
    findings["invalid_references"].extend({"reference_type": "product", "order_id": str(r.order_id), "source_system": str(r.source_system), "reference_id": str(r.product_id)} for r in bad_products.itertuples())
    findings["invalid_references"].extend({"reference_type": "customer", "order_id": str(r.order_id), "source_system": str(r.source_system), "reference_id": str(r.customer_id)} for r in bad_customers.itertuples())

    null_customers = accepted["customer_id"].str.strip().eq("")
    status_col = accepted.get("customer_mapping_status", pd.Series([""] * len(accepted), dtype="string"))
    unresolved_ok = bool((status_col[null_customers] == "UNMAPPED_CUSTOMER").all()) and int(null_customers.sum()) == EXPECTED["unmapped_customers"]
    _add(checks, "mapping.unresolved_customers", "mapping", unresolved_ok, EXPECTED["unmapped_customers"], int(null_customers.sum()), "All unresolved IDs must be blank and status UNMAPPED_CUSTOMER.")

    combined = len(accepted) + len(quarantined)
    _add(checks, "reconciliation.accepted_plus_quarantined", "reconciliation", combined == EXPECTED["source_orders"], EXPECTED["source_orders"], combined)
    overlap = set(accepted["order_id"]) & set(quarantined["order_id"])
    _add(checks, "reconciliation.accepted_quarantine_disjoint", "reconciliation", not overlap, 0, len(overlap))
    quarantine_reason = quarantined["rejection_reason"].str.strip().ne("")
    _add(checks, "quarantine.reasons", "quarantine", bool(quarantine_reason.all()), len(quarantined), int(quarantine_reason.sum()))

    # Cross-output canonical/source key uniqueness and link resolution follow the importer:
    # an order_reference resolves only when exactly one canonical order matches either ID.
    source_orders = pd.concat([accepted, quarantined], ignore_index=True)
    _add(checks, "orders.canonical_unique_across_outputs", "duplicates", source_orders["order_id"].is_unique, 0, int(source_orders["order_id"].duplicated().sum()))
    source_key_dupes = source_orders.duplicated(["source_system", "source_order_id"], keep=False)
    _add(checks, "orders.source_key_unique_across_outputs", "duplicates", not bool(source_key_dupes.any()), 0, int(source_key_dupes.sum()))

    input_keys = {
        ("WEBSITE", str(value).strip()) for value in data["website_orders"]["website_order_id"]
    } | {
        ("MOBILE", str(value).strip()) for value in data["mobile_orders"]["mobile_order_id"]
    }
    output_keys = set(zip(source_orders["source_system"].astype(str), source_orders["source_order_id"].astype(str)))
    missing_source = sorted(input_keys - output_keys)
    unexpected_source = sorted(output_keys - input_keys)
    _add(checks, "reconciliation.source_keys", "reconciliation", not missing_source and not unexpected_source,
         {"missing": 0, "unexpected": 0}, {"missing": len(missing_source), "unexpected": len(unexpected_source)})
    findings["invalid_references"].extend(
        {"reference_type": "missing_source_order", "source_system": system, "source_order_id": order_id}
        for system, order_id in missing_source
    )
    findings["invalid_references"].extend(
        {"reference_type": "unexpected_source_order", "source_system": system, "source_order_id": order_id}
        for system, order_id in unexpected_source
    )

    # Validate the actual source mapping contract as well as FK existence:
    # website IDs are direct, mobile ITEMnnn maps to PRODnnn, and mobile
    # customers map only when one unique cleaned-master phone matches exactly.
    accepted_by_key = source_orders.set_index(["source_system", "source_order_id"], drop=False)
    mapping_errors: list[dict[str, str]] = []
    for src in data["website_orders"].itertuples(index=False):
        key = ("WEBSITE", str(src.website_order_id).strip())
        if key not in accepted_by_key.index:
            continue
        actual = accepted_by_key.loc[key]
        if isinstance(actual, pd.DataFrame):
            continue
        expected_product = str(src.product_id).strip()
        if str(actual.product_id).strip() != expected_product:
            mapping_errors.append({"source_system": "WEBSITE", "source_order_id": key[1], "mapping_type": "product"})
        expected_customer = str(src.customer_id).strip()
        if expected_customer not in customer_ids:
            expected_customer = ""
        actual_customer = str(actual.customer_id).strip()
        if actual_customer != expected_customer:
            mapping_errors.append({"source_system": "WEBSITE", "source_order_id": key[1], "mapping_type": "customer"})

    phone_counts = data["customers"].loc[data["customers"]["mobile_number"].str.strip().ne("")].groupby("mobile_number")["customer_id"].nunique()
    unique_phone_to_customer = {
        str(row.mobile_number).strip(): str(row.customer_id).strip()
        for row in data["customers"].itertuples(index=False)
        if str(row.mobile_number).strip() and phone_counts.get(str(row.mobile_number).strip(), 0) == 1
    }
    for src in data["mobile_orders"].itertuples(index=False):
        key = ("MOBILE", str(src.mobile_order_id).strip())
        if key not in accepted_by_key.index:
            continue
        actual = accepted_by_key.loc[key]
        if isinstance(actual, pd.DataFrame):
            continue
        raw_item = str(src.item_code).strip()
        expected_product = raw_item.replace("ITEM", "PROD", 1) if raw_item.startswith("ITEM") else raw_item
        if str(actual.product_id).strip() != expected_product:
            mapping_errors.append({"source_system": "MOBILE", "source_order_id": key[1], "mapping_type": "product"})
        expected_customer = unique_phone_to_customer.get(str(src.customer_mobile).strip(), "")
        actual_customer = str(actual.customer_id).strip()
        if actual_customer != expected_customer:
            mapping_errors.append({"source_system": "MOBILE", "source_order_id": key[1], "mapping_type": "customer"})
    _add(checks, "mapping.source_contract", "mapping", not mapping_errors, 0, len(mapping_errors))
    findings["invalid_references"].extend(mapping_errors)

    quarantine_mapping_errors = quarantined.loc[
        quarantined["product_id"].isin(product_ids)
        | ~quarantined.apply(
            lambda row: str(row["rejection_reason"]).strip()
            == f"INVALID_PRODUCT_REFERENCE: {str(row['product_id']).strip()}", axis=1
        )
    ]
    _add(checks, "quarantine.invalid_product_reason", "quarantine", quarantine_mapping_errors.empty, 0, len(quarantine_mapping_errors))
    references: dict[str, set[str]] = {}
    for row in source_orders[["order_id", "source_order_id"]].itertuples(index=False):
        references.setdefault(str(row.order_id), set()).add(str(row.order_id))
        references.setdefault(str(row.source_order_id), set()).add(str(row.order_id))

    def check_reference_dataset(name: str, id_col: str, category: str) -> None:
        frame = data[name]
        unresolved = []
        for row in frame[[id_col, "order_reference"]].itertuples(index=False):
            matches = references.get(str(row.order_reference).strip(), set())
            if len(matches) != 1:
                unresolved.append({"record_id": str(getattr(row, id_col)), "order_reference": str(row.order_reference), "reason": "NO_MATCH" if not matches else "AMBIGUOUS_MATCH"})
        checks.append({
            "check_id": f"references.{name}_orders",
            "category": "reference_resolution",
            "status": "WARN" if unresolved else "PASS",
            "expected": "resolved or explicitly reported",
            "actual": len(unresolved),
            "details": "Unmatched references are reported as exceptions; their presence is not treated as a business failure.",
        })
        findings[f"{category}_exceptions"].extend(unresolved)

    check_reference_dataset("payments", "payment_id", "payment")
    check_reference_dataset("deliveries", "delivery_id", "delivery")

    for name in ("payments", "deliveries"):
        frame = data[name]
        _add(checks, f"unique_order_reference.{name}", "duplicates", not bool(frame["order_reference"].duplicated(keep=False).any()), 0, int(frame["order_reference"].duplicated(keep=False).sum()))

    for name, frame in (("accepted_orders", accepted), ("quarantined_orders", quarantined)):
        mismatch_ids = _amount_mismatches(frame)
        _add(checks, f"financial.amount.{name}", "financial", not mismatch_ids, 0, len(mismatch_ids), "Decimal comparison rounded to two currency decimals.")
        findings["financial_mismatches"].extend({"dataset": name, "order_id": order_id} for order_id in mismatch_ids)

    # Numeric source checks use the actual source-specific field names.
    for name, qty_col, price_col in (("products", None, "unit_price"), ("website_orders", "quantity", "unit_price"), ("mobile_orders", "item_quantity", "selling_price"), ("payments", None, "payment_amount")):
        frame = data[name]
        bad_qty = [] if qty_col is None else [str(i) for i, v in frame[qty_col].items() if not _decimal_valid(v, positive=True, integral=True)]
        bad_price = [str(i) for i, v in frame[price_col].items() if not _decimal_valid(v, positive=False, integral=False)]
        _add(checks, f"numeric.{name}", "numeric", not bad_qty and not bad_price, 0, len(bad_qty) + len(bad_price), "Invalid quantity/price row count; source values were not changed.")

    failed = sum(check["status"] == "FAIL" for check in checks)
    return {
        "project": "ShopSphere E-Commerce Data Integration Platform",
        "author": "Karunesh Pandey",
        "role": "Data Integration Engineer | BI & QA Engineer",
        "overall_status": "PASS" if failed == 0 else "FAIL",
        "check_count": len(checks),
        "passed_checks": len(checks) - failed,
        "failed_checks": failed,
        "record_counts": {name: len(frame) for name, frame in all_frames.items()},
        "checks": checks,
        "findings": findings,
        "privacy_note": "Customer email addresses and phone numbers are not included in QA reports.",
    }


def _decimal_valid(value: Any, positive: bool, integral: bool) -> bool:
    try:
        amount = Decimal(str(value))
        return amount.is_finite() and (amount > 0 if positive else amount >= 0) and (not integral or amount == amount.to_integral_value())
    except (InvalidOperation, ValueError, TypeError):
        return False


def write_reports(report: dict[str, Any], out_dir: Path = REPORTS) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "validation_summary.json").write_text(json.dumps({k: v for k, v in report.items() if k != "findings"}, indent=2), encoding="utf-8")
    (out_dir / "qa_findings.json").write_text(json.dumps(report["findings"], indent=2), encoding="utf-8")
    pd.DataFrame([check for check in report["checks"] if check["status"] == "FAIL"], columns=["check_id", "category", "status", "expected", "actual", "details"]).to_csv(out_dir / "failed_checks.csv", index=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ShopSphere file-based data quality checks.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--report-dir", type=Path, default=REPORTS)
    args = parser.parse_args()
    result = run_quality_checks(args.root.resolve())
    write_reports(result, args.report_dir.resolve())
    print(json.dumps({k: v for k, v in result.items() if k not in {"checks", "findings"}}, indent=2))
    return 0 if result["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
