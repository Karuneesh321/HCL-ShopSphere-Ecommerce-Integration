-- Project: ShopSphere E-Commerce Data Integration
-- Author: Deekshith R
-- Role: Database Engineer
-- Date: 23 December 2026
-- HCL Task 19: Database Creation

CREATE DATABASE IF NOT EXISTS ShopSphere_Ecommerce_DB
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE ShopSphere_Ecommerce_DB;

SELECT DATABASE() AS active_database;

SHOW CREATE DATABASE ShopSphere_Ecommerce_DB;

SELECT 'Database created successfully' AS execution_status;
