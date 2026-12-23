-- ShopSphere | Ankith: Order Reconciliation
-- Use canonical Orders.order_id as the join key for Payments and Deliveries.
-- order_reference/source_order_id are retained for source traceability.

USE ShopSphere_Ecommerce_DB;

-- 01. Orders without payment records
SELECT o.order_id, o.source_order_id, o.source_system, o.order_status
FROM Orders o
LEFT JOIN Payments p ON p.order_id = o.order_id
WHERE p.payment_id IS NULL;

-- 02. Payments without matching orders
SELECT p.payment_id, p.order_id, p.order_reference,
       p.payment_amount, p.payment_status
FROM Payments p
LEFT JOIN Orders o ON o.order_id = p.order_id
WHERE o.order_id IS NULL;

-- 03. Successful payment amount differs from calculated order amount
WITH order_totals AS (
    SELECT
        order_id,
        SUM(item_amount) AS order_amount
    FROM Order_Items
    GROUP BY order_id
),
paid_totals AS (
    SELECT
        order_id,
        SUM(payment_amount) AS paid_amount
    FROM Payments
    WHERE payment_status = 'SUCCESS'
      AND order_id IS NOT NULL
    GROUP BY order_id
)
SELECT
    o.order_id,
    ROUND(COALESCE(ot.order_amount, 0), 2) AS order_amount,
    ROUND(COALESCE(pt.paid_amount, 0), 2) AS paid_amount,
    ROUND(
        COALESCE(ot.order_amount, 0) -
        COALESCE(pt.paid_amount, 0), 2
    ) AS mismatch_amount
FROM Orders o
LEFT JOIN order_totals ot ON o.order_id = ot.order_id
LEFT JOIN paid_totals pt ON o.order_id = pt.order_id
WHERE
    ABS(
        COALESCE(ot.order_amount, 0) -
        COALESCE(pt.paid_amount, 0)
    ) > 0.01;

-- 04. Cancelled orders with successful payments
SELECT o.order_id, o.source_order_id, o.order_status,
       p.payment_id, p.payment_amount, p.payment_status
FROM Orders o
JOIN Payments p ON p.order_id = o.order_id
WHERE o.order_status = 'CANCELLED'
  AND p.payment_status = 'SUCCESS';

-- 05. Successful/paid orders with no delivery record
SELECT o.order_id, o.source_order_id, o.order_status
FROM Orders o
WHERE EXISTS (
    SELECT 1 FROM Payments p
    WHERE p.order_id = o.order_id
      AND p.payment_status = 'SUCCESS'
)
AND NOT EXISTS (
    SELECT 1 FROM Deliveries d
    WHERE d.order_id = o.order_id
);

-- 06. Delivery marked delivered while order is cancelled
SELECT o.order_id, o.source_order_id, o.order_status,
       d.delivery_id, d.delivery_status
FROM Orders o
JOIN Deliveries d ON d.order_id = o.order_id
WHERE o.order_status = 'CANCELLED'
  AND d.delivery_status = 'DELIVERED';

-- 07. Reconciliation issue summary
SELECT 'Orders without payment' AS issue_type, COUNT(*) AS issue_count
FROM Orders o
WHERE NOT EXISTS (SELECT 1 FROM Payments p WHERE p.order_id = o.order_id)
UNION ALL
SELECT 'Payments without matching order', COUNT(*)
FROM Payments p
WHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.order_id = p.order_id)
UNION ALL
SELECT 'Cancelled with successful payment', COUNT(DISTINCT o.order_id)
FROM Orders o JOIN Payments p ON p.order_id = o.order_id
WHERE o.order_status = 'CANCELLED' AND p.payment_status = 'SUCCESS'
UNION ALL
SELECT 'Successful payment without delivery', COUNT(*)
FROM Orders o
WHERE EXISTS (SELECT 1 FROM Payments p WHERE p.order_id = o.order_id
              AND p.payment_status = 'SUCCESS')
  AND NOT EXISTS (SELECT 1 FROM Deliveries d WHERE d.order_id = o.order_id);

