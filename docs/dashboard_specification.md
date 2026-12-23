# ShopSphere BI Dashboard Specification

**Author:** Karunesh Pandey
**Role:** Data Integration Engineer | BI & QA Engineer
**Project:** ShopSphere E-Commerce Data Integration Platform
**Organization:** HCL Hackathon
**Date:** 23 December 2026

## Objective and audience

Provide management with a traceable view of order activity, item value, product and customer patterns, payments, and delivery operations across the website and mobile channels. The audience is ShopSphere management and the teams responsible for sales, operations, data quality, and database support.

The checked-in SQL schema supports an order and transaction dashboard. It does not establish accounting revenue recognition, a delivery SLA, or a refund policy. Labels containing “provisional” or “candidate” must remain visible until the business owner approves those definitions.

## Proposed report pages

### 1. Executive overview

- KPI cards: orders in database, orders without item rows, all-status item value (provisional), candidate value excluding cancelled/returned, corresponding AOVs, units, unique mapped customers, null-customer orders, and cancellation rate.
- Monthly trend: order count, units, all-status item value, and the candidate status exclusion.
- Channel comparison by normalized `Orders.source_system`, with null/blank/unexpected values retained as `OTHER / UNKNOWN`.
- Status distribution and a clear unmapped-customer indicator.

### 2. Sales and channels

- Monthly and daily order/value trends.
- Website versus mobile order count, units, and the two explicitly labeled item-value views.
- Slicers for order date, source system, and order status.

### 3. Products

- Top ten products by quantity, category performance, and product-level item value.
- Product/category slicers; date, source, and order status where the visual uses order-grain data.

### 4. Customers and geography

- Top customers by order value and repeat-order counts.
- City order/customer counts and value.
- Keep `customer_id IS NULL` orders visible in an explicit unmapped bucket; do not assign them to a named customer or city.

### 5. Payments and reconciliation

- Payment-record counts and recorded transaction amounts by payment method/status and payment month.
- Provisional per-order comparison of Order_Items value to payment rows labeled `SUCCESS`.
- Query 12 is an exceptions-only result: it returns orders without a matched successful payment and amount differences over the query tolerance, not every order comparison.
- Separate unmatched order-reference counts. Keep `REFUNDED` visible as its own source status; do not net it against sales without approval.

### 6. Delivery operations

- Delivery-record counts by status and courier partner, with distinct matched-order counts where returned.
- Elapsed dispatch-to-delivery hours only when both dates exist and delivery is not earlier than dispatch.
- Missing/reversed date counts and unmatched order-reference counts.
- Do not call a delivery late/on-time: there is no promised-delivery date or SLA in the schema.

### 7. Cancellations

- Cancellation order count and rate, where the denominator is all `Orders` rows in the database across all statuses.
- Only status `CANCELLED` is counted in the numerator; `RETURNED` remains separate. This is an order-count rate, not lost revenue.

## KPI definitions

| KPI | Formula / grain | Status and caveat |
|---|---|---|
| Orders in database | `COUNT(*)` on `Orders` | Direct schema metric. Interpret as accepted orders only if the DB load uses the integration importer; there is no quarantine table or accepted flag. |
| Item value, all statuses | Sum `Order_Items.item_amount`; aggregate items by `order_id` before joining to `Orders` | Provisional business meaning. This is item value, not confirmed accounting revenue. Includes every order status in the database. |
| Value excluding cancelled/returned | Sum item amount for orders whose status is not `CANCELLED` or `RETURNED` | Candidate only. Status treatment needs Ankith’s confirmation. |
| Average order value | Item-value total / count of Orders with at least one associated Order_Items row, using the same status population for both | Provisional. Orders without item rows remain in order counts and are exposed separately; they do not enter the AOV denominator. |
| Orders without item rows | Count of Orders for which no Order_Items row exists | Data-quality/operational count; do not silently remove them from total order counts. |
| Cancellation rate | Count of Orders with `order_status = 'CANCELLED'` / count of all Orders rows | Explicit denominator across all statuses. Does not count `RETURNED` as cancelled and is not a revenue-loss rate. |
| Units | Sum `Order_Items.quantity` | Direct item quantity; status population must be shown. |
| Unique mapped customers | `COUNT(DISTINCT Orders.customer_id)` | Excludes null IDs by SQL semantics; show null-customer orders separately. |
| Repeat customer | At least two distinct `Orders.order_id` rows for a non-null customer | Status inclusion is a selectable/explicit definition, not silently filtered. |
| Recorded payment amount | Sum `Payments.payment_amount`, grouped by payment status/method | Transaction data only. Not revenue and not net of refunds. |
| Payment comparison | Per-order item total versus independently aggregated payments labeled `SUCCESS` | Provisional comparison; payment recognition, partial payments, multiple payments, and refunds need confirmation. |
| Delivery-record count | Count of rows in Deliveries at the stated status/courier grain | Not a distinct order count; include matched-order count separately when useful. |
| Delivery elapsed hours | `TIMESTAMPDIFF` between dispatch and delivery where both are present and delivery >= dispatch | Operational elapsed time only; not SLA or on-time performance. |

`Order_Items.item_amount` is generated by MySQL from `quantity * unit_price`. Use it for database-side item-value totals instead of recalculating from independently joined payment or delivery rows.

