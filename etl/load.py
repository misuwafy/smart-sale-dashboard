"""Load module — writes transformed data to the data warehouse."""

import pandas as pd
from sqlalchemy import create_engine, text
from loguru import logger
from .config import DB_CONNECTION_STRING


def get_engine(connection_string: str = None):
    """Create SQLAlchemy engine with the configured connection string."""
    return create_engine(connection_string or DB_CONNECTION_STRING)


def load_dataframe(df: pd.DataFrame, table_name: str, if_exists: str = "replace",
                   connection_string: str = None) -> int:
    """Load a DataFrame to a database table.
    
    Args:
        df: DataFrame to load.
        table_name: Target table name.
        if_exists: How to handle existing table ('replace', 'append', 'fail').
        connection_string: Optional override for DB connection.
    
    Returns:
        Number of rows loaded.
    """
    engine = get_engine(connection_string)
    
    try:
        logger.info(f"Loading {len(df):,} rows to '{table_name}' (mode: {if_exists})...")
        df.to_sql(table_name, engine, if_exists=if_exists, index=False)
        logger.info(f"Successfully loaded {len(df):,} rows to '{table_name}'")
        return len(df)
    except Exception as e:
        logger.error(f"Failed to load '{table_name}': {e}")
        raise
    finally:
        engine.dispose()


def load_star_schema(fact_df: pd.DataFrame, dimensions: dict,
                     connection_string: str = None) -> dict:
    """Load the complete star schema (fact table + all dimensions).
    
    Args:
        fact_df: The fact_sales DataFrame.
        dimensions: Dictionary of dimension DataFrames from transform.build_dimension_tables().
        connection_string: Optional override for DB connection.
    
    Returns:
        Dictionary with table names and row counts loaded.
    """
    results = {}
    
    # Load dimensions first (foreign key targets)
    for table_name, dim_df in dimensions.items():
        rows = load_dataframe(dim_df, table_name, "replace", connection_string)
        results[table_name] = rows
    
    # Load fact table
    fact_columns = [
        "order_id", "order_date", "product_name", "category", "region", "city",
        "customer_name", "channel", "quantity", "unit_price", "total_revenue",
        "discount_amount", "net_revenue", "profit", "margin_pct",
        "year", "month", "quarter", "is_weekend", "is_high_value"
    ]
    available_fact_cols = [c for c in fact_columns if c in fact_df.columns]
    fact_to_load = fact_df[available_fact_cols]
    
    rows = load_dataframe(fact_to_load, "fact_sales", "replace", connection_string)
    results["fact_sales"] = rows
    
    logger.info(f"Star schema loaded: {sum(results.values()):,} total rows across {len(results)} tables")
    return results
