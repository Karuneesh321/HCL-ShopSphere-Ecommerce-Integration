-- Author: Karunesh Pandey
-- Role: Data Integration Engineer | BI & QA Engineer
-- Project: ShopSphere E-Commerce Data Integration Platform
-- Organization: HCL Hackathon
-- Date: 23 December 2026
-- Purpose: Read-only BI query set for Power BI; MySQL 8.0+ syntax.
--
-- IMPORTANT SEMANTICS
-- The schema has no revenue-recognition flag and no quarantine table.
-- The importer loads the accepted unified_orders.csv rows into Orders and
-- Order_Items; quarantined product rows are therefore not represented here.
-- All-status order value is an observed item-value total, not an approved
-- revenue definition. Excluding CANCELLED/RETURNED is a candidate view only.
-- Payment status SUCCESS and payment_amount are source labels/amounts; their
-- accounting treatment, including refunds, requires business approval.
-- Each numbered query is a separate detail/analysis result set. Shared slicers
-- belong to the six-table Power BI semantic model documented in
-- docs/dashboard_specification.md and dashboard/README.md; aggregate result
-- sets do not automatically share slicers. Avoid joining raw Payments or
-- Deliveries to Order_Items before aggregating each fact table.

USE ShopSphere_Ecommerce_DB;

-- 01. EXECUTIVE KPI OVERVIEW
-- One row per order in order_totals avoids inflating Orders when it has many
-- Order_Items. Order counts include every status present in the loaded Orders.
-- Customer count excludes NULL customer_id; unmapped orders are shown apart.
-- AOV denominator is the count of Orders with at least one Order_Items row;
-- all Orders remain in orders_in_database and no_item_order_count.
-- All-status value and the cancellation/return exclusion candidate are both
-- provisional until Ankith confirms the revenue/status definition.
WITH order_totals AS (
    SELECT order_id,
           SUM(item_amount) AS order_value,
           SUM(quantity) AS units
    FROM Order_Items
    GROUP BY order_id
)
SELECT COUNT(*) AS orders_in_database,
       ROUND(COALESCE(SUM(COALESCE(ot.order_value, 0)), 0), 2)
           AS all_status_order_value_provisional,
       ROUND(COALESCE(SUM(CASE
           WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN COALESCE(ot.order_value, 0) ELSE 0 END), 0), 2)
           AS excluding_cancelled_returned_value_candidate,
       ROUND(COALESCE(SUM(COALESCE(ot.order_value, 0)), 0)
             / NULLIF(COUNT(ot.order_id), 0), 2)
           AS all_status_aov_per_order_with_items_provisional,
       ROUND(COALESCE(SUM(CASE
           WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN COALESCE(ot.order_value, 0) ELSE 0 END), 0)
             / NULLIF(SUM(CASE
           WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
                AND ot.order_id IS NOT NULL
           THEN 1 ELSE 0 END), 0), 2)
           AS excluding_cancelled_returned_aov_per_order_with_items_candidate,
       COALESCE(SUM(ot.units), 0) AS total_units_all_statuses,
       COUNT(DISTINCT o.customer_id) AS unique_mapped_customers,
       SUM(CASE WHEN o.customer_id IS NULL THEN 1 ELSE 0 END)
           AS orders_with_null_customer_id,
       SUM(CASE WHEN ot.order_id IS NULL THEN 1 ELSE 0 END)
           AS no_item_order_count
FROM Orders o
LEFT JOIN order_totals ot ON ot.order_id = o.order_id;

-- 02. MONTHLY ORDER AND SALES TREND
-- Item totals are aggregated by order before joining to Orders. The second
-- value column is only a candidate status exclusion, not approved revenue.
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_value,
           SUM(quantity) AS units
    FROM Order_Items
    GROUP BY order_id
)
SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
       COUNT(*) AS order_count,
       COALESCE(SUM(ot.units), 0) AS units_all_statuses,
       ROUND(SUM(COALESCE(ot.order_value, 0)), 2)
           AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN COALESCE(ot.order_value, 0) ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Orders o
LEFT JOIN order_totals ot ON ot.order_id = o.order_id
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY order_month;

