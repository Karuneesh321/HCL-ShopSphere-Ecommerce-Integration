# ShopSphere - Database Design

## Project Information

- Project: ShopSphere E-Commerce Data Integration
- Hackathon: HCL Model Hackathon - Day 03
- Date: 23 December 2026
- Contributor: Deekshith R
- Role: Database Engineer
- Branch: feature/database-engineering

## 1. Database Environment

| Parameter | Configuration |
|---|---|
| DBMS | MySQL |
| Version | 8.4.11 |
| Database | ShopSphere_Ecommerce_DB |
| Character Set | utf8mb4 |
| Collation | utf8mb4_0900_ai_ci |
| Planned Storage Engine | InnoDB |

## 2. Objective

Develop a central relational database to integrate
website orders, mobile orders, customers, products,
payments and delivery information.

## 3. Database Creation

The database was created using CREATE DATABASE IF NOT
EXISTS to support repeatable execution without deleting
existing data.

## 4. Execution Command

    mysql -u root -p < sql/01_create_database.sql

## 5. Validation

- MySQL connectivity verified.
- Database creation verified.
- Character set and collation verified.

## 6. Screenshot Evidence

- [Environment Setup](../evidence/database/01_environment_setup.png)
- [Source Dataset Verification](../evidence/database/02_source_dataset_verification.png)
- [MySQL Connection](../evidence/database/03_mysql_connection.png)
- [Database Creation](../evidence/database/04_database_creation.png)

## 7. Implementation Progress

- [x] MySQL environment verification
- [x] Database creation
- [x] Six relational tables
- [x] Primary and foreign key relationships
- [x] Constraints and indexes
- [ ] Automated data loading
- [ ] Incremental loading
- [ ] Database integrity validation

## 8. Relational Database Schema

The database contains six core relational tables.

| Table | Primary Key | Purpose |
|---|---|---|
| Customers | customer_id | Customer master |
| Products | product_id | Product master |
| Orders | order_id | Consolidated order headers |
| Order_Items | order_item_id | Individual product lines |
| Payments | payment_id | Payment transactions |
| Deliveries | delivery_id | Delivery information |

## 9. Foreign Key Relationships

- Customers to Orders: One-to-many
- Orders to Order_Items: One-to-many
- Products to Order_Items: One-to-many
- Orders to Payments: One-to-many
- Orders to Deliveries: One-to-many

## 10. Data Integrity Controls

- Six primary key constraints.
- Five foreign key constraints.
- Eight CHECK constraints.
- Composite uniqueness for source orders.
- Automated item amount calculation.
- Uppercase standardised status values.
- Nullable payment and delivery order references.
- InnoDB transactional storage engine.
- Original source identifiers retained for traceability.

Unmatched payments and deliveries retain their original
order_reference for reconciliation.

Unmatched customer references may be represented using
NULL while retaining the original reference in audit data.

## 11. Schema Evidence

- [Table Creation](../evidence/database/05_table_creation.png)
- [Database Relationships](../evidence/database/06_database_relationships.png)
- [Database Constraints](../evidence/database/07_database_constraints.png)

## 12. Database Indexing Strategy

Twelve custom indexes are defined to support
customer mapping, order analysis, payment
reconciliation and delivery tracking.

| Table | Custom Indexes |
|---|---:|
| Customers | 2 |
| Products | 1 |
| Orders | 3 |
| Order_Items | 0 |
| Payments | 3 |
| Deliveries | 3 |
| Total | 12 |

Existing primary key, unique and foreign key
indexes are retained.

The index creation script checks for existing
index names before creation, supporting
repeatable execution.

Actual performance improvements will be evaluated
after consolidated data loading using EXPLAIN.

## 13. Indexing and Schema Audit Evidence

- [Database Indexes](../evidence/database/08_database_indexes.png)
- [Schema Audit](../evidence/database/09_schema_audit.png)
