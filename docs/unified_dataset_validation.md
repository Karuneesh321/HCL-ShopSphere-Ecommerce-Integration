# Unified Order Dataset Validation

## Dataset Source

- Contributor: Karunesh Pandey
- Source branch: feature/data-integration
- File: data/unified/unified_orders.csv
- Validated by: Deekshith R
- Date: 23 December 2026

## Validation Results

| Validation | Result | Status |
|---|---:|---|
| Total unified orders | 9000 | PASS |
| Website orders | 5000 | PASS |
| Mobile orders | 4000 | PASS |
| Missing required columns | 0 | PASS |
| Duplicate order IDs | 0 | PASS |
| Duplicate source order keys | 0 | PASS |
| Missing customer IDs | 10 | WARNING |
| Missing product IDs | 0 | PASS |
| Unsupported order statuses | 0 | PASS |

## Order Status Distribution

| Order Status | Count |
|---|---:|
| DELIVERED | 3551 |
| CONFIRMED | 1425 |
| SHIPPED | 1392 |
| CANCELLED | 1086 |
| PLACED | 876 |
| RETURNED | 670 |
| Total | 9000 |

## Schema Compatibility

All ten required order columns are available.

Two additional data quality columns are present:

- customer_mapping_status
- product_mapping_status

These columns will be retained in the source CSV
for data quality auditing.

## Missing Customer Handling

Ten orders have missing customer IDs.

The database supports nullable customer foreign keys,
allowing these orders to be preserved without
creating artificial customer records.

## Pending Validation

- Financial consistency verification
- Customer master reference validation
- Product master reference validation
- Payment and delivery reference mapping
- Production database ingestion

## Current Dependency

The unified order dataset is available.
Cleaned customer, product, payment and delivery
datasets are awaiting delivery from the cleaning team.

## Evidence

evidence/database/22_unified_dataset_validation.png
