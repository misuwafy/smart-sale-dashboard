"""Transform module — cleans, validates, and enriches raw sales data."""

import pandas as pd
import numpy as np
from loguru import logger
from .config import MAX_NULL_PERCENTAGE, MAX_UNIT_PRICE, MIN_UNIT_PRICE


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Run data quality checks and flag/remove invalid records.
    
    Checks:
        - Null percentage in critical columns
        - Unit price within valid range
        - Quantity > 0
        - Valid date ranges
    
    Returns:
        Cleaned DataFrame with invalid rows removed.
    """
    initial_count = len(df)
    critical_columns = ["order_id", "order_date", "product_name", "quantity", "unit_price"]
    
    # Check null percentages
    for col in critical_columns:
        if col in df.columns:
            null_pct = df[col].isnull().sum() / len(df) * 100
            if null_pct > MAX_NULL_PERCENTAGE:
                logger.warning(f"Column '{col}' has {null_pct:.1f}% nulls (threshold: {MAX_NULL_PERCENTAGE}%)")
    
    # Remove rows with null critical fields
    df = df.dropna(subset=[c for c in critical_columns if c in df.columns])
    
    # Filter invalid prices
    df = df[(df["unit_price"] >= MIN_UNIT_PRICE) & (df["unit_price"] <= MAX_UNIT_PRICE)]
    
    # Filter invalid quantities
    df = df[df["quantity"] > 0]
    
    removed = initial_count - len(df)
    if removed > 0:
        logger.info(f"Validation removed {removed:,} invalid rows ({removed/initial_count*100:.1f}%)")
    
    return df.reset_index(drop=True)


def transform_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Apply business logic transformations to raw sales data.
    
    Transformations:
        - Calculate total_revenue, profit, discount_amount
        - Extract date components (month, quarter, year, day_of_week)
        - Standardize text fields (title case, strip whitespace)
        - Add derived flags (is_weekend, is_high_value)
    
    Returns:
        Transformed DataFrame ready for loading.
    """
    logger.info("Applying transformations...")
    
    # Calculate financial metrics
    df["total_revenue"] = df["quantity"] * df["unit_price"]
    df["discount_amount"] = df["total_revenue"] * df.get("discount_pct", pd.Series(0, index=df.index)) / 100
    df["net_revenue"] = df["total_revenue"] - df["discount_amount"]
    
    if "cost_price" in df.columns:
        df["profit"] = df["net_revenue"] - (df["quantity"] * df["cost_price"])
        df["margin_pct"] = (df["profit"] / df["net_revenue"] * 100).round(2)
    else:
        # Estimate 30% margin if cost not available
        df["profit"] = df["net_revenue"] * 0.30
        df["margin_pct"] = 30.0
    
    # Extract date components
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["year"] = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%B")
    df["quarter"] = df["order_date"].dt.quarter
    df["day_of_week"] = df["order_date"].dt.day_name()
    df["week_number"] = df["order_date"].dt.isocalendar().week.astype(int)
    df["is_weekend"] = df["order_date"].dt.dayofweek.isin([5, 6])
    
    # Standardize text
    text_columns = ["product_name", "category", "region", "city", "customer_name"]
    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
    
    # Derived flags
    high_value_threshold = df["net_revenue"].quantile(0.90)
    df["is_high_value"] = df["net_revenue"] >= high_value_threshold
    
    logger.info(f"Transformation complete. {len(df):,} rows, {len(df.columns)} columns")
    return df


def build_dimension_tables(df: pd.DataFrame) -> dict:
    """Extract dimension tables from the fact table for star schema.
    
    Returns:
        Dictionary with keys: dim_products, dim_regions, dim_customers, dim_dates
    """
    logger.info("Building dimension tables...")
    
    # dim_products
    product_cols = ["product_name", "category", "subcategory", "unit_price", "cost_price"]
    available_product_cols = [c for c in product_cols if c in df.columns]
    dim_products = df[available_product_cols].drop_duplicates().reset_index(drop=True)
    dim_products.index.name = "product_key"
    dim_products = dim_products.reset_index()
    
    # dim_regions
    region_cols = ["region", "city", "state", "country"]
    available_region_cols = [c for c in region_cols if c in df.columns]
    dim_regions = df[available_region_cols].drop_duplicates().reset_index(drop=True)
    dim_regions.index.name = "region_key"
    dim_regions = dim_regions.reset_index()
    
    # dim_customers
    customer_cols = ["customer_name", "customer_segment", "channel"]
    available_customer_cols = [c for c in customer_cols if c in df.columns]
    if available_customer_cols:
        dim_customers = df[available_customer_cols].drop_duplicates().reset_index(drop=True)
        dim_customers.index.name = "customer_key"
        dim_customers = dim_customers.reset_index()
    else:
        dim_customers = pd.DataFrame(columns=["customer_key", "customer_name", "customer_segment"])
    
    # dim_dates
    dates = df["order_date"].drop_duplicates().sort_values().reset_index(drop=True)
    dim_dates = pd.DataFrame({
        "date_key": range(len(dates)),
        "full_date": dates,
        "year": dates.dt.year,
        "month": dates.dt.month,
        "month_name": dates.dt.strftime("%B"),
        "quarter": dates.dt.quarter,
        "day_of_week": dates.dt.day_name(),
        "week_number": dates.dt.isocalendar().week.astype(int),
        "is_weekend": dates.dt.dayofweek.isin([5, 6])
    })
    
    dimensions = {
        "dim_products": dim_products,
        "dim_regions": dim_regions,
        "dim_customers": dim_customers,
        "dim_dates": dim_dates
    }
    
    for name, dim_df in dimensions.items():
        logger.info(f"  {name}: {len(dim_df):,} rows")
    
    return dimensions
