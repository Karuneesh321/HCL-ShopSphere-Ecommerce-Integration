-- Author: Deekshith R
-- Purpose: Isolated database for importer testing

CREATE DATABASE IF NOT EXISTS ShopSphere_Ecommerce_Test_DB
CHARACTER SET utf8mb4
COLLATE utf8mb4_0900_ai_ci;

USE ShopSphere_Ecommerce_Test_DB;

SELECT DATABASE() AS test_database;