-- 03. DAILY ORDER AND SALES TREND
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_value,
           SUM(quantity) AS units
    FROM Order_Items
    GROUP BY order_id
)
SELECT DATE(o.order_date) AS order_day,
       COUNT(*) AS order_count,
       COALESCE(SUM(ot.units), 0) AS units_all_statuses,
       ROUND(SUM(COALESCE(ot.order_value, 0)), 2)
           AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN COALESCE(ot.order_value, 0) ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Orders o
LEFT JOIN order_totals ot ON ot.order_id = o.order_id
GROUP BY DATE(o.order_date)
ORDER BY order_day;

-- 04. WEBSITE VS MOBILE CHANNEL COMPARISON
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_value,
           SUM(quantity) AS units
    FROM Order_Items
    GROUP BY order_id
)
SELECT CASE
           WHEN UPPER(TRIM(o.source_system)) IN ('WEBSITE', 'MOBILE')
               THEN UPPER(TRIM(o.source_system))
           ELSE 'OTHER / UNKNOWN'
       END AS sales_channel,
       COUNT(*) AS order_count,
       COALESCE(SUM(ot.units), 0) AS units_all_statuses,
       ROUND(SUM(COALESCE(ot.order_value, 0)), 2)
           AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN COALESCE(ot.order_value, 0) ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Orders o
LEFT JOIN order_totals ot ON ot.order_id = o.order_id
GROUP BY CASE
             WHEN UPPER(TRIM(o.source_system)) IN ('WEBSITE', 'MOBILE')
                 THEN UPPER(TRIM(o.source_system))
             ELSE 'OTHER / UNKNOWN'
         END
ORDER BY sales_channel;

-- 05. TOP 10 PRODUCTS BY UNITS (WITH ORDER VALUE CONTEXT)
-- Product metrics are at Order_Items grain; Orders is many-to-one from each
-- item row. There is no Payments/Deliveries join in this query.
SELECT p.product_id, p.product_name, p.category,
       SUM(oi.quantity) AS units_all_statuses,
       ROUND(SUM(oi.item_amount), 2) AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN oi.item_amount ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Order_Items oi
JOIN Products p ON p.product_id = oi.product_id
JOIN Orders o ON o.order_id = oi.order_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY units_all_statuses DESC, p.product_id
LIMIT 10;

-- 06. CATEGORY PERFORMANCE
SELECT p.category,
       SUM(oi.quantity) AS units_all_statuses,
       COUNT(DISTINCT o.order_id) AS orders_all_statuses,
       ROUND(SUM(oi.item_amount), 2) AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN oi.item_amount ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Order_Items oi
JOIN Products p ON p.product_id = oi.product_id
JOIN Orders o ON o.order_id = oi.order_id
GROUP BY p.category
ORDER BY all_status_order_value_provisional DESC;

-- 07. TOP 10 CUSTOMERS BY ORDER VALUE
-- NULL customer mappings are intentionally excluded from named-customer ranks;
-- KPI 01 and query 09 retain their counts in a separate unmapped bucket.
SELECT c.customer_id, c.customer_name, c.city,
       COUNT(DISTINCT o.order_id) AS order_count_all_statuses,
       ROUND(SUM(oi.item_amount), 2) AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN oi.item_amount ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Orders o
JOIN Customers c ON c.customer_id = o.customer_id
JOIN Order_Items oi ON oi.order_id = o.order_id
GROUP BY c.customer_id, c.customer_name, c.city
ORDER BY all_status_order_value_provisional DESC, c.customer_id
LIMIT 10;

-- 08. REPEAT CUSTOMER ANALYSIS
-- Repeat means at least two distinct Orders rows; status inclusion is shown
-- separately because the project has not approved an exclusion rule.
SELECT c.customer_id, c.customer_name,
       COUNT(DISTINCT o.order_id) AS orders_all_statuses,
       COUNT(DISTINCT CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN o.order_id END) AS orders_excluding_cancelled_returned_candidate
FROM Customers c
JOIN Orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(DISTINCT o.order_id) > 1
ORDER BY orders_all_statuses DESC, c.customer_id;

