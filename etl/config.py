"""ETL Configuration — connection strings, paths, and scheduling settings."""

import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DB_CONNECTION_STRING = os.getenv(
    "DB_CONNECTION_STRING",
    "sqlite:///data/smart_sales.db"  # Default: SQLite for local dev
)

# Source Data Paths
SOURCE_DATA_DIR = os.getenv("SOURCE_DATA_DIR", "data")
SOURCE_FILE = os.getenv("SOURCE_FILE", "sample_sales.csv")

# ETL Schedule
REFRESH_INTERVAL_MINUTES = int(os.getenv("REFRESH_INTERVAL_MINUTES", "15"))
BUSINESS_HOURS_START = int(os.getenv("BUSINESS_HOURS_START", "8"))  # 8 AM
BUSINESS_HOURS_END = int(os.getenv("BUSINESS_HOURS_END", "20"))     # 8 PM

# Data Validation Thresholds
MAX_NULL_PERCENTAGE = 5.0       # Fail if >5% nulls in critical columns
MIN_EXPECTED_ROWS = 100         # Minimum rows expected per batch
MAX_UNIT_PRICE = 50000          # Sanity check for unit prices
MIN_UNIT_PRICE = 0.01

# Logging
LOG_DIR = os.getenv("LOG_DIR", "logs")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
