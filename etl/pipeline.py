"""Pipeline orchestrator — runs the full ETL process with logging and scheduling."""

import sys
import time
from datetime import datetime
from pathlib import Path
from loguru import logger

from .config import (
    LOG_DIR, LOG_LEVEL, REFRESH_INTERVAL_MINUTES,
    BUSINESS_HOURS_START, BUSINESS_HOURS_END
)
from .extract import extract_from_csv
from .transform import validate_data, transform_sales, build_dimension_tables
from .load import load_star_schema


def setup_logging():
    """Configure loguru logging with file and console outputs."""
    log_path = Path(LOG_DIR)
    log_path.mkdir(exist_ok=True)
    
    logger.remove()  # Remove default handler
    logger.add(sys.stdout, level=LOG_LEVEL, format="{time:HH:mm:ss} | {level:<7} | {message}")
    logger.add(
        log_path / "etl_{time:YYYY-MM-DD}.log",
        level="DEBUG",
        rotation="1 day",
        retention="7 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level:<7} | {module}:{function}:{line} | {message}"
    )


def run_pipeline(source_file: str = None) -> dict:
    """Execute the full ETL pipeline.
    
    Steps:
        1. Extract raw data from source
        2. Validate data quality
        3. Transform and enrich
        4. Build dimension tables
        5. Load to data warehouse
    
    Args:
        source_file: Optional source filename override.
    
    Returns:
        Dictionary with pipeline execution stats.
    """
    setup_logging()
    start_time = time.time()
    
    logger.info("=" * 60)
    logger.info("SmartSales ETL Pipeline — Starting")
    logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    stats = {"status": "running", "start_time": datetime.now().isoformat()}
    
    try:
        # Step 1: Extract
        logger.info("[1/5] Extracting data...")
        raw_df = extract_from_csv(source_file)
        stats["rows_extracted"] = len(raw_df)
        
        # Step 2: Validate
        logger.info("[2/5] Validating data quality...")
        valid_df = validate_data(raw_df)
        stats["rows_after_validation"] = len(valid_df)
        stats["rows_rejected"] = stats["rows_extracted"] - stats["rows_after_validation"]
        
        # Step 3: Transform
        logger.info("[3/5] Transforming data...")
        transformed_df = transform_sales(valid_df)
        stats["rows_transformed"] = len(transformed_df)
        
        # Step 4: Build dimensions
        logger.info("[4/5] Building dimension tables...")
        dimensions = build_dimension_tables(transformed_df)
        stats["dimensions"] = {name: len(df) for name, df in dimensions.items()}
        
        # Step 5: Load
        logger.info("[5/5] Loading to data warehouse...")
        load_results = load_star_schema(transformed_df, dimensions)
        stats["rows_loaded"] = load_results
        
        # Summary
        elapsed = time.time() - start_time
        stats["status"] = "success"
        stats["elapsed_seconds"] = round(elapsed, 2)
        
        logger.info("=" * 60)
        logger.info(f"Pipeline COMPLETE in {elapsed:.1f}s")
        logger.info(f"  Extracted:   {stats['rows_extracted']:,} rows")
        logger.info(f"  Validated:   {stats['rows_after_validation']:,} rows ({stats['rows_rejected']} rejected)")
        logger.info(f"  Loaded:      {sum(load_results.values()):,} total rows to {len(load_results)} tables")
        logger.info("=" * 60)
        
    except Exception as e:
        stats["status"] = "failed"
        stats["error"] = str(e)
        logger.error(f"Pipeline FAILED: {e}")
        raise
    
    return stats


def run_scheduled():
    """Run pipeline on schedule during business hours."""
    import schedule
    
    setup_logging()
    logger.info(f"Scheduler started — refreshing every {REFRESH_INTERVAL_MINUTES} min "
                f"({BUSINESS_HOURS_START}:00–{BUSINESS_HOURS_END}:00)")
    
    def job():
        hour = datetime.now().hour
        if BUSINESS_HOURS_START <= hour < BUSINESS_HOURS_END:
            logger.info("Scheduled refresh triggered")
            run_pipeline()
        else:
            logger.debug("Outside business hours — skipping refresh")
    
    schedule.every(REFRESH_INTERVAL_MINUTES).minutes.do(job)
    
    # Run once immediately
    job()
    
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    run_pipeline()
