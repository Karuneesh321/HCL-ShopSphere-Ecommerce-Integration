# ShopSphere - Database Testing

## Project Information

- Author: Deekshith R
- Role: Database Engineer
- Hackathon: HCL Day 03
- Date: 23 December 2026

## 1. Isolated Testing Environment

Production database:
ShopSphere_Ecommerce_DB

Testing database:
ShopSphere_Ecommerce_Test_DB

Both databases contain six relational tables.

The testing database is used to verify import
functionality without inserting synthetic records
into the production database.

## 2. Synthetic Test Fixtures

Location: tests/fixtures/database/

| Dataset | Records |
|---|---:|
| Customers | 3 |
| Products | 3 |
| Unified Orders | 5 |
| Payments | 5 |
| Deliveries | 3 |
| Total CSV Records | 19 |

Expected relational database records: 24.

## 3. Expected Business Anomalies

| Scenario | Expected Count |
|---|---:|
| Duplicate orders | 0 |
| Invalid non-null foreign keys | 0 |
| Payment amount mismatch | 1 |
| Cancelled order with successful payment | 1 |
| Missing delivery confirmation | 1 |
| Unmatched payment | 1 |
| Unmatched delivery | 1 |

Expected payment mismatch amount: INR 500.

## 4. Test Execution

    python src/generate_database_test_data.py

## 5. Screenshot Evidence

- [Isolated Test Environment](../evidence/database/12_isolated_test_environment.png)
- [Synthetic Dataset Generation](../evidence/database/13_synthetic_dataset_generation.png)

## 6. Current Status

- Isolated testing database: Created
- Synthetic fixtures: Generated
- Automated importer: Pending
- Incremental loading test: Pending
- Business anomaly detection: Pending
- Production dataset loading: Awaiting team

Synthetic test results must not be represented
as actual production dataset results.

## 7. Automated Importer

Script: src/import_ecommerce_data.py

Features:

- CSV ingestion into six relational tables.
- Transactional loading.
- Rollback on import failure.
- Customer and product reference validation.
- Source order reference mapping.
- Duplicate-safe primary key upserts.
- Preservation of unmatched payment and delivery references.
- Separate test and production execution modes.
- Protection against production loading from the fixture directory.
- Concurrent importer protection using a database advisory lock.

## 8. Import Execution

    python src/import_ecommerce_data.py --mode test

## 9. Initial Synthetic Import Results

| Table | Records |
|---|---:|
| Customers | 3 |
| Products | 3 |
| Orders | 5 |
| Order Items | 5 |
| Payments | 5 |
| Deliveries | 3 |
| Total | 24 |

Production database records: 0.

## 10. Import Evidence

- [Automated Import](../evidence/database/14_automated_import_execution.png)
- [Record Count Validation](../evidence/database/15_import_record_validation.png)

## 11. Current Limitations

The current importer supports one product line per
source order. Future multi-line orders require stable
source order-item identifiers.

Production file names and data formats must be verified
against the integration team's final datasets.

Duplicate-safe re-execution and rollback behavior
require separate verification tests.

## 12. Duplicate-Safe Re-execution Testing

Objective: Verify that repeated ingestion of the
same datasets does not create duplicate records.

| Validation | Before | After | Status |
|---|---:|---:|---|
| Customers | 3 | 3 | PASS |
| Products | 3 | 3 | PASS |
| Orders | 5 | 5 | PASS |
| Order Items | 5 | 5 | PASS |
| Payments | 5 | 5 | PASS |
| Deliveries | 3 | 3 | PASS |
| Total Records | 24 | 24 | PASS |

Additional Results:

- New order items inserted: 0
- Existing order items updated: 5
- Duplicate source orders: 0
- Duplicate order items: 0

Result: PASS

Repeated ingestion preserves record counts under
the current single-product-line source contract.

Evidence:
[Duplicate-Safe Import](../evidence/database/16_duplicate_safe_import.png)

## 13. Incremental Loading Testing

Objective: Verify new record insertion and existing
record updates without duplicate creation.

Incremental fixtures:
tests/fixtures/incremental/

| Table | Before | After | New Records |
|---|---:|---:|---:|
| Customers | 3 | 4 | 1 |
| Products | 3 | 4 | 1 |
| Orders | 5 | 6 | 1 |
| Order Items | 5 | 6 | 1 |
| Payments | 5 | 6 | 1 |
| Deliveries | 3 | 4 | 1 |
| Total | 24 | 30 | 6 |

Additional Results:

- Database record growth: 25%.
- Duplicate source orders: 0.
- New order amount: INR 6000.
- Existing order ORD-TEST005 updated to CONFIRMED.
- Original synthetic fixture files preserved.

Result: PASS

The test demonstrates cumulative dataset ingestion
with new records and existing record updates.

Evidence:

- [Incremental Loading](../evidence/database/17_incremental_loading.png)
- [Incremental Validation](../evidence/database/18_incremental_validation.png)

## 14. Transaction Rollback Testing

Script: src/test_database_rollback.py

Objective: Verify database atomicity during
a failed ingestion transaction.

### Test Procedure

1. Capture the complete baseline database contents.
2. Generate temporary invalid input files.
3. Insert a new customer within the transaction.
4. Introduce an invalid product reference.
5. Trigger automatic transaction rollback.
6. Compare database contents before and after.

### Test Results

| Validation | Result |
|---|---|
| Expected import failure | PASS |
| All table contents unchanged | PASS |
| Temporary customer rolled back | PASS |
| Records before failure | 30 |
| Records after rollback | 30 |
| Final rollback test | PASS |

The test compares complete table contents rather
than relying only on record counts.

Temporary invalid datasets are automatically removed
after execution.

Testing was performed exclusively in the isolated
ShopSphere_Ecommerce_Test_DB database.

Evidence:
[Transaction Rollback](../evidence/database/19_transaction_rollback.png)

## 15. Automated Business Anomaly Detection

Script: src/test_business_anomalies.py

Objective: Verify detection of intentional business
inconsistencies using relational SQL queries.

| Validation | Expected | Actual | Status |
|---|---:|---:|---|
| Duplicate source orders | 0 | 0 | PASS |
| Unmapped customers | 0 | 0 | PASS |
| Unmatched payments | 1 | 1 | PASS |
| Unmatched deliveries | 1 | 1 | PASS |
| Cancelled orders with successful payments | 1 | 1 | PASS |
| Delivered orders without confirmation | 1 | 1 | PASS |
| Payment amount mismatches | 1 | 1 | PASS |
| Orders without items | 0 | 0 | PASS |
| Invalid delivery dates | 0 | 0 | PASS |

### Payment Reconciliation

- Order ID: ORD-TEST002
- Order amount: INR 4000
- Paid amount: INR 3500
- Difference: INR 500

### Test Summary

- Tests executed: 9
- Tests passed: 9
- Tests failed: 0
- Success rate: 100%

Result: PASS

All expected intentional anomalies were detected
within the isolated synthetic testing database.

These results do not represent production data.

Evidence:
[Business Anomaly Detection](../evidence/database/20_business_anomaly_detection.png)
