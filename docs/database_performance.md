# ShopSphere - Database Performance Analysis

## Project Information

- Author: Deekshith R
- Role: Database Engineer
- Hackathon: HCL Day 03

## 1. Objective

Evaluate database indexes, query execution plans,
relational joins and storage utilization.

## 2. Optimization Strategy

- Primary key indexing.
- Foreign key indexing.
- Twelve additional custom indexes.
- Composite source system and order date index.
- Payment and delivery reference indexes.
- Status-based filtering indexes.

## 3. Query Analysis

| Query | Optimization Strategy |
|---|---|
| Source and date filtering | Composite index |
| Customer order history | Primary and foreign key indexes |
| Payment reference lookup | Reference index |
| Delivery status filtering | Status index |
| Multi-table relational join | Primary and foreign key indexes |

## 4. Execution Method

MySQL EXPLAIN ANALYZE is used to examine actual
query execution plans, timings and row processing.

Script: sql/07_performance_analysis.sql

## 5. Evidence

- [Performance Report](../reports/database/test_performance_report.txt)
- [Query Performance Screenshot](../evidence/database/21_query_performance_analysis.png)

## 6. Limitations

Initial performance analysis uses a small synthetic
testing database.

The MySQL optimizer may prefer table scans over
indexes for small datasets.

Production-scale performance and index effectiveness
must be evaluated after consolidated data ingestion.

No percentage performance improvement is claimed
without comparative benchmark measurements.
