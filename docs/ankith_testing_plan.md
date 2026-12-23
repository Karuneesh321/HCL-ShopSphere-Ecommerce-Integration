## Order Reconciliation Testing

### Objective
Verify that orders, payments, and deliveries are correctly linked and that inconsistencies are identified.

### Test Cases

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| RC01 | Orders without payment records | Identify orders with no linked payments |
| RC02 | Payments without matching orders | Identify unmatched payment records |
| RC03 | Payment amount mismatch | Identify differences between order amount and successful payment amount |
| RC04 | Cancelled orders with successful payments | Identify cancelled orders with successful payments |
| RC05 | Successful payments without delivery | Identify paid orders without delivery records |
| RC06 | Cancelled orders marked delivered | Identify deliveries marked DELIVERED for cancelled orders |
| RC07 | Reconciliation summary | Display the count of each reconciliation issue |

### Current Validation Evidence
- Unmatched payment references: 69
- Unmatched delivery references: 53
- Successful unmatched payments: 43
- Delivered unmatched deliveries: 18

### Testing Status
SQL test execution is pending. Production validation must be repeated after the corrected unified dataset is approved and loaded.

### Expected Outcome
All reconciliation queries should identify the relevant exceptions without deleting or artificially mapping unmatched records.