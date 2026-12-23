
# ShopSphere – Data Cleaning Report

## 1. Overview
This report documents the data cleaning process performed on the raw ShopSphere e-commerce datasets using Python and Pandas.

## 2. Tools and Technologies
- Python 3.14
- Pandas
- VS Code
- Git and GitHub

## 3. Datasets Processed

| Dataset | Original Records | Cleaned Records |
|---|---:|---:|
| Customers | 1000 | 1000 |
| Products | 200 | 200 |
| Website Orders | 5025 | 4986 |
| Mobile Orders | 4020 | 3971 |

## 4. Cleaning Operations
- Removed exact duplicate records.
- Removed or rejected records containing invalid data.
- Standardized text fields and email formatting.
- Converted numeric columns into appropriate data types.
- Validated customer and product identifiers.
- Standardized order status values.
- Processed date fields into consistent formats.
- Saved rejected order records separately for investigation.

## 5. Order Cleaning Summary

| Metric | Website Orders | Mobile Orders |
|---|---:|---:|
| Exact duplicates removed | 25 | 20 |
| Rejected records | 14 | 29 |
| Cleaned records | 4986 | 3971 |

## 6. Output Locations
- data/processed/customers.csv
- data/processed/products.csv
- data/processed/website_orders.csv
- data/processed/mobile_orders.csv
- data/processed/rejected/

## 7. Testing
Automated validation tests were created using Python unittest to check dataset availability, record counts, duplicate IDs, missing identifiers, quantities, and prices.

## 8. Conclusion
The four source datasets were cleaned and saved in the processed directory. Rejected order records were retained separately for further investigation and integration.
