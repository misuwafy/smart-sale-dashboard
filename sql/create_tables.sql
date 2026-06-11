-- SmartSales Star Schema — DDL
-- Kimball-style star schema optimized for analytical queries

-- ============================================================
-- DIMENSION TABLES
-- ============================================================

-- Date Dimension
CREATE TABLE IF NOT EXISTS dim_dates (
    date_key        INTEGER PRIMARY KEY,
    full_date       DATE NOT NULL UNIQUE,
    year            INTEGER NOT NULL,
    month           INTEGER NOT NULL,
    month_name      VARCHAR(20) NOT NULL,
    quarter         INTEGER NOT NULL,
    day_of_week     VARCHAR(10) NOT NULL,
    week_number     INTEGER NOT NULL,
    is_weekend      BOOLEAN DEFAULT FALSE,
    fiscal_year     INTEGER,
    fiscal_quarter  INTEGER
);

-- Product Dimension
CREATE TABLE IF NOT EXISTS dim_products (
    product_key     INTEGER PRIMARY KEY,
    product_name    VARCHAR(200) NOT NULL,
    category        VARCHAR(100) NOT NULL,
    subcategory     VARCHAR(100),
    unit_price      DECIMAL(10,2) NOT NULL,
    cost_price      DECIMAL(10,2),
    brand           VARCHAR(100),
    is_active       BOOLEAN DEFAULT TRUE
);

-- Region Dimension
CREATE TABLE IF NOT EXISTS dim_regions (
    region_key      INTEGER PRIMARY KEY,
    region_name     VARCHAR(100) NOT NULL,
    city            VARCHAR(100) NOT NULL,
    state           VARCHAR(100),
    country         VARCHAR(100) DEFAULT 'India',
    postal_code     VARCHAR(20),
    latitude        DECIMAL(9,6),
    longitude       DECIMAL(9,6)
);

-- Customer Dimension
CREATE TABLE IF NOT EXISTS dim_customers (
    customer_key    INTEGER PRIMARY KEY,
    customer_name   VARCHAR(200) NOT NULL,
    segment         VARCHAR(50),
    join_date       DATE,
    email           VARCHAR(200),
    phone           VARCHAR(20),
    is_active       BOOLEAN DEFAULT TRUE
);

-- ============================================================
-- FACT TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_sales (
    sale_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        VARCHAR(50) NOT NULL,
    order_date      DATE NOT NULL,
    product_name    VARCHAR(200),
    category        VARCHAR(100),
    region          VARCHAR(100),
    city            VARCHAR(100),
    customer_name   VARCHAR(200),
    channel         VARCHAR(50),
    quantity        INTEGER NOT NULL,
    unit_price      DECIMAL(10,2) NOT NULL,
    total_revenue   DECIMAL(12,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    net_revenue     DECIMAL(12,2) NOT NULL,
    profit          DECIMAL(12,2),
    margin_pct      DECIMAL(5,2),
    year            INTEGER,
    month           INTEGER,
    quarter         INTEGER,
    is_weekend      BOOLEAN DEFAULT FALSE,
    is_high_value   BOOLEAN DEFAULT FALSE
);

-- ============================================================
-- INDEXES for query performance
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(order_date);
CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON fact_sales(product_name);
CREATE INDEX IF NOT EXISTS idx_fact_sales_region ON fact_sales(region);
CREATE INDEX IF NOT EXISTS idx_fact_sales_category ON fact_sales(category);
CREATE INDEX IF NOT EXISTS idx_fact_sales_year_month ON fact_sales(year, month);
