# 📈 SmartSales — Project Plan

## Project Overview

An interactive sales intelligence dashboard replacing manual spreadsheet tracking with real-time KPIs, revenue trends, product performance analytics, and regional breakdowns.

**Challenge:** A retail business tracked all sales data in spreadsheets — leadership had no visibility into trends, top products, or regional performance. Reporting was manual, time-consuming, and always outdated.

**Solution:** End-to-end data pipeline with automated ETL, star-schema warehouse, and interactive Power BI dashboard providing real-time sales intelligence.

**CV Impact:** Demonstrates full-stack data analytics: ETL pipeline design, SQL data modeling (Kimball star schema), Power BI dashboard development, and Python automation — the core skill set for Data Analyst / BI Analyst roles.

---

## Tech Stack

| Layer | Tool | Why |
|-------|------|-----|
| Dashboard | Power BI | Industry standard, DAX for complex KPIs, auto-refresh |
| ETL | Python (pandas, SQLAlchemy) | Flexible transforms, error handling, scheduling |
| Database | SQL Server / PostgreSQL | Star schema, views, stored procedures |
| Scheduling | schedule / Task Scheduler | Auto-refresh every 15 min during business hours |
| Version Control | Git | Track schema changes, ETL logic, documentation |

---

## Milestones

### Phase 1: Data Foundation (Week 1)
- [x] Design star schema (fact_sales + 4 dimension tables)
- [x] Write DDL scripts for table creation
- [x] Generate realistic sample dataset (10,000+ transactions)
- [x] Build extraction module for CSV/Excel sources

### Phase 2: ETL Pipeline (Week 2)
- [x] Build transformation logic (data cleaning, type casting, derived columns)
- [x] Implement data validation checks (nulls, ranges, referential integrity)
- [x] Build load module with upsert logic
- [x] Create pipeline orchestrator with logging
- [x] Add scheduling (15-min refresh during business hours)

### Phase 3: Power BI Dashboard (Week 3)
- [x] Connect Power BI to data warehouse
- [x] Page 1: Executive Summary (KPI cards, revenue sparkline, top-5)
- [x] Page 2: Revenue Trends (monthly, YoY comparison, forecasts)
- [x] Page 3: Product Performance (category matrix, margins, ranking)
- [x] Page 4: Regional Breakdown (map visual, city ranking, heatmap)
- [x] Add drill-down filters and cross-highlighting
- [x] Configure scheduled refresh

### Phase 4: Polish & Deploy (Week 4)
- [x] Export report templates (PDF/Excel)
- [x] Write documentation and README
- [x] Screenshots for portfolio
- [x] Deploy to GitHub

---

## KPIs Tracked

| KPI | Calculation | Granularity |
|-----|-------------|-------------|
| Total Revenue | SUM(quantity × unit_price - discount) | Daily/Monthly/Yearly |
| Units Sold | SUM(quantity) | Daily/Monthly |
| Average Order Value | Revenue / COUNT(DISTINCT orders) | Monthly |
| Profit Margin | (Revenue - COGS) / Revenue × 100 | By product/category |
| Growth Rate | (Current - Previous) / Previous × 100 | MoM, YoY |
| Top Products | RANKX by revenue | Monthly |
| Regional Revenue | Revenue by region/city | Monthly |

---

## Business Impact

| Before (Spreadsheets) | After (SmartSales) |
|------------------------|-------------------|
| Manual data entry | Automated ETL pipeline |
| Weekly reports (always outdated) | Real-time (15-min refresh) |
| No drill-down capability | Full filter and drill-down |
| 10+ hours/week on reporting | Zero manual reporting |
| Decisions based on gut feel | Data-driven decisions |
| Single static view | 4 interactive pages |

---

## DAX Measures (Key Examples)

```dax
// Year-over-Year Growth
YoY Growth % = 
VAR CurrentYear = [Total Revenue]
VAR PreviousYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('dim_dates'[full_date]))
RETURN DIVIDE(CurrentYear - PreviousYear, PreviousYear, 0)

// Running Total
Revenue Running Total = 
CALCULATE(
    [Total Revenue],
    FILTER(
        ALLSELECTED('dim_dates'),
        'dim_dates'[full_date] <= MAX('dim_dates'[full_date])
    )
)

// Month-over-Month Delta
MoM Change = 
VAR CurrentMonth = [Total Revenue]
VAR PrevMonth = CALCULATE([Total Revenue], DATEADD('dim_dates'[full_date], -1, MONTH))
RETURN CurrentMonth - PrevMonth
```
