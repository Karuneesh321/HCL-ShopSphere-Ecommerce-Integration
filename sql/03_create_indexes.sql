-- Project: ShopSphere E-Commerce Data Integration
-- Author: Deekshith R
-- Role: Database Engineer
-- HCL Task 23: Database Indexing

USE ShopSphere_Ecommerce_DB;

DROP PROCEDURE IF EXISTS ensure_index;

DELIMITER $$

CREATE PROCEDURE ensure_index(
    IN p_table VARCHAR(64),
    IN p_index VARCHAR(64),
    IN p_columns VARCHAR(255)
)
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = p_table
          AND INDEX_NAME = p_index
    ) THEN
        SET @index_sql = CONCAT(
            'CREATE INDEX ', p_index,
            ' ON ', p_table,
            ' (', p_columns, ')'
        );

        PREPARE stmt FROM @index_sql;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
    END IF;
END$$

DELIMITER ;

-- Customer lookup and mobile integration
CALL ensure_index(
    'Customers', 'idx_customer_mobile', 'mobile_number'
);

CALL ensure_index(
    'Customers', 'idx_customer_city', 'city'
);

-- Product category analysis
CALL ensure_index(
    'Products', 'idx_product_category', 'category'
);

-- Order analytics
CALL ensure_index(
    'Orders', 'idx_order_date', 'order_date'
);

CALL ensure_index(
    'Orders', 'idx_order_status', 'order_status'
);

CALL ensure_index(
    'Orders', 'idx_source_date', 'source_system, order_date'
);

-- Payment reconciliation
CALL ensure_index(
    'Payments', 'idx_payment_reference', 'order_reference'
);

CALL ensure_index(
    'Payments', 'idx_payment_status', 'payment_status'
);

CALL ensure_index(
    'Payments', 'idx_payment_date', 'payment_date'
);

-- Delivery tracking
CALL ensure_index(
    'Deliveries', 'idx_delivery_reference', 'order_reference'
);

CALL ensure_index(
    'Deliveries', 'idx_delivery_status', 'delivery_status'
);

CALL ensure_index(
    'Deliveries', 'idx_delivery_date', 'delivery_date'
);

DROP PROCEDURE ensure_index;

-- Index verification
SELECT
    TABLE_NAME,
    INDEX_NAME,
    GROUP_CONCAT(
        COLUMN_NAME ORDER BY SEQ_IN_INDEX
    ) AS indexed_columns
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = DATABASE()
AND LEFT(INDEX_NAME, 4) = 'idx_'
GROUP BY TABLE_NAME, INDEX_NAME
ORDER BY TABLE_NAME, INDEX_NAME;

SELECT COUNT(DISTINCT TABLE_NAME, INDEX_NAME)
    AS custom_index_count
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = DATABASE()
AND LEFT(INDEX_NAME, 4) = 'idx_';

