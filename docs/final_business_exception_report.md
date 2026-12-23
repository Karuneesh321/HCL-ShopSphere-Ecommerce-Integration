\# ShopSphere – Final Business Exception Report



\## 1. Production Database Overview



| Detail | Value |

|---|---:|

| Database | ShopSphere\_Ecommerce\_DB |

| Total records | 35,218 |

| Tables | 6 |

| Customers | 1,000 |

| Products | 200 |

| Orders | 8,942 |

| Order\_Items | 8,942 |

| Payments | 8,482 |

| Deliveries | 7,652 |



\## 2. Business Exception Findings



The following findings were shared by the SQL analysis team and confirmed by Ankith.



| Business Exception | Affected Records |

|---|---:|

| Orders without payment | 543 |

| Payments without matching orders | 83 |

| Cancelled orders with successful payments | 840 |

| Delivered orders without delivery confirmation | 1,787 |

| Cancelled orders marked as delivered | 556 |

| Payment amount mismatches | 2,081 |



\## 3. Customer Mapping Exceptions



The earlier customer mapping investigation identified 22 unresolved customer references:



\- Website orders: 12 records referencing CUST9999.

\- Mobile orders: 10 records referencing 9000000000.



These records were retained with NULL customer IDs and an UNMAPPED\_CUSTOMER status. No arbitrary customer mappings were introduced.



\## 4. Validation and Testing



\### Python Testing



\- Order mapping tests: 5 passed.

\- Data cleaning tests: 6 passed.

\- Total: 11/11 automated tests passed.



\### Database and SQL Testing



The team reported:



\- 5 structural checks passed.

\- 8 data integrity checks passed.

\- 7 synthetic database test scenarios passed.



These database and SQL results were reported by the team and were not independently executed as part of this Python test run.



\## 5. SQL Analysis Files Reviewed



\- `sql/04\_business\_analysis.sql`

\- `sql/05\_reconciliation.sql`



The queries cover sales analysis, customer analysis, product performance, order analysis, payment reconciliation, and delivery exceptions.



\## 6. Recommendations



1\. Investigate orders without corresponding payment records.

2\. Review payments that do not have matching orders.

3\. Investigate successful payments associated with cancelled orders.

4\. Verify delivery records and delivery confirmation status.

5\. Review orders marked as cancelled but having delivered shipments.

6\. Investigate payment amount differences using order-item totals and successful payment totals.

7\. Resolve the 22 customer mapping exceptions after confirming the correct customer references.



\## 7. Conclusion



Python data cleaning, customer mapping investigation, and automated validation were completed successfully, with 11 out of 11 selected tests passing.



The SQL team completed production business analysis and payment reconciliation and reported the business exceptions documented above.



Further investigation and business confirmation are recommended before treating the reported exceptions as confirmed operational errors.

