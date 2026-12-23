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
- [ ] Six relational tables
- [ ] Primary and foreign key relationships
- [ ] Constraints and indexes
- [ ] Automated data loading
- [ ] Incremental loading
- [ ] Database integrity validation
