-- SmartSales Analytical Views — for Power BI consumption

-- ============================================================
-- EXECUTIVE SUMMARY KPIs
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_executive_kpis AS
SELECT
    year,
    month,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(net_revenue), 2) AS total_revenue,
    ROUND(AVG(net_revenue), 2) AS avg_order_value,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(AVG(margin_pct), 2) AS avg_margin_pct,
    COUNT(DISTINCT customer_name) AS unique_customers,
    COUNT(DISTINCT product_name) AS products_sold
FROM fact_sales
GROUP BY year, month;

-- ============================================================
-- MONTHLY REVENUE TRENDS
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_revenue_trends AS
SELECT
    year,
    month,
    quarter,
    ROUND(SUM(net_revenue), 2) AS monthly_revenue,
    ROUND(SUM(profit), 2) AS monthly_profit,
    SUM(quantity) AS monthly_units,
    COUNT(DISTINCT order_id) AS monthly_orders
FROM fact_sales
GROUP BY year, month, quarter
ORDER BY year, month;

-- ============================================================
-- PRODUCT PERFORMANCE
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_product_performance AS
SELECT
    product_name,
    category,
    SUM(quantity) AS total_units,
    ROUND(SUM(net_revenue), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(AVG(margin_pct), 2) AS avg_margin,
    COUNT(DISTINCT order_id) AS order_count,
    ROUND(AVG(unit_price), 2) AS avg_price
FROM fact_sales
GROUP BY product_name, category
ORDER BY total_revenue DESC;

-- ============================================================
-- REGIONAL BREAKDOWN
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_regional_breakdown AS
SELECT
    region,
    city,
    SUM(quantity) AS total_units,
    ROUND(SUM(net_revenue), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_name) AS unique_customers,
    ROUND(AVG(net_revenue), 2) AS avg_order_value
FROM fact_sales
GROUP BY region, city
ORDER BY total_revenue DESC;

-- ============================================================
-- CATEGORY SUMMARY
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_category_summary AS
SELECT
    category,
    year,
    month,
    SUM(quantity) AS units_sold,
    ROUND(SUM(net_revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(AVG(margin_pct), 2) AS avg_margin,
    COUNT(DISTINCT product_name) AS product_count
FROM fact_sales
GROUP BY category, year, month
ORDER BY year, month, revenue DESC;

-- ============================================================
-- CHANNEL ANALYSIS
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_channel_analysis AS
SELECT
    channel,
    year,
    month,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(net_revenue), 2) AS revenue,
    ROUND(AVG(net_revenue), 2) AS avg_order_value,
    SUM(quantity) AS units_sold
FROM fact_sales
GROUP BY channel, year, month
ORDER BY year, month, revenue DESC;

-- ============================================================
-- YEAR-OVER-YEAR COMPARISON
-- ============================================================

CREATE VIEW IF NOT EXISTS vw_yoy_comparison AS
SELECT
    curr.month,
    curr.year AS current_year,
    curr.monthly_revenue AS current_revenue,
    prev.year AS previous_year,
    prev.monthly_revenue AS previous_revenue,
    ROUND(
        (curr.monthly_revenue - COALESCE(prev.monthly_revenue, 0)) 
        / NULLIF(prev.monthly_revenue, 0) * 100, 2
    ) AS yoy_growth_pct
FROM vw_revenue_trends curr
LEFT JOIN vw_revenue_trends prev 
    ON curr.month = prev.month 
    AND curr.year = prev.year + 1;
