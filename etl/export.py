"""Export module — generates PDF and Excel reports for stakeholder distribution."""

import pandas as pd
from pathlib import Path
from datetime import datetime
from sqlalchemy import create_engine, text
from loguru import logger
from .config import DB_CONNECTION_STRING


def export_to_excel(output_dir: str = "exports") -> str:
    """Export key analytics views to a formatted Excel workbook.
    
    Creates a multi-sheet workbook with:
        - Executive Summary (KPIs)
        - Revenue Trends (monthly)
        - Top Products
        - Regional Performance
    
    Returns:
        Path to the generated Excel file.
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_path / f"SmartSales_Report_{timestamp}.xlsx"
    
    engine = create_engine(DB_CONNECTION_STRING)
    
    logger.info("Generating Excel report...")
    
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        # Executive Summary
        kpi_df = pd.read_sql("""
            SELECT year, month, 
                   COUNT(DISTINCT order_id) AS total_orders,
                   SUM(quantity) AS units_sold,
                   ROUND(SUM(net_revenue), 2) AS revenue,
                   ROUND(SUM(profit), 2) AS profit,
                   ROUND(AVG(margin_pct), 2) AS avg_margin
            FROM fact_sales
            GROUP BY year, month
            ORDER BY year, month
        """, engine)
        kpi_df.to_excel(writer, sheet_name="Executive Summary", index=False)
        
        # Top Products
        products_df = pd.read_sql("""
            SELECT product_name, category,
                   SUM(quantity) AS total_units,
                   ROUND(SUM(net_revenue), 2) AS revenue,
                   ROUND(SUM(profit), 2) AS profit,
                   ROUND(AVG(margin_pct), 2) AS avg_margin
            FROM fact_sales
            GROUP BY product_name, category
            ORDER BY revenue DESC
            LIMIT 20
        """, engine)
        products_df.to_excel(writer, sheet_name="Top Products", index=False)
        
        # Regional Performance
        region_df = pd.read_sql("""
            SELECT region, city,
                   COUNT(DISTINCT order_id) AS orders,
                   SUM(quantity) AS units,
                   ROUND(SUM(net_revenue), 2) AS revenue,
                   ROUND(SUM(profit), 2) AS profit
            FROM fact_sales
            GROUP BY region, city
            ORDER BY revenue DESC
        """, engine)
        region_df.to_excel(writer, sheet_name="Regional Performance", index=False)
        
        # Monthly Trends
        trends_df = pd.read_sql("""
            SELECT year, month, quarter,
                   ROUND(SUM(net_revenue), 2) AS revenue,
                   ROUND(SUM(profit), 2) AS profit,
                   SUM(quantity) AS units,
                   COUNT(DISTINCT order_id) AS orders
            FROM fact_sales
            GROUP BY year, month, quarter
            ORDER BY year, month
        """, engine)
        trends_df.to_excel(writer, sheet_name="Monthly Trends", index=False)
    
    engine.dispose()
    logger.info(f"Excel report exported: {filename}")
    return str(filename)


if __name__ == "__main__":
    from .pipeline import setup_logging
    setup_logging()
    path = export_to_excel()
    print(f"Report saved to: {path}")
