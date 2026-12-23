-- Project: ShopSphere E-Commerce Data Integration
-- Author: Deekshith R
-- Role: Database Engineer
-- Date: 23 December 2026
-- HCL Tasks 20 and 21

USE ShopSphere_Ecommerce_Test_DB;

-- ==========================================
-- 1. CUSTOMERS
-- ==========================================

CREATE TABLE IF NOT EXISTS Customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(150),
    mobile_number VARCHAR(20),
    city VARCHAR(100),
    registration_date DATE
) ENGINE=InnoDB;

-- ==========================================
-- 2. PRODUCTS
-- ==========================================

CREATE TABLE IF NOT EXISTS Products (
    product_id VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100),
    brand VARCHAR(100),
    unit_price DECIMAL(12,2) NOT NULL,
    stock_quantity INT NOT NULL,

    CONSTRAINT chk_product_price
        CHECK (unit_price >= 0),

    CONSTRAINT chk_product_stock
        CHECK (stock_quantity >= 0)
) ENGINE=InnoDB;

-- ==========================================
-- 3. ORDERS
-- ==========================================

CREATE TABLE IF NOT EXISTS Orders (
    order_id VARCHAR(30) PRIMARY KEY,
    source_order_id VARCHAR(30) NOT NULL,
    source_system VARCHAR(20) NOT NULL,
    customer_id VARCHAR(20),
    order_date DATETIME NOT NULL,
    order_status VARCHAR(30) NOT NULL,

    CONSTRAINT uq_source_order
        UNIQUE (source_system, source_order_id),

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES Customers(customer_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT chk_order_status
        CHECK (BINARY order_status IN (
            'PLACED',
            'CONFIRMED',
            'SHIPPED',
            'DELIVERED',
            'CANCELLED',
            'RETURNED'
        ))
) ENGINE=InnoDB;

-- ==========================================
-- 4. ORDER ITEMS
-- ==========================================

CREATE TABLE IF NOT EXISTS Order_Items (
    order_item_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(30) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,

    item_amount DECIMAL(14,2)
        GENERATED ALWAYS AS
        (quantity * unit_price) STORED,

    CONSTRAINT fk_items_order
        FOREIGN KEY (order_id)
        REFERENCES Orders(order_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT fk_items_product
        FOREIGN KEY (product_id)
        REFERENCES Products(product_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT chk_item_quantity
        CHECK (quantity > 0),

    CONSTRAINT chk_item_price
        CHECK (unit_price >= 0)
) ENGINE=InnoDB;

-- ==========================================
-- 5. PAYMENTS
-- ==========================================

CREATE TABLE IF NOT EXISTS Payments (
    payment_id VARCHAR(30) PRIMARY KEY,
    order_id VARCHAR(30) NULL,
    order_reference VARCHAR(30),
    payment_date DATETIME,
    payment_method VARCHAR(30),
    payment_amount DECIMAL(14,2) NOT NULL,
    payment_status VARCHAR(30) NOT NULL,

    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id)
        REFERENCES Orders(order_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT chk_payment_amount
        CHECK (payment_amount >= 0),

    CONSTRAINT chk_payment_status
        CHECK (BINARY payment_status IN (
            'SUCCESS',
            'PENDING',
            'FAILED',
            'REFUNDED'
        ))
) ENGINE=InnoDB;

-- ==========================================
-- 6. DELIVERIES
-- ==========================================

CREATE TABLE IF NOT EXISTS Deliveries (
    delivery_id VARCHAR(30) PRIMARY KEY,
    order_id VARCHAR(30) NULL,
    order_reference VARCHAR(30),
    courier_partner VARCHAR(100),
    dispatch_date DATETIME,
    delivery_date DATETIME,
    delivery_status VARCHAR(30) NOT NULL,

    CONSTRAINT fk_deliveries_order
        FOREIGN KEY (order_id)
        REFERENCES Orders(order_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT chk_delivery_status
        CHECK (BINARY delivery_status IN (
            'PENDING',
            'DISPATCHED',
            'IN_TRANSIT',
            'DELIVERED',
            'RETURNED'
        ))
) ENGINE=InnoDB;

-- ==========================================
-- TABLE VERIFICATION
-- ==========================================

SHOW TABLES;

SELECT COUNT(*) AS total_core_tables
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
AND TABLE_NAME IN (
    'Customers', 'Products', 'Orders',
    'Order_Items', 'Payments', 'Deliveries'
)
AND TABLE_TYPE = 'BASE TABLE';


