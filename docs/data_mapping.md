
# ShopSphere – Data Mapping Documentation

## 1. Customers Dataset

| Raw Column | Processed Column | Transformation |
|---|---|---|
| customer_id | customer_id | Preserve original ID |
| customer_name | customer_name | Remove extra whitespace |
| email | email | Convert to lowercase |
| mobile_number | mobile_number | Preserve as string |
| city | city | Remove extra whitespace |
| registration_date | registration_date | Standardize date format |

## 2. Products Dataset

| Raw Column | Processed Column | Transformation |
|---|---|---|
| product_id | product_id | Preserve original ID |
| product_name | product_name | Remove extra whitespace |
| category | category | Remove extra whitespace |
| brand | brand | Remove extra whitespace |
| unit_price | unit_price | Convert to numeric, round to 2 decimals |
| stock_quantity | stock_quantity | Convert to integer |

## 3. Website Orders Dataset

| Raw Column | Processed Column | Unified Column |
|---|---|---|
| website_order_id | website_order_id | source_order_id |
| customer_id | customer_id | customer_id |
| product_id | product_id | product_id |
| order_date | order_date | order_date |
| quantity | quantity | quantity |
| unit_price | unit_price | unit_price |
| order_status | order_status | order_status |

Source system: WEBSITE

## 4. Mobile Orders Dataset

| Raw Column | Processed Column | Unified Column |
|---|---|---|
| mobile_order_id | mobile_order_id | source_order_id |
| customer_mobile | customer_id | customer_id |
| item_code | product_id | product_id |
| purchase_date | purchase_date | order_date |
| item_quantity | item_quantity | quantity |
| selling_price | selling_price | unit_price |
| status | status | order_status |

Source system: MOBILE

## 5. Transformation Rules

- Preserve original customer, product, and order identifiers.
- Match customer_mobile with customers.mobile_number to identify customer_id.
- Map mobile item_code to product_id using the agreed ITEM-to-PROD mapping.
- Convert mobile dates from DD-MM-YYYY HH:MM into a standard datetime format.
- Standardize column names between website and mobile orders.
- Preserve source_order_id and source_system for traceability.
- Keep unmatched customer and product references available for investigation.
- Do not modify raw source datasets.

## 6. Output Datasets

- data/processed/customers.csv
- data/processed/products.csv
- data/processed/website_orders.csv
- data/processed/mobile_orders.csv