## Data sources and SQL mapping

The source schema is `ShopSphere_Ecommerce_DB`. The canonical dashboard query set is [`sql/06_karunesh_bi_dashboard.sql`](../sql/06_karunesh_bi_dashboard.sql). Import each numbered `SELECT` as a separate Power Query query/table; do not execute the entire multi-result script as one native query.

| Query section | Dashboard use |
|---|---|
| 01 | Executive KPI overview, item-bearing AOV denominator, and no-item order count |
| 02–04 | Monthly/daily trends and normalized channel comparison |
| 05–06 | Top products and category performance |
| 07–09 | Top customers, repeat analysis, city analysis |
| 10 and 16 | Order status distribution and cancellation rate |
| 11–12 and 17 | Payment status/method, exceptions-only provisional reconciliation, and payment-date trend |
| 13–15 | Delivery-record status/courier counts, matched-order counts, and duration |

Tables and important keys:

- `Customers.customer_id` → `Orders.customer_id` (nullable many-to-one from Orders).
- `Orders.order_id` → `Order_Items.order_id` (one-to-many).
- `Products.product_id` → `Order_Items.product_id` (one-to-many).
- `Orders.order_id` → `Payments.order_id` (one-to-many; nullable for unresolved references).
- `Orders.order_id` → `Deliveries.order_id` (one-to-many; nullable for unresolved references).

The importer also retains `Payments.order_reference` and `Deliveries.order_reference` for unmatched references. Those references are not guaranteed to resolve to an order. The 8,942 accepted, 15 quarantined, and 22 unmapped-customer counts are repository dataset baselines, not verified live database counts.

## Semantic model and relationships

Use the six base tables as the primary semantic model. Configure one-to-many, single-direction relationships:

- Customers (one) → Orders (many), `customer_id`.
- Orders (one) → Order_Items (many), `order_id`.
- Products (one) → Order_Items (many), `product_id`.
- Orders (one) → Payments (many), `order_id`.
- Orders (one) → Deliveries (many), `order_id`.

Keep filter direction from the one side to the many side; do not enable bidirectional filtering to make unrelated facts cross-filter. `order_id` is unique in Orders, but child `order_id` values can repeat. `Payments.order_id` and `Deliveries.order_id` can be NULL; `order_reference` is retained for reconciliation and is not a guaranteed relationship key.

Add a marked calendar table for order-date analysis and separate role-playing calendar tables for `Payments.payment_date`, `Deliveries.dispatch_date`, and/or `Deliveries.delivery_date`. Use explicit relationships to the intended date column so one date slicer does not ambiguously control different event dates. A payment trend uses payment date, not order date.

Date, channel, and order-status filters flow from Orders into Order_Items, supporting order-item measures. Customer/city filters flow through Customers → Orders → Order_Items. Product filters flow Products → Order_Items. Payment status/method filters apply to Payments; delivery status/courier filters apply to Deliveries. With single-direction relationships, product/payment/delivery slicers do not automatically filter the other fact tables or order headers; use measures designed for that context rather than bidirectional relationships.

The 17 SQL result sets remain available for detailed analysis. They are independent aggregate/detail outputs and do not automatically share slicers. Do not model each result as if it were a connected fact table; use the six-table model for interactive report pages, and use result sets as separately labeled detail/exception tables where their grain is appropriate.

## Filters and slicers

- Order-date calendar, source system/channel, and order status for order and item visuals.
- Product/category for item-based product pages.
- Customer city and mapped/unmapped state for customer/geography pages.
- Payment-date calendar, payment status, and payment method for payment visuals.
- Dispatch/delivery role-playing dates, delivery status, and courier for delivery visuals.

Avoid applying filters across independent aggregate outputs; they have no automatic shared slicer behavior. On the base model, Orders filters Payments and Deliveries through their canonical `order_id` relationships. Preserve an explicit unmapped-customer bucket.

## Refresh requirements

The database load process and refresh schedule have not been verified. Use Import mode initially unless the database owner approves a different mode. Agree on a refresh window after confirming that the production database load is complete and consistent. For Power BI Service refresh from a non-cloud-accessible MySQL database, configure a standard on-premises data gateway and its connector prerequisites. Do not store credentials in report files or SQL text.

## Pending decisions for Ankith / Deekshit

1. Define whether “revenue” means order item value, successful payments, or another recognized amount; define treatment of `CANCELLED` and `RETURNED` orders.
2. Define how `REFUNDED` payment rows are interpreted and whether they should reduce any sales measure. Confirm whether `SUCCESS` is sufficient for a paid/recognized label.
3. Confirm treatment of partial/multiple payments and the reconciliation tolerance.
4. Confirm whether missing/unmatched payment and delivery references are expected source exceptions and how they should appear in management reporting.
5. Define any delivery SLA/late measure and its promised-date source; no such date is present in the current schema.
6. Confirm the production DB has only accepted integrated orders and has been loaded from the current datasets before KPI totals are published.

## Validation boundary

The SQL was checked against the checked-in DDL and importer column usage. It has not been run against MySQL because live connection availability and production load state are not established. Query results and counts therefore remain unverified against the live database.
