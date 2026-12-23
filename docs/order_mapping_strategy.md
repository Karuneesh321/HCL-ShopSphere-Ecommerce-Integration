# Order Mapping Strategy – ShopSphere

## 1. Purpose

This document defines the standard mapping rules for integrating Website Orders and Mobile Orders into a unified order dataset for the ShopSphere E-Commerce Data Integration Platform.

The objective is to standardize order identifiers, customer references, product references, dates, quantities, prices, and statuses while preserving the original source information.

## 2. Source Datasets

Two order datasets are used:

- `website_orders.csv`
- `mobile_orders.csv`

Reference datasets:

- `customers.csv`
- `products.csv`

## 3. Website Order Mapping

| Source Column    | Unified Column  | Mapping Rule                      |
| ---------------- | --------------- | --------------------------------- |
| website_order_id | source_order_id | Preserve original ID              |
| customer_id      | customer_id     | Direct mapping to Customer Master |
| product_id       | product_id      | Direct mapping to Product Master  |
| order_date       | order_date      | Standardize date format           |
| quantity         | quantity        | Convert to integer and validate   |
| unit_price       | unit_price      | Convert to decimal                |
| order_status     | order_status    | Standardize status                |

Canonical order ID format: `ORD-WEBxxxxxx`

Source system: `WEBSITE`

## 4. Mobile Order Mapping

| Source Column   | Unified Column  | Mapping Rule                             |
| --------------- | --------------- | ---------------------------------------- |
| mobile_order_id | source_order_id | Preserve original ID                     |
| customer_mobile | customer_id     | Match mobile number with Customer Master |
| item_code       | product_id      | Convert ITEMnnn to PRODnnn               |
| purchase_date   | order_date      | Standardize date format                  |
| item_quantity   | quantity        | Convert to integer and validate          |
| selling_price   | unit_price      | Convert to decimal                       |
| status          | order_status    | Standardize status                       |

Canonical order ID format: `ORD-MOBxxxxxx`

Source system: `MOBILE`

Customer matching must use the registered mobile number. Do not match customers using names alone.

## 5. Unified Order Structure

The integrated order dataset will contain the following standard columns:

| Column          | Description                        |
| --------------- | ---------------------------------- |
| order_id        | Newly generated canonical order ID |
| source_order_id | Original source order ID           |
| source_system   | WEBSITE or MOBILE                  |
| customer_id     | Standardized customer ID           |
| product_id      | Standardized product ID            |
| order_date      | Standardized order date            |
| quantity        | Validated quantity                 |
| unit_price      | Validated unit price               |
| order_amount    | quantity × unit_price              |
| order_status    | Standardized order status          |

## 6. Product Mapping Rules

- Website product IDs are mapped directly to the Product Master.
- Mobile item codes follow the synthetic mapping rule `ITEMnnn` → `PRODnnn`.
- Product references that do not exist in the Product Master must be flagged as unmatched.
- Do not silently assign an unknown product to another product.

## 7. Customer Mapping Rules

- Website customer IDs are mapped directly.
- Mobile customers are matched using `customer_mobile` and `mobile_number`.
- Unmatched customer references must be flagged for review.
- Missing customer information must not be replaced with guessed values.

## 8. Data Validation Rules

The integration process must check:

1. Duplicate source order records.
2. Missing order IDs.
3. Invalid customer references.
4. Invalid product references.
5. Missing or malformed order dates.
6. Zero or negative quantities.
7. Negative unit prices.
8. Invalid or inconsistent order statuses.

Invalid records should be flagged or moved to a quarantine/rejection output rather than silently discarded.

## 9. Integration Output

The integration process should produce:

- `unified_orders.csv`
- `order_mapping_summary.csv`
- `unmatched_customer_records.csv`
- `unmatched_product_records.csv`
- `order_validation_report.csv`

Output files should be stored in the `data/unified/` directory, with cleaned source datasets stored in `data/processed/`.

## 10. Traceability

The unified dataset must retain:

- Original source order ID
- Source system
- Canonical order ID

This allows every integrated record to be traced back to its original website or mobile record.

## 11. Ownership

**Responsible Engineer:** Karunesh Pandey  
**Role:** Data Integration Engineer

**Responsibilities:**

- Website and mobile order mapping
- Customer and product ID standardization
- Unified order structure
- Integration validation
- Coordination with the Python Cleaning and Database Engineering teams
