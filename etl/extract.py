"""Extract module — reads data from source systems (CSV, Excel, databases)."""

import pandas as pd
from pathlib import Path
from loguru import logger
from .config import SOURCE_DATA_DIR, SOURCE_FILE


def extract_from_csv(filename: str = None) -> pd.DataFrame:
    """Extract sales data from a CSV file.
    
    Args:
        filename: CSV filename in the source data directory.
                  Defaults to configured SOURCE_FILE.
    
    Returns:
        Raw DataFrame with all columns as extracted.
    
    Raises:
        FileNotFoundError: If the source file doesn't exist.
    """
    filepath = Path(SOURCE_DATA_DIR) / (filename or SOURCE_FILE)
    
    if not filepath.exists():
        logger.error(f"Source file not found: {filepath}")
        raise FileNotFoundError(f"Source file not found: {filepath}")
    
    logger.info(f"Extracting data from: {filepath}")
    df = pd.read_csv(filepath, parse_dates=["order_date"])
    logger.info(f"Extracted {len(df):,} rows, {len(df.columns)} columns")
    
    return df


def extract_from_excel(filename: str, sheet_name: str = None) -> pd.DataFrame:
    """Extract sales data from an Excel workbook.
    
    Args:
        filename: Excel filename in the source data directory.
        sheet_name: Specific sheet to read. Defaults to first sheet.
    
    Returns:
        Raw DataFrame with all columns as extracted.
    """
    filepath = Path(SOURCE_DATA_DIR) / filename
    
    if not filepath.exists():
        logger.error(f"Source file not found: {filepath}")
        raise FileNotFoundError(f"Source file not found: {filepath}")
    
    logger.info(f"Extracting data from Excel: {filepath} (sheet: {sheet_name or 'default'})")
    df = pd.read_excel(filepath, sheet_name=sheet_name, parse_dates=["order_date"])
    logger.info(f"Extracted {len(df):,} rows, {len(df.columns)} columns")
    
    return df


def extract_from_database(query: str, connection_string: str) -> pd.DataFrame:
    """Extract sales data from a SQL database.
    
    Args:
        query: SQL SELECT statement to execute.
        connection_string: SQLAlchemy connection string.
    
    Returns:
        DataFrame with query results.
    """
    from sqlalchemy import create_engine
    
    logger.info(f"Extracting data from database...")
    engine = create_engine(connection_string)
    
    df = pd.read_sql(query, engine)
    logger.info(f"Extracted {len(df):,} rows from database")
    
    engine.dispose()
    return df
