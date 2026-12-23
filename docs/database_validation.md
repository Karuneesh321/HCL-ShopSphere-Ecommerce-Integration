# ShopSphere - Database Validation Framework

## Contributor

- Author: Deekshith R
- Role: Database Engineer
- Hackathon: HCL Day 03

## 1. Objective

Verify database structure, referential integrity,
record counts and business reconciliation.

## 2. Validation Components

| Component | File |
|---|---|
| SQL validation | sql/05_validation_queries.sql |
| Automated validation | src/validate_database.py |

## 3. Structural Acceptance Criteria

| Parameter | Expected |
|---|---:|
| Core tables | 6 |
| Primary keys | 6 |
| Foreign keys | 5 |
| CHECK constraints | 8 |
| UNIQUE constraints | 1 |
| Custom indexes | 12 |

## 4. Data Integrity Validation

- Duplicate source order detection
- Customer and product reference validation
- Orphan order item detection
- Payment and delivery reference validation
- Quantity and calculated amount validation

## 5. Business Reconciliation

- Unmapped customers
- Unmatched payments and deliveries
- Orders without items
- Payment amount mismatches
- Cancelled orders with successful payments
- Missing delivery confirmation
- Invalid delivery dates

## 6. Execution

    mysql -u root -p < sql/05_validation_queries.sql
    python src/validate_database.py

## 7. Evidence

- [Automated Schema Validation](../evidence/database/11_automated_schema_validation.png)

## 8. Current Status

Validation framework implemented.

Final data integrity and reconciliation results
are pending consolidated dataset loading.

An empty database is not considered evidence
of successful data quality validation.
