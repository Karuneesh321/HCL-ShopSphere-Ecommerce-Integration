-- Author: Deekshith R
-- Role: Database Engineer
-- Purpose: Index and query execution plan analysis

USE ShopSphere_Ecommerce_Test_DB;

SELECT '1. DATABASE TABLE STATISTICS' AS section;

SELECT TABLE_NAME,
       TABLE_ROWS AS estimated_rows,
       ROUND(DATA_LENGTH / 1024, 2) AS data_kb,
       ROUND(INDEX_LENGTH / 1024, 2) AS index_kb
FROM information_schema.TABLES
WHERE LOWER(TABLE_SCHEMA) = LOWER(DATABASE())
AND TABLE_TYPE = 'BASE TABLE';

SELECT '2. INDEX INVENTORY' AS section;

SELECT TABLE_NAME,
       INDEX_NAME,
       GROUP_CONCAT(
           COLUMN_NAME ORDER BY SEQ_IN_INDEX
       ) AS indexed_columns
FROM information_schema.STATISTICS
WHERE LOWER(TABLE_SCHEMA) = LOWER(DATABASE())
GROUP BY TABLE_NAME, INDEX_NAME
ORDER BY TABLE_NAME, INDEX_NAME;

SELECT '3. SOURCE SYSTEM AND DATE FILTER' AS section;

EXPLAIN ANALYZE
SELECT order_id, order_status
FROM Orders
WHERE source_system = 'WEBSITE'
AND order_date >= '2026-12-01';

SELECT '4. CUSTOMER ORDER HISTORY' AS section;

EXPLAIN ANALYZE
SELECT o.order_id, c.customer_name, o.order_status
FROM Orders o
JOIN Customers c ON o.customer_id = c.customer_id
WHERE c.customer_id = 'TEST-C001';

SELECT '5. PAYMENT REFERENCE LOOKUP' AS section;

EXPLAIN ANALYZE
SELECT payment_id, payment_amount, payment_status
FROM Payments
WHERE order_reference = 'TEST001';

SELECT '6. DELIVERY STATUS FILTER' AS section;

EXPLAIN ANALYZE
SELECT delivery_id, order_id
FROM Deliveries
WHERE delivery_status = 'DELIVERED';

SELECT '7. RELATIONAL JOIN PERFORMANCE' AS section;

EXPLAIN ANALYZE
SELECT o.order_id,
       c.customer_name,
       p.product_name,
       oi.item_amount
FROM Orders o
JOIN Customers c ON o.customer_id = c.customer_id
JOIN Order_Items oi ON o.order_id = oi.order_id
JOIN Products p ON oi.product_id = p.product_id;

SELECT 'PERFORMANCE ANALYSIS COMPLETED' AS status;