-- 09. CUSTOMER-CITY ANALYSIS
-- Order totals are one row per order before customer/city aggregation. NULL
-- customer IDs appear in an explicit bucket instead of disappearing in a join.
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_value,
           SUM(quantity) AS units
    FROM Order_Items
    GROUP BY order_id
)
SELECT CASE WHEN o.customer_id IS NULL THEN '(Unmapped customer)'
            WHEN c.customer_id IS NULL THEN '(Unknown customer reference)'
            ELSE COALESCE(NULLIF(TRIM(c.city), ''), '(Unknown city)')
       END AS customer_city,
       COUNT(DISTINCT o.order_id) AS order_count,
       COUNT(DISTINCT o.customer_id) AS mapped_customer_count,
       ROUND(SUM(COALESCE(ot.order_value, 0)), 2)
           AS all_status_order_value_provisional,
       ROUND(SUM(CASE WHEN o.order_status NOT IN ('CANCELLED', 'RETURNED')
           THEN COALESCE(ot.order_value, 0) ELSE 0 END), 2)
           AS excluding_cancelled_returned_value_candidate
FROM Orders o
LEFT JOIN Customers c ON c.customer_id = o.customer_id
LEFT JOIN order_totals ot ON ot.order_id = o.order_id
GROUP BY CASE WHEN o.customer_id IS NULL THEN '(Unmapped customer)'
              WHEN c.customer_id IS NULL THEN '(Unknown customer reference)'
              ELSE COALESCE(NULLIF(TRIM(c.city), ''), '(Unknown city)')
         END
ORDER BY all_status_order_value_provisional DESC;

-- 10. ORDER STATUS DISTRIBUTION
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_value,
           SUM(quantity) AS units
    FROM Order_Items
    GROUP BY order_id
)
SELECT o.order_status,
       COUNT(*) AS order_count,
       COALESCE(SUM(ot.units), 0) AS units,
       ROUND(SUM(COALESCE(ot.order_value, 0)), 2)
           AS associated_order_value_provisional
FROM Orders o
LEFT JOIN order_totals ot ON ot.order_id = o.order_id
GROUP BY o.order_status
ORDER BY order_count DESC, o.order_status;

-- 11. PAYMENT METHOD AND STATUS ANALYSIS
-- This is transaction-recorded amount, not recognized revenue. REFUNDED rows
-- remain visible as their own status; no netting or accounting interpretation.
SELECT COALESCE(payment_method, '(Unspecified)') AS payment_method,
       payment_status,
       COUNT(*) AS payment_record_count,
       SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END)
           AS unmatched_order_reference_count,
       ROUND(SUM(payment_amount), 2) AS recorded_transaction_amount
FROM Payments
GROUP BY COALESCE(payment_method, '(Unspecified)'), payment_status
ORDER BY payment_method, payment_status;

-- 12. PAYMENT / ORDER AMOUNT EXCEPTIONS ONLY (PROVISIONAL)
-- Order item values and payment totals are independently aggregated first to
-- prevent one-to-many fan-out. SUCCESS is treated only as the existing status
-- label; recognition, partial/multiple payments, and refunds need confirmation.
-- Matching per-order comparisons are intentionally omitted from this exception
-- result; use the six-table semantic model for an all-order comparison visual.
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS item_value
    FROM Order_Items
    GROUP BY order_id
), successful_payment_totals AS (
    SELECT order_id, SUM(payment_amount) AS recorded_success_amount,
           COUNT(*) AS successful_payment_records
    FROM Payments
    WHERE payment_status = 'SUCCESS'
      AND order_id IS NOT NULL
    GROUP BY order_id
)
SELECT o.order_id, o.order_status,
       ROUND(COALESCE(ot.item_value, 0), 2) AS item_value_provisional,
       ROUND(pt.recorded_success_amount, 2) AS recorded_success_amount_provisional,
       pt.successful_payment_records,
       CASE WHEN pt.order_id IS NULL THEN 'NO_MATCHED_SUCCESS_PAYMENT'
            ELSE 'AMOUNT_COMPARISON' END AS comparison_state,
       ROUND(COALESCE(ot.item_value, 0)
             - COALESCE(pt.recorded_success_amount, 0), 2)
           AS difference_provisional
FROM Orders o
LEFT JOIN order_totals ot ON ot.order_id = o.order_id
LEFT JOIN successful_payment_totals pt ON pt.order_id = o.order_id
WHERE pt.order_id IS NULL
   OR ABS(COALESCE(ot.item_value, 0) - pt.recorded_success_amount) > 0.01
