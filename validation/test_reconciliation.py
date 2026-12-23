"""Automated file-based reconciliation checks for ShopSphere.

Author: Karunesh Pandey
Role: Data Integration Engineer | BI & QA Engineer
Project: ShopSphere E-Commerce Data Integration Platform
Organization: HCL Hackathon
Date: 23 December 2026
"""

import shutil
from pathlib import Path

import pandas as pd

from validation.data_quality_checks import run_quality_checks, write_reports


ROOT = Path(__file__).resolve().parents[1]


def test_current_order_counts_and_source_reconciliation():
    result = run_quality_checks(ROOT)
    assert result["record_counts"]["accepted_orders"] == 8942
    assert result["record_counts"]["quarantined_orders"] == 15
    assert result["record_counts"]["accepted_orders"] + result["record_counts"]["quarantined_orders"] == 8957
    check = {item["check_id"]: item for item in result["checks"]}
    assert check["row_count.website_orders"]["status"] == "PASS"
    assert check["row_count.mobile_orders"]["status"] == "PASS"
    assert check["reconciliation.accepted_plus_quarantined"]["status"] == "PASS"


def test_referential_integrity_and_unmapped_customer_status():
    result = run_quality_checks(ROOT)
    checks = {item["check_id"]: item for item in result["checks"]}
    assert checks["references.accepted_products"]["status"] == "PASS"
    assert checks["references.accepted_customers"]["status"] == "PASS"
    assert checks["mapping.unresolved_customers"]["actual"] == 22
    assert checks["mapping.unresolved_customers"]["status"] == "PASS"


def test_quarantine_is_disjoint_and_has_reasons():
    result = run_quality_checks(ROOT)
    checks = {item["check_id"]: item for item in result["checks"]}
    assert checks["reconciliation.accepted_quarantine_disjoint"]["status"] == "PASS"
    assert checks["quarantine.reasons"]["actual"] == 15
    assert checks["quarantine.reasons"]["status"] == "PASS"


def test_decimal_amounts_are_checked_for_accepted_and_quarantined_rows():
    result = run_quality_checks(ROOT)
    checks = {item["check_id"]: item for item in result["checks"]}
    assert checks["financial.amount.accepted_orders"]["status"] == "PASS"
    assert checks["financial.amount.quarantined_orders"]["status"] == "PASS"


def test_unmatched_payment_and_delivery_references_are_reported_as_warnings():
    result = run_quality_checks(ROOT)
    checks = {item["check_id"]: item for item in result["checks"]}
    assert checks["references.payments_orders"]["status"] in {"PASS", "WARN"}
    assert checks["references.deliveries_orders"]["status"] in {"PASS", "WARN"}
    assert "payment_exceptions" in result["findings"]
    assert "delivery_exceptions" in result["findings"]


def test_amount_mismatch_is_failed_and_reported_without_changing_input(tmp_path):
    copied = tmp_path / "repo"
    for folder in ("data/processed", "data/unified"):
        shutil.copytree(ROOT / folder, copied / folder)
    path = copied / "data/unified/unified_orders.csv"
    frame = pd.read_csv(path, dtype="string", keep_default_na=False)
    original = frame.loc[0, "order_amount"]
    frame.loc[0, "order_amount"] = "0.01"
    frame.to_csv(path, index=False)

    result = run_quality_checks(copied)
    amount_check = next(c for c in result["checks"] if c["check_id"] == "financial.amount.accepted_orders")
    assert amount_check["status"] == "FAIL"
    assert result["findings"]["financial_mismatches"]
    assert frame.loc[0, "order_amount"] != original
    # Only the temporary copy is under test; source repo datasets remain untouched.
    assert pd.read_csv(ROOT / "data/unified/unified_orders.csv").loc[0, "order_amount"] == float(original)


def test_reports_are_machine_readable_and_summary_has_no_contact_columns(tmp_path):
    result = run_quality_checks(ROOT)
    write_reports(result, tmp_path)
    summary = (tmp_path / "validation_summary.json").read_text(encoding="utf-8")
    assert '"overall_status"' in summary
    assert "customer_email" not in summary.lower()
    assert "mobile_number" not in summary.lower()
    assert "customer_mobile" not in summary.lower()
    assert (tmp_path / "failed_checks.csv").is_file()
    assert (tmp_path / "qa_findings.json").is_file()
