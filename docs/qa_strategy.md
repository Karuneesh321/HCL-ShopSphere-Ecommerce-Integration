# ShopSphere QA and Data Quality Strategy

**Author:** Karunesh Pandey
**Role:** Data Integration Engineer | BI & QA Engineer
**Project:** ShopSphere E-Commerce Data Integration Platform
**Organization:** HCL Hackathon
**Date:** 23 December 2026

## Scope

This strategy validates the six accepted processed source datasets and the current accepted/quarantined integration outputs. It is file-based and does not connect to MySQL. Database validation remains in the database team's SQL and test tooling.

## Run checks

From the repository root:

```powershell
python -m validation.data_quality_checks
python -m pytest -q validation/test_reconciliation.py validation/test_order_mapping.py tests/test_data_cleaning.py
```

The validation command writes the following machine-readable files under `reports/qa/`:

- `validation_summary.json`: overall status, checks, and row counts; contains no customer email or phone values.
- `failed_checks.csv`: failed check metadata.
- `qa_findings.json`: duplicate IDs, invalid references, financial mismatch order IDs, and unmatched payment/delivery references.

Unmatched payment and delivery references are warnings and are reported. The QA tool does not interpret an absent payment or delivery as a business failure. It follows the importer resolution rule: an `order_reference` must resolve to exactly one canonical `order_id` or `source_order_id` across accepted and quarantined orders.

## Validation coverage

- Master and transaction row counts, required columns/values, duplicate keys, and numeric quantity/price constraints.
- Accepted and quarantined order counts, canonical/source-key uniqueness, and output disjointness.
- Accepted product and non-null customer references against the processed masters.
- The 22 unresolved accepted customer mappings, retained as blank `customer_id` with `UNMAPPED_CUSTOMER` status.
- Quarantine rejection reason presence and accepted/quarantine source-count reconciliation.
- `order_amount` against `quantity × unit_price` using `Decimal`, compared at two decimal places for both accepted and quarantined orders.
- Payment and delivery identifier checks, duplicate order references, and importer-compatible reference-resolution exceptions.

The check reports mismatches. It never edits source CSV values or repairs mappings.

## Interpretation

`PASS` means the check met its declared file/schema expectation. `FAIL` means a data or reconciliation condition requires investigation. `WARN` means unresolved payment or delivery references were reported but are not classified as a failure without a business rule. A zero payment/delivery count is not inferred from missing rows.

The expected counts are the current repository baseline: 1,000 customers, 200 products, 4,986 website orders, 3,971 mobile orders, 8,942 accepted unified orders, 15 quarantined orders, and 8,957 combined order records. The 22 unresolved-customer expectation is asserted against current output; if source/master changes alter this count, investigate before updating the baseline.

## Database boundary and dependencies

`sql/02_create_tables.sql` defines nullable `Orders.customer_id`, a non-null `Order_Items.product_id` foreign key, and generated `Order_Items.item_amount`. `src/import_ecommerce_data.py` additionally validates product/customer references and resolves payments/deliveries against canonical and source order identifiers. This strategy validates files only; it does not prove that a deployed MySQL schema is current or populated.

Revenue, payment reconciliation, cancellation, refund, and delivery-performance rules require business-owner agreement. This QA suite does not invent those rules or compare payment totals to order amounts as a blanket assertion.
