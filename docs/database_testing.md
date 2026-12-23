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
