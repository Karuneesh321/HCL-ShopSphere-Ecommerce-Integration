# Ankith - Algorithm and Approach

## Confirmed integration design
- One canonical order row in `Orders`.
- One or more product rows in `Order_Items` for each order.
- Website source IDs are retained as `source_order_id`; canonical IDs follow `ORD-WEB...`.
- Mobile source IDs are retained as `source_order_id`; canonical IDs follow `ORD-MOB...`.
- `source_system` identifies WEBSITE or MOBILE.
- Payments and Deliveries connect to Orders through canonical `order_id`; source `order_reference` is retained for traceability.
- Website customer IDs map directly to Customers. Mobile customer mobile numbers map to Customers.mobile_number. Unmatched references must remain flagged, not guessed.
- Website product IDs map directly to Products. Mobile ITEM codes map to PROD codes according to the confirmed mapping rule.

## A. Business analysis algorithm
1. Connect to `ShopSphere_Ecommerce_DB` and verify all six tables.
2. Check row counts and confirm primary/foreign-key columns.
3. Group Orders by `source_system` to compare website and mobile order volumes.
4. Join Order_Items to Products and Orders; aggregate `item_amount` and quantity by category.
5. Group by product and sort by units sold to obtain the top 10.
6. Join Orders, Customers and Order_Items; aggregate purchase value per customer and obtain the top 10.
7. Group valid order items by order date and month to calculate revenue.
8. Group Payments by payment method and payment status.
9. Join Orders to Deliveries using canonical order_id to analyse cancelled, pending, delivered and returned orders.
10. Join Customers, Orders and Order_Items to calculate city-wise sales.
11. Aggregate units sold per product; flag low stock (<=20) in the top sales quartile.
12. Count distinct orders per customer; more than one order means repeat customer.
13. Sum item_amount per order and compare with successful payment totals for that canonical order_id.

## B. Order reconciliation algorithm
1. Use `Orders.order_id` as the canonical order key.
2. Left join Orders to Payments using `order_id`; flag orders without a payment row.
3. Left join Payments to Orders using `order_id`; flag payment rows without a matching order.
4. Sum Order_Items.item_amount per order.
5. Sum SUCCESS Payments.payment_amount per order and compare; flag absolute difference greater than ₹0.01.
6. Flag CANCELLED orders with SUCCESS payment records.
7. Flag orders with a SUCCESS payment but no Deliveries row.
8. Flag CANCELLED orders whose delivery status is DELIVERED.
9. Count issue types and preserve `source_order_id` and `order_reference` in detailed evidence for traceability.

## Assumptions to verify with Deekshith
- Exact final column names and data types in all six tables.
- `Payments.order_id` and `Deliveries.order_id` contain canonical `ORD-WEB...` / `ORD-MOB...` IDs.
- Whether a single order can have multiple payment or delivery rows.
- Low stock <=20 and high sales = top quartile are analysis thresholds selected for this report, not thresholds specified by the source brief.
