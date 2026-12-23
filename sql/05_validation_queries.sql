-- Project: ShopSphere E-Commerce Data Integration
-- Author: Deekshith R
-- Role: Database Engineer
-- HCL Task 24: Database Validation

USE ShopSphere_Ecommerce_DB;

-- 1. Record count validation
SELECT 'Customers' AS table_name, COUNT(*) AS records
FROM Customers
UNION ALL
SELECT 'Products', COUNT(*) FROM Products
UNION ALL
SELECT 'Orders', COUNT(*) FROM Orders
UNION ALL
SELECT 'Order_Items', COUNT(*) FROM Order_Items
UNION ALL
SELECT 'Payments', COUNT(*) FROM Payments
UNION ALL
SELECT 'Deliveries', COUNT(*) FROM Deliveries;

-- 2. Duplicate source orders
SELECT source_system, source_order_id, COUNT(*) AS duplicates
FROM Orders
GROUP BY source_system, source_order_id
HAVING COUNT(*) > 1;

-- 3. Unmapped customers
SELECT order_id, source_system, source_order_id
FROM Orders
WHERE customer_id IS NULL;

-- 4. Invalid customer references
SELECT o.order_id, o.customer_id
FROM Orders o
LEFT JOIN Customers c
ON o.customer_id = c.customer_id
WHERE o.customer_id IS NOT NULL
AND c.customer_id IS NULL;

-- 5. Invalid product references
SELECT oi.order_item_id, oi.product_id
FROM Order_Items oi
LEFT JOIN Products p
ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

-- 6. Orphan order items
SELECT oi.order_item_id, oi.order_id
FROM Order_Items oi
LEFT JOIN Orders o
ON oi.order_id = o.order_id
WHERE o.order_id IS NULL;

-- 7. Orders without items
SELECT o.order_id
FROM Orders o
LEFT JOIN Order_Items oi
ON o.order_id = oi.order_id
WHERE oi.order_item_id IS NULL;

-- 8. Unmatched payments
SELECT payment_id, order_reference
FROM Payments
WHERE order_id IS NULL;

-- 9. Unmatched deliveries
SELECT delivery_id, order_reference
FROM Deliveries
WHERE order_id IS NULL;

-- 10. Payment reconciliation
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_amount
    FROM Order_Items
    GROUP BY order_id
),
payment_totals AS (
    SELECT order_id, SUM(payment_amount) AS paid_amount
    FROM Payments
    WHERE payment_status = 'SUCCESS'
    GROUP BY order_id
)
SELECT
    o.order_id,
    ot.order_amount,
    pt.paid_amount,
    ot.order_amount - pt.paid_amount AS difference
FROM Orders o
JOIN order_totals ot ON o.order_id = ot.order_id
JOIN payment_totals pt ON o.order_id = pt.order_id
WHERE ABS(ot.order_amount - pt.paid_amount) > 0.01;

-- 11. Delivered orders without delivery confirmation
SELECT o.order_id
FROM Orders o
WHERE o.order_status = 'DELIVERED'
AND NOT EXISTS (
    SELECT 1
    FROM Deliveries d
    WHERE d.order_id = o.order_id
    AND d.delivery_status = 'DELIVERED'
);

-- 12. Cancelled orders with successful payments
SELECT
    o.order_id,
    p.payment_id,
    p.payment_amount
FROM Orders o
JOIN Payments p ON o.order_id = p.order_id
WHERE o.order_status = 'CANCELLED'
AND p.payment_status = 'SUCCESS';

-- 13. Invalid delivery dates
SELECT delivery_id, dispatch_date, delivery_date
FROM Deliveries
WHERE delivery_date < dispatch_date;

-- 14. Source-wise order distribution
SELECT
    source_system,
    COUNT(*) AS total_orders
FROM Orders
GROUP BY source_system;

SQLcat > sql/05_validation_queries.sql <<'SQL'
-- Project: ShopSphere E-Commerce Data Integration
-- Author: Deekshith R
-- Role: Database Engineer
-- HCL Task 24: Database Validation

USE ShopSphere_Ecommerce_DB;

-- 1. Record count validation
SELECT 'Customers' AS table_name, COUNT(*) AS records
FROM Customers
UNION ALL
SELECT 'Products', COUNT(*) FROM Products
UNION ALL
SELECT 'Orders', COUNT(*) FROM Orders
UNION ALL
SELECT 'Order_Items', COUNT(*) FROM Order_Items
UNION ALL
SELECT 'Payments', COUNT(*) FROM Payments
UNION ALL
SELECT 'Deliveries', COUNT(*) FROM Deliveries;

-- 2. Duplicate source orders
SELECT source_system, source_order_id, COUNT(*) AS duplicates
FROM Orders
GROUP BY source_system, source_order_id
HAVING COUNT(*) > 1;

-- 3. Unmapped customers
SELECT order_id, source_system, source_order_id
FROM Orders
WHERE customer_id IS NULL;

-- 4. Invalid customer references
SELECT o.order_id, o.customer_id
FROM Orders o
LEFT JOIN Customers c
ON o.customer_id = c.customer_id
WHERE o.customer_id IS NOT NULL
AND c.customer_id IS NULL;

-- 5. Invalid product references
SELECT oi.order_item_id, oi.product_id
FROM Order_Items oi
LEFT JOIN Products p
ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

-- 6. Orphan order items
SELECT oi.order_item_id, oi.order_id
FROM Order_Items oi
LEFT JOIN Orders o
ON oi.order_id = o.order_id
WHERE o.order_id IS NULL;

-- 7. Orders without items
SELECT o.order_id
FROM Orders o
LEFT JOIN Order_Items oi
ON o.order_id = oi.order_id
WHERE oi.order_item_id IS NULL;

-- 8. Unmatched payments
SELECT payment_id, order_reference
FROM Payments
WHERE order_id IS NULL;

-- 9. Unmatched deliveries
SELECT delivery_id, order_reference
FROM Deliveries
WHERE order_id IS NULL;

-- 10. Payment reconciliation
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS order_amount
    FROM Order_Items
    GROUP BY order_id
),
payment_totals AS (
    SELECT order_id, SUM(payment_amount) AS paid_amount
    FROM Payments
    WHERE payment_status = 'SUCCESS'
    GROUP BY order_id
)
SELECT
    o.order_id,
    ot.order_amount,
    pt.paid_amount,
    ot.order_amount - pt.paid_amount AS difference
FROM Orders o
JOIN order_totals ot ON o.order_id = ot.order_id
JOIN payment_totals pt ON o.order_id = pt.order_id
WHERE ABS(ot.order_amount - pt.paid_amount) > 0.01;

-- 11. Delivered orders without delivery confirmation
SELECT o.order_id
FROM Orders o
WHERE o.order_status = 'DELIVERED'
AND NOT EXISTS (
    SELECT 1
    FROM Deliveries d
    WHERE d.order_id = o.order_id
    AND d.delivery_status = 'DELIVERED'
);

-- 12. Cancelled orders with successful payments
SELECT
    o.order_id,
    p.payment_id,
    p.payment_amount
FROM Orders o
JOIN Payments p ON o.order_id = p.order_id
WHERE o.order_status = 'CANCELLED'
AND p.payment_status = 'SUCCESS';

-- 13. Invalid delivery dates
SELECT delivery_id, dispatch_date, delivery_date
FROM Deliveries
WHERE delivery_date < dispatch_date;

-- 14. Source-wise order distribution
SELECT
    source_system,
    COUNT(*) AS total_orders
FROM Orders
GROUP BY source_system;

