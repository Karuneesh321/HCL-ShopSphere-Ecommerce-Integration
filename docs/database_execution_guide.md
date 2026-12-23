# ShopSphere - Database Execution Guide

## Project Information

- Author: Deekshith R
- Role: Database Engineer
- Hackathon: HCL Day 03
- Date: 23 December 2026

## 1. Environment Setup

    python3 -m venv venv
    source venv/bin/activate
    python -m pip install -r requirements.txt

## 2. Database Configuration

Copy .env.example to .env and configure local
MySQL credentials.

The .env file is excluded from Git version control
to prevent credential exposure.

Database host: 127.0.0.1
Database port: 3306

## 3. Database Initialization

    mysql -u root -p < sql/01_create_database.sql
    mysql -u root -p < sql/02_create_tables.sql
    mysql -u root -p < sql/03_create_indexes.sql

## 4. Python Database Connection

    python src/mysql_connection_test.py

## 5. Connection Test Results

| Test | Result |
|---|---|
| MySQL server connectivity | PASS |
| MySQL authentication | PASS |
| Python connector | PASS |
| Database selection | PASS |
| Six mandatory tables | PASS |
| Safe connection closure | PASS |

Overall result: PASS

## 6. Troubleshooting

An initial MySQL authentication error (1045) occurred
during Python connectivity testing.

Direct MySQL TCP authentication and direct Python
authentication were independently verified.

The issue was resolved by securely updating the
local environment configuration, disabling variable
interpolation and prioritizing project configuration.

No database reset or password reset was required.

## 7. Evidence

- [Python MySQL Connection](../evidence/database/10_python_mysql_connection.png)

## 8. Integration Dependencies

- Cleaned datasets: Awaiting Python ETL team.
- Unified datasets: Awaiting integration team.
- Production data loading: Pending.