ORDER BY ABS(COALESCE(ot.item_value, 0)
             - COALESCE(pt.recorded_success_amount, 0)) DESC;

-- 13. DELIVERY STATUS DISTRIBUTION
-- One row per Deliveries record; order values are not joined into this result.
SELECT delivery_status,
       COUNT(*) AS delivery_record_count,
       COUNT(DISTINCT order_id) AS matched_order_count,
       SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END)
           AS unmatched_order_reference_count
FROM Deliveries
GROUP BY delivery_status
ORDER BY delivery_record_count DESC, delivery_status;

-- 14. COURIER PARTNER PERFORMANCE
-- Descriptive counts only; no SLA/on-time definition exists in the schema.
SELECT COALESCE(courier_partner, '(Unspecified)') AS courier_partner,
       COUNT(*) AS delivery_record_count,
       COUNT(DISTINCT order_id) AS matched_order_count,
       SUM(CASE WHEN delivery_status = 'DELIVERED' THEN 1 ELSE 0 END)
           AS delivered_record_count,
       SUM(CASE WHEN delivery_status = 'RETURNED' THEN 1 ELSE 0 END)
           AS returned_record_count,
       SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END)
           AS unmatched_order_reference_count
FROM Deliveries
GROUP BY COALESCE(courier_partner, '(Unspecified)')
ORDER BY delivery_record_count DESC, courier_partner;

-- 15. DELIVERY DURATION WHERE DATES PERMIT
-- Duration is dispatch-to-delivery elapsed hours only. Incomplete or reversed
-- date pairs are counted separately; there is no promised-delivery date/SLA.
SELECT COALESCE(courier_partner, '(Unspecified)') AS courier_partner,
       COUNT(*) AS delivery_record_count,
       SUM(CASE WHEN dispatch_date IS NOT NULL AND delivery_date IS NOT NULL
                     AND delivery_date >= dispatch_date THEN 1 ELSE 0 END)
           AS valid_duration_record_count,
       SUM(CASE WHEN dispatch_date IS NULL OR delivery_date IS NULL THEN 1 ELSE 0 END)
           AS missing_date_record_count,
       SUM(CASE WHEN dispatch_date IS NOT NULL AND delivery_date IS NOT NULL
                     AND delivery_date < dispatch_date THEN 1 ELSE 0 END)
           AS reversed_date_record_count,
       ROUND(AVG(CASE WHEN dispatch_date IS NOT NULL
                           AND delivery_date IS NOT NULL
                           AND delivery_date >= dispatch_date
                      THEN TIMESTAMPDIFF(SECOND, dispatch_date, delivery_date)
                           / 3600.0 END), 2) AS average_elapsed_hours
FROM Deliveries
GROUP BY COALESCE(courier_partner, '(Unspecified)')
ORDER BY average_elapsed_hours;

-- 16. CANCELLATION RATE
-- Explicit denominator: all Orders rows in the database, across all statuses.
-- Only order_status = CANCELLED is counted as a cancellation; RETURNED remains
-- a separate status. This is an order-count rate, not a lost-revenue measure.
SELECT COUNT(*) AS all_orders_denominator,
       SUM(CASE WHEN order_status = 'CANCELLED' THEN 1 ELSE 0 END)
           AS cancelled_order_count,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'CANCELLED' THEN 1 ELSE 0 END)
             / NULLIF(COUNT(*), 0), 2) AS cancelled_orders_pct_of_all_orders
FROM Orders;

-- 17. PAYMENT TREND BY PAYMENT DATE
-- Amount is the amount recorded on payment rows across statuses, not revenue.
-- NULL payment dates are retained in an explicit UNDATED bucket.
SELECT CASE WHEN payment_date IS NULL THEN 'UNDATED'
            ELSE DATE_FORMAT(payment_date, '%Y-%m') END AS payment_month,
       payment_status,
       COUNT(*) AS payment_record_count,
       ROUND(SUM(payment_amount), 2) AS recorded_transaction_amount
FROM Payments
GROUP BY CASE WHEN payment_date IS NULL THEN 'UNDATED'
              ELSE DATE_FORMAT(payment_date, '%Y-%m') END,
         payment_status
ORDER BY payment_month, payment_status;
