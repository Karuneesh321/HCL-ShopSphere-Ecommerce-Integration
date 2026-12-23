-- ShopSphere | Ankith: Business Analysis
-- Based on the integration specification shared by Karunesh and Deekshith.
-- Run only after Deekshith confirms the database is loaded.
-- Schema: Customers, Products, Orders, Order_Items, Payments, Deliveries.
-- Orders: order_id, source_order_id, source_system, customer_id, order_date, order_status
-- Order_Items: order_item_id, order_id, product_id, quantity, unit_price, item_amount
-- Payments: payment_id, order_id, order_reference, payment_date, payment_method, payment_amount, payment_status
-- Deliveries: delivery_id, order_id, order_reference, courier_partner, dispatch_date, delivery_date, delivery_status

USE ShopSphere_Ecommerce_DB;

-- 01. Website vs mobile order count
SELECT source_system, COUNT(*) AS total_orders
FROM Orders
GROUP BY source_system
ORDER BY source_system;

-- 02. Sales by product category
SELECT p.category,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.item_amount), 2) AS gross_sales
FROM Order_Items oi
JOIN Products p ON p.product_id = oi.product_id
JOIN Orders o ON o.order_id = oi.order_id
WHERE o.order_status NOT IN ('CANCELLED', 'RETURNED')
GROUP BY p.category
ORDER BY gross_sales DESC;

-- 03. Top 10 selling products
SELECT p.product_id, p.product_name,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.item_amount), 2) AS sales_value
FROM Order_Items oi
JOIN Products p ON p.product_id = oi.product_id
JOIN Orders o ON o.order_id = oi.order_id
WHERE o.order_status NOT IN ('CANCELLED', 'RETURNED')
GROUP BY p.product_id, p.product_name
ORDER BY units_sold DESC
LIMIT 10;

-- 04. Top 10 customers by purchase value
SELECT c.customer_id, c.customer_name,
       ROUND(SUM(oi.item_amount), 2) AS purchase_value
FROM Orders o
JOIN Customers c ON c.customer_id = o.customer_id
JOIN Order_Items oi ON oi.order_id = o.order_id
WHERE o.order_status NOT IN ('CANCELLED', 'RETURNED')
GROUP BY c.customer_id, c.customer_name
ORDER BY purchase_value DESC
LIMIT 10;

-- 05A. Daily revenue
SELECT DATE(o.order_date) AS order_day,
       ROUND(SUM(oi.item_amount), 2) AS revenue
FROM Orders o
JOIN Order_Items oi ON oi.order_id = o.order_id
WHERE o.order_status NOT IN ('CANCELLED', 'RETURNED')
GROUP BY DATE(o.order_date)
ORDER BY order_day;

-- 05B. Monthly revenue
SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
       ROUND(SUM(oi.item_amount), 2) AS revenue
FROM Orders o
JOIN Order_Items oi ON oi.order_id = o.order_id
WHERE o.order_status NOT IN ('CANCELLED', 'RETURNED')
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY order_month;

-- 06A. Payment method and status summary
SELECT payment_method, payment_status,
       COUNT(*) AS transaction_count,
       ROUND(SUM(payment_amount), 2) AS total_amount
FROM Payments
GROUP BY payment_method, payment_status
ORDER BY payment_method, payment_status;

-- 06B. Failed payments
SELECT payment_id, order_id, order_reference,
       payment_method, payment_amount, payment_status
FROM Payments
WHERE payment_status = 'FAILED';

-- 07. Cancelled orders and pending deliveries
SELECT o.order_id, o.source_order_id, o.source_system,
       o.order_status, d.delivery_status
FROM Orders o
LEFT JOIN Deliveries d ON d.order_id = o.order_id
WHERE o.order_status = 'CANCELLED'
   OR d.delivery_status IN ('PENDING', 'DISPATCHED', 'IN_TRANSIT')
   OR d.delivery_id IS NULL;

-- 08. Delivered vs returned orders
SELECT COALESCE(d.delivery_status, o.order_status) AS fulfilment_status,
       COUNT(DISTINCT o.order_id) AS order_count
FROM Orders o
LEFT JOIN Deliveries d ON d.order_id = o.order_id
WHERE COALESCE(d.delivery_status, o.order_status) IN ('DELIVERED', 'RETURNED')
GROUP BY COALESCE(d.delivery_status, o.order_status);

-- 09. City-wise customers and sales
SELECT c.city,
       COUNT(DISTINCT c.customer_id) AS customer_count,
       COUNT(DISTINCT o.order_id) AS order_count,
       ROUND(SUM(oi.item_amount), 2) AS sales_value
FROM Customers c
LEFT JOIN Orders o ON o.customer_id = c.customer_id
LEFT JOIN Order_Items oi ON oi.order_id = o.order_id
GROUP BY c.city
ORDER BY sales_value DESC;

-- 10. Low-stock products with high sales.
-- Analysis definition: low stock <= 20; high sales = top quartile by units sold.
WITH product_sales AS (
    SELECT p.product_id, p.product_name, p.stock_quantity,
           COALESCE(SUM(oi.quantity), 0) AS units_sold
    FROM Products p
    LEFT JOIN Order_Items oi ON oi.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.stock_quantity
),
ranked_sales AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY units_sold DESC) AS sales_quartile
    FROM product_sales
)
SELECT product_id, product_name, stock_quantity, units_sold
FROM ranked_sales
WHERE stock_quantity <= 20 AND sales_quartile = 1
ORDER BY units_sold DESC;

-- 11. Repeat customers
SELECT c.customer_id, c.customer_name,
       COUNT(DISTINCT o.order_id) AS order_count
FROM Customers c
JOIN Orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(DISTINCT o.order_id) > 1
ORDER BY order_count DESC;

-- 12. Successful payment amount vs calculated order amount
WITH order_totals AS (
    SELECT order_id, SUM(item_amount) AS calculated_amount
    FROM Order_Items
    GROUP BY order_id
),
payment_totals AS (
    SELECT order_id, SUM(payment_amount) AS successful_paid_amount
    FROM Payments
    WHERE payment_status = 'SUCCESS'
    GROUP BY order_id
)
SELECT ot.order_id,
       ROUND(ot.calculated_amount, 2) AS calculated_amount,
       ROUND(COALESCE(pt.successful_paid_amount, 0), 2) AS successful_paid_amount,
       ROUND(ot.calculated_amount - COALESCE(pt.successful_paid_amount, 0), 2) AS difference
FROM order_totals ot
LEFT JOIN payment_totals pt ON pt.order_id = ot.order_id
WHERE ABS(ot.calculated_amount - COALESCE(pt.successful_paid_amount, 0)) > 0.01
ORDER BY ABS(ot.calculated_amount - COALESCE(pt.successful_paid_amount, 0)) DESC;
