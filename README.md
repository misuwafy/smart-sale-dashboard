# 📈 SmartSales — Real-Time Sales Intelligence Dashboard

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Power BI](https://img.shields.io/badge/Power_BI-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com)
[![SQL](https://img.shields.io/badge/SQL-4479A1?logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A retail business was tracking sales in spreadsheets — no visibility into trends, top products, or regional performance. **SmartSales** is an interactive dashboard with real-time KPIs, revenue trends, product performance, and regional breakdowns that transformed decision-making.

![SmartSales Dashboard](screenshots/dashboard_overview.png)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📊 **Real-Time KPIs** | Auto-refreshing metrics: total revenue, units sold, avg order value, growth rate |
| 📈 **Revenue Trends** | Monthly/weekly revenue with year-over-year comparisons and trendlines |
| 🏆 **Product Performance** | Top products by revenue, units, and margin — with drill-down filters |
| 🌍 **Regional Breakdown** | Sales by region/city with geographic heatmaps and ranking tables |
| 🔍 **Drill-Down Filters** | Filter by date range, product category, region, sales rep, and channel |
| 📅 **Monthly Comparisons** | Period-over-period analysis with delta indicators and sparklines |
| 📤 **Export Reports** | One-click export to PDF/Excel for stakeholder distribution |
| ⏱️ **Auto-Refresh** | Scheduled data pipeline refreshes every 15 minutes during business hours |

---

## 📊 Results

| Metric | Impact |
|--------|--------|
| 📈 Decision Speed | **35% faster** decision-making with real-time visibility |
| 📊 Visibility | **100%** visibility into sales trends (vs. manual spreadsheet lag) |
| ⏱️ Time Saved | **10+ hours/week** eliminated from manual reporting |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        SmartSales Architecture                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────────────┐   │
│  │  Source   │    │  ETL Pipeline │    │   Data Warehouse     │   │
│  │  Systems  │───▶│  (Python)    │───▶│   (SQL Server)       │   │
│  │           │    │              │    │                      │   │
│  │ • POS     │    │ • Extract    │    │ • fact_sales         │   │
│  │ • ERP     │    │ • Transform  │    │ • dim_products       │   │
│  │ • CRM     │    │ • Validate   │    │ • dim_regions        │   │
│  │ • Excel   │    │ • Load       │    │ • dim_dates          │   │
│  └──────────┘    └──────────────┘    │ • dim_customers      │   │
│                                       └──────────┬───────────┘   │
│                                                  │               │
│                                                  ▼               │
│                                       ┌──────────────────────┐   │
│                                       │   Power BI Dashboard  │   │
│                                       │                      │   │
│                                       │ • Executive Summary  │   │
│                                       │ • Revenue Trends     │   │
│                                       │ • Product Analysis   │   │
│                                       │ • Regional Breakdown │   │
│                                       └──────────────────────┘   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🗂️ Project Structure

```
smart-sales-dashboard/
├── etl/
│   ├── __init__.py
│   ├── extract.py           # Data extraction from source systems
│   ├── transform.py         # Business logic transformations
│   ├── load.py              # Load to data warehouse
│   ├── pipeline.py          # Orchestrator — runs full ETL
│   └── config.py            # Connection strings, schedules
├── sql/
│   ├── create_tables.sql    # Star schema DDL
│   ├── views.sql            # Analytical views for Power BI
│   └── sample_data.sql      # Sample dataset for demo
├── powerbi/
│   └── SmartSales.pbix      # Power BI dashboard file
├── data/
│   └── sample_sales.csv     # Sample raw data
├── screenshots/
│   ├── dashboard_overview.png
│   ├── revenue_trends.png
│   └── regional_breakdown.png
├── .gitignore
├── requirements.txt
├── LICENSE
├── PROJECT_PLAN.md
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/misuwafy/smart-sales-dashboard.git
cd smart-sales-dashboard
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up the database

```bash
# Run the SQL scripts to create the star schema
# Use SQL Server, PostgreSQL, or SQLite for local testing
python -c "from etl.pipeline import run_pipeline; run_pipeline()"
```

### 4. Run the ETL pipeline

```bash
python -m etl.pipeline
```

### 5. Open Power BI

Open `powerbi/SmartSales.pbix` and connect to your data warehouse.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Dashboard** | Power BI | Interactive visualizations, KPIs, drill-downs |
| **ETL** | Python (pandas, SQLAlchemy) | Extract, transform, validate, load |
| **Database** | SQL Server / PostgreSQL | Star-schema data warehouse |
| **Scheduling** | Python (schedule) / Windows Task Scheduler | Auto-refresh every 15 min |
| **Data Modeling** | Star Schema (Kimball) | Optimized for analytical queries |

---

## 📋 Data Model (Star Schema)

```
                    ┌───────────────┐
                    │  dim_dates    │
                    │───────────────│
                    │ date_key (PK) │
                    │ full_date     │
                    │ month_name    │
                    │ quarter       │
                    │ year          │
                    │ is_weekend    │
                    └───────┬───────┘
                            │
┌───────────────┐   ┌──────┴────────┐   ┌───────────────┐
│ dim_products  │   │  fact_sales   │   │ dim_regions   │
│───────────────│   │───────────────│   │───────────────│
│ product_key   │◀──│ product_key   │──▶│ region_key    │
│ product_name  │   │ region_key    │   │ region_name   │
│ category      │   │ date_key      │   │ city          │
│ subcategory   │   │ customer_key  │   │ state         │
│ unit_price    │   │ quantity      │   │ country       │
│ cost_price    │   │ unit_price    │   └───────────────┘
└───────────────┘   │ total_revenue │
                    │ discount      │   ┌───────────────┐
                    │ profit        │   │ dim_customers │
                    │ channel       │   │───────────────│
                    └──────┬────────┘   │ customer_key  │
                           │            │ customer_name │
                           └───────────▶│ segment       │
                                        │ join_date     │
                                        └───────────────┘
```

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Mushab Mon K**  
Data Analyst • BI Analyst • Data Engineer  
[GitHub](https://github.com/misuwafy) • [Email](mailto:misuwafy@gmail.com)
