# Customer Mapping Exception Report

## 1. Overview

This report documents the investigation of unresolved customer mappings in the updated ShopSphere unified dataset following PR #10.

## 2. Dataset Summary

| Metric | Count |
|---|---:|
| Total source orders | 8,957 |
| Accepted unified orders | 8,942 |
| Quarantined orders | 15 |
| Fully mapped orders | 8,920 |
| Unresolved customer records | 22 |

## 3. Customer Mapping Exceptions

| Source System | Unresolved Reference | Count |
|---|---|---:|
| WEBSITE | CUST9999 | 12 |
| MOBILE | 9000000000 | 10 |
| **Total** | | **22** |

### Website Exceptions

- 12 website orders reference customer ID CUST9999.
- CUST9999 was not found in the cleaned customer master.
- These orders are retained with UNMAPPED_CUSTOMER status.

### Mobile Exceptions

- 10 mobile orders contain customer reference 9000000000.
- This reference was not found in the cleaned customer master.
- All 10 records are retained with UNMAPPED_CUSTOMER status.
- The source-data meaning of this reference requires confirmation from the integration team.

## 4. Validation Results

| Validation | Result |
|---|---|
| Total source orders accounted for | PASS |
| Unresolved customer records identified | PASS |
| Unknown customer references investigated | PASS |
| Duplicate order IDs | 0 |
| Invalid rows | 0 |
| Invalid product references in accepted dataset | 0 |
| Order amount validation | PASS (integration team report) |
| Customer IDs arbitrarily assigned | None |

## 5. Database Compatibility Review

- The importer converts empty customer IDs to NULL.
- Unknown non-NULL customer IDs are rejected by the importer.
- The Orders table allows NULL customer_id values.
- The customer foreign key references Customers(customer_id).
- The schema therefore supports accepted orders with unresolved customer IDs, provided they are stored as NULL.

## 6. Recommendations

1. Ask the integration team to confirm the meaning of CUST9999 and 9000000000.
2. Do not invent customer mappings.
3. Preserve all 22 unresolved customer records.
4. Keep the 15 invalid product-reference orders quarantined.
5. Complete database loading and final reconciliation after the responsible team confirms the remaining requirements.

## 7. Conclusion

The investigation identified all 22 unresolved customer mapping exceptions: 12 from WEBSITE and 10 from MOBILE.

The records are preserved, and no arbitrary customer mappings were introduced. Customer exception validation is complete, subject to confirmation of the source references by the integration team.
