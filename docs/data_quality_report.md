# Consolidated Data Quality Report

## 1. Overview

This report summarizes the data cleaning, transformation, and validation performed for the HCL ShopSphere E-Commerce Data Integration Platform.

Six datasets were processed: customers, products, website orders, mobile orders, payments, and deliveries.

## 2. Data Quality Summary

| Dataset | Raw Records | Cleaned Records | Rejected Records | Duplicate Rows Removed |
|---|---:|---:|---:|---:|
| Customers | 1000 | 1000 | N/A | 0 |
| Products | 200 | 200 | N/A | 0 |
| Website Orders | 5025 | 4986 | 14 | 25 |
| Mobile Orders | 4020 | 3971 | 29 | 20 |
| Payments | 8482 | 8482 | 0 | 0 |
| Deliveries | 7652 | 7652 | 0 | 0 |
| **Total** | **26379** | **26291** | **43** | **45** |

Note: N/A means a separate rejected CSV file was not generated.

## 3. Processed Dataset Locations

- `data/processed/customers.csv`
- `data/processed/products.csv`
- `data/processed/website_orders.csv`
- `data/processed/mobile_orders.csv`
- `data/processed/payments.csv`
- `data/processed/deliveries.csv`

## 4. Rejected Dataset Locations

- `data/processed/rejected/website_orders.csv` — 14 records
- `data/processed/rejected/mobile_orders.csv` — 29 records
- `data/processed/rejected/payments.csv` — 0 records
- `data/processed/rejected/deliveries.csv` — 0 records

Total rejected records: **43**.

## 5. Validation Results

The data cleaning test suite was executed on the latest main branch.

Command:
`py -m unittest discover -s tests -p "test_data_cleaning.py" -v`

Result:
- Total test cases: 6
- Passed: 6
- Failed: 0
- Overall status: PASS

Validation covered:
- Customer IDs and uniqueness.
- Product IDs, prices, and stock quantities.
- Website and mobile order IDs and order quantities.
- Payment IDs, amounts, and payment statuses.
- Delivery IDs, dispatch dates, delivery dates, and delivery statuses.

## 6. Conclusion

All six cleaned datasets are available under `data/processed/`. A total of 43 rejected records were identified in website and mobile orders. The automated data cleaning test suite passed all six tests.

The datasets are prepared for further integration checks and database validation.