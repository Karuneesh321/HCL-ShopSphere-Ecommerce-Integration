# ShopSphere – E-Commerce Data Integration Platform

## 1. Project Overview

ShopSphere is a unified E-Commerce Data Integration Platform developed as part of the HCL Tech Hackathon – Day 03 Challenge.

The platform aims to integrate data from multiple e-commerce source systems, including website orders, mobile application orders, customers, products, payments and deliveries, into a central MySQL database.

The project focuses on eliminating data inconsistencies, consolidating customer and product information, reconciling orders and payments, and generating meaningful business insights through SQL analysis and dashboards.

## 2. Business Problem

ShopSphere currently maintains separate datasets across different platforms, resulting in:

- Duplicate customer information.
- Different product identifiers across systems.
- Unsynchronised order information.
- Payment and order status mismatches.
- Separate delivery records.
- Difficulty generating consolidated sales reports.

Our solution addresses these challenges through a unified data integration and analytics platform.

## 3. Project Objectives

- Integrate website and mobile application orders.
- Standardise customer and product identifiers.
- Clean and transform inconsistent source datasets.
- Develop a central MySQL database.
- Generate business intelligence using SQL.
- Identify payment and order reconciliation issues.
- Develop a management dashboard using Power BI or Excel.
- Maintain data quality, accuracy and traceability.

## 4. Project Architecture

```text
        SOURCE SYSTEMS
              |
    -----------------------
    |    |    |    |      |
 Website Mobile Customer Product
 Orders  Orders Master   Master
    |      |      |       |
    -----------------------
              |
       Payment & Delivery
           Records
              |
              v
      DATA PROFILING
              |
              v
     DATA INTEGRATION
              |
              v
      DATA CLEANING
              |
              v
     UNIFIED DATASETS
              |
              v
       MYSQL DATABASE
              |
       ---------------
       |             |
       v             v
   SQL ANALYSIS  RECONCILIATION
       |             |
       ---------------
              |
              v
      POWER BI DASHBOARD
              |
              v
      BUSINESS INSIGHTS
```

## 5. Source Datasets

The project uses six synthetic CSV datasets.

| Dataset | Records | Description |
|---|---:|---|
| customers.csv | 1,000 | Customer master information |
| products.csv | 200 | Product master information |
| website_orders.csv | 5,025 | Website order transactions |
| mobile_orders.csv | 4,020 | Mobile application orders |
| payments.csv | 8,482 | Payment transaction information |
| deliveries.csv | 7,652 | Delivery and shipment information |

**Total source records: 26,379**

The datasets contain intentionally introduced data-quality challenges for testing and demonstrating the integration process.

## 6. Technologies Used

- **Python:** Data profiling, cleaning, transformation and integration.
- **Pandas & NumPy:** Data processing and validation.
- **MySQL:** Central relational database.
- **SQL:** Business analysis and reconciliation.
- **Power BI / Excel:** Management dashboard and reporting.
- **Git & GitHub:** Version control and team collaboration.
- **VS Code:** Development environment.

## 7. Project Folder Structure

```text
HCL-ShopSphere-Ecommerce-Integration/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── unified/
│
├── src/
│   ├── integration/
│   ├── cleaning/
│   ├── database/
│   └── reconciliation/
│
├── sql/
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_load_data.sql
│   ├── 04_business_analysis.sql
│   └── 05_reconciliation.sql
│
├── dashboard/
├── validation/
├── docs/
├── screenshots/
│
├── requirements.txt
├── .gitignore
└── README.md
```

## 8. Database Design

The central MySQL database will be named:

`ShopSphere_Ecommerce_DB`

The database will contain six primary tables:

1. **Customers:** Customer master information.
2. **Products:** Product master information.
3. **Orders:** Order-level information and source identifiers.
4. **Order_Items:** Product-level details associated with orders.
5. **Payments:** Payment transactions and statuses.
6. **Deliveries:** Shipment and delivery information.

The Orders and Order_Items tables will maintain a one-to-many relationship to support multiple products within a single order.

## 9. Data Integration Strategy

### Customer Mapping
- Website customer IDs directly reference the customer master.
- Mobile customers are matched using mobile numbers.
- Unmatched customer references are flagged for investigation.

### Product Mapping
- Website product IDs directly reference the product master.
- Mobile item codes are mapped to canonical product IDs.
- Example: `ITEM001` → `PROD001`.

### Order Mapping
- Original website and mobile order IDs are retained.
- A unified order identifier is generated.
- Source system information is maintained for traceability.

### Data Quality Handling
The integration process will identify and handle:

- Duplicate records.
- Missing values.
- Invalid customer and product references.
- Invalid quantities and prices.
- Inconsistent date formats.
- Missing payment and delivery records.
- Payment amount mismatches.
- Inconsistent order and payment statuses.

Invalid or unmatched records will be flagged or quarantined for review rather than silently discarded.

## 10. Business Analysis & Reconciliation

The project will generate business insights including:

- Total website and mobile orders.
- Sales by product category.
- Top-selling products.
- Top customers by purchase value.
- Daily and monthly revenue.
- Payment method analysis.
- Failed payment reports.
- Cancelled orders and pending deliveries.
- City-wise customer and sales analysis.
- Repeat customer analysis.
- Payment and order amount mismatches.

The reconciliation engine will identify:

- Orders without payment records.
- Payments without matching orders.
- Payment amount mismatches.
- Cancelled orders with successful payments.
- Paid orders without delivery records.
- Deliveries marked as delivered for cancelled orders.

## 11. Management Dashboard

The Power BI or Excel dashboard will provide:

- Total orders and revenue.
- Website versus mobile sales comparison.
- Monthly revenue trends.
- Top-selling products.
- Product category performance.
- Payment and delivery status summaries.
- Customer purchase analysis.
- Order reconciliation issue counts.

Dashboard filters will include date, source system, city, category and order status.

## 12. Team Responsibilities

| Team Member | Responsibility |
|---|---|
| Karunesh | Data Integration Engineer |
| Deekshith | Database Engineer |
| Ankith | Data Analyst & Reconciliation Engineer |
| Prajana BR | Python Developer |
| Khushi | BI & Quality Assurance Engineer |

All team members coordinate during integration, testing and final project delivery.

## 13. Installation & Setup

### Prerequisites

- Python 3.10 or above.
- MySQL 8.0 or above.
- Git.
- Visual Studio Code.
- Power BI Desktop or Microsoft Excel.

### Clone the Repository

```bash
git clone https://github.com/Karuneesh321/HCL-ShopSphere-Ecommerce-Integration.git

cd HCL-ShopSphere-Ecommerce-Integration
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Verify Python Installation

```bash
python --version
pip list
```

## 14. GitHub Collaboration Workflow

The project follows a feature-branch-based development workflow.

Each team member works on an assigned branch.

```bash
git switch main
git pull origin main

git switch YOUR_ASSIGNED_BRANCH
git merge main
```

After completing development:

```bash
git add .
git commit -m "Describe your changes"
git push
```

Team members submit Pull Requests for code review and integration into the main branch.

## 15. Project Status

**Current development stage: Initial Setup and Data Preparation**

- [x] GitHub repository created.
- [x] Team collaborators invited.
- [x] Project folder structure created.
- [x] Six synthetic source datasets generated.
- [x] Source datasets prepared for repository integration.
- [ ] Data profiling and cleaning.
- [ ] Customer, product and order integration.
- [ ] MySQL database development.
- [ ] SQL business analysis.
- [ ] Order reconciliation engine.
- [ ] Management dashboard.
- [ ] Final testing and documentation.
- [ ] Project demonstration.

## 16. Expected Outcome

The final solution will provide ShopSphere with a centralised e-commerce data platform that integrates customer, product, order, payment and delivery information.

It will enable consistent reporting, improved data quality, accurate transaction reconciliation and better business decision-making.

---

**Project:** HCL Tech Hackathon – Day 03  
**Challenge:** E-Commerce Data Integration  
**Client Scenario:** ShopSphere Online Shopping Platform  
**Repository:** HCL-ShopSphere-Ecommerce-Integration
