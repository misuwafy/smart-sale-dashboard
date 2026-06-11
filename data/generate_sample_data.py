"""Generate realistic sample sales data for the SmartSales dashboard."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_RECORDS = 15000
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2026, 5, 31)

# Product catalog
PRODUCTS = {
    "Electronics": {
        "products": ["Laptop Pro 15", "Wireless Mouse", "USB-C Hub", "Bluetooth Speaker", 
                     "4K Monitor", "Mechanical Keyboard", "Webcam HD", "Power Bank 20K",
                     "Noise-Cancel Headphones", "Smart Watch Pro"],
        "price_range": (25, 1500),
        "margin_range": (15, 35)
    },
    "Office Supplies": {
        "products": ["A4 Paper Bundle", "Ink Cartridge Set", "Desk Organizer", "Whiteboard Markers",
                     "Sticky Notes Pack", "Filing Cabinet", "Desk Lamp LED", "Ergonomic Chair"],
        "price_range": (5, 350),
        "margin_range": (25, 50)
    },
    "Software": {
        "products": ["Cloud Suite Annual", "Security Pro License", "Project Manager Pro",
                     "Design Studio", "Analytics Dashboard", "CRM Enterprise", "Backup Solution"],
        "price_range": (50, 500),
        "margin_range": (60, 85)
    },
    "Accessories": {
        "products": ["Phone Case Premium", "Screen Protector", "Laptop Bag", "Cable Kit",
                     "Mouse Pad XL", "Webcam Cover", "USB Flash 128GB", "HDMI Cable 2m"],
        "price_range": (8, 80),
        "margin_range": (40, 65)
    },
    "Networking": {
        "products": ["WiFi Router AX", "Ethernet Switch 8-Port", "Cat6 Cable 10m",
                     "WiFi Extender", "Network Adapter", "VPN Router"],
        "price_range": (30, 300),
        "margin_range": (20, 40)
    }
}

# Regions and cities
REGIONS = {
    "North": ["Delhi", "Chandigarh", "Jaipur", "Lucknow"],
    "South": ["Bangalore", "Chennai", "Hyderabad", "Kochi"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
    "East": ["Kolkata", "Bhubaneswar", "Patna", "Guwahati"],
    "Central": ["Indore", "Bhopal", "Nagpur", "Raipur"]
}

# Channels
CHANNELS = ["Online", "Retail Store", "Distributor", "Corporate Direct"]
CHANNEL_WEIGHTS = [0.40, 0.25, 0.20, 0.15]

# Customer segments
CUSTOMER_SEGMENTS = ["Enterprise", "SMB", "Consumer", "Government"]
SEGMENT_WEIGHTS = [0.15, 0.30, 0.45, 0.10]

# Customer names (Indian business context)
CUSTOMER_NAMES = [
    "TechCorp Solutions", "InnoSys Private Ltd", "DataWorks India",
    "Quantum IT Services", "Atlas Enterprises", "Prime Digital",
    "NexGen Consulting", "Vertex Systems", "Brightpath Solutions",
    "Meridian Tech", "Spark Innovations", "Pinnacle Group",
    "Horizon IT", "Summit Business", "Crystal Computing",
    "Fusion Technologies", "Apex Global", "Stellar Systems",
    "Nova Infotech", "Zenith Solutions", "Cobalt Digital",
    "Prism Enterprises", "Orbit Tech", "Synergy Business",
    "Blueprint IT", "Core Systems", "Digital Frontier",
    "EdgePoint Solutions", "Matrix Technologies", "Pacific Data",
    "Rahul K.", "Priya S.", "Amit T.", "Neha G.", "Rajesh M.",
    "Sneha P.", "Vikram R.", "Anita D.", "Suresh N.", "Meera L."
]


def generate_date(start: datetime, end: datetime) -> datetime:
    """Generate a random date with seasonal weighting (higher in Q4 and Q1)."""
    delta = (end - start).days
    day_offset = random.randint(0, delta)
    date = start + timedelta(days=day_offset)
    
    # Seasonal boost: higher probability for Q4 (Oct-Dec) and March
    month = date.month
    if month in [10, 11, 12]:  # Festival/year-end season
        if random.random() < 0.3:  # 30% chance of extra sale
            return date
    return date


def generate_record(record_id: int) -> dict:
    """Generate a single sales record."""
    # Pick category with weighting (Electronics dominant)
    category = random.choices(
        list(PRODUCTS.keys()),
        weights=[0.30, 0.20, 0.20, 0.15, 0.15]
    )[0]
    
    product_info = PRODUCTS[category]
    product_name = random.choice(product_info["products"])
    
    # Price with some natural variation
    base_price = random.uniform(*product_info["price_range"])
    unit_price = round(base_price * random.uniform(0.9, 1.1), 2)
    
    # Cost price based on margin range
    margin = random.uniform(*product_info["margin_range"]) / 100
    cost_price = round(unit_price * (1 - margin), 2)
    
    # Quantity (bulk orders for Corporate, smaller for Consumer)
    channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]
    if channel == "Corporate Direct":
        quantity = random.choices([1, 2, 5, 10, 20, 50], weights=[0.1, 0.2, 0.3, 0.2, 0.15, 0.05])[0]
    elif channel == "Distributor":
        quantity = random.choices([5, 10, 20, 50, 100], weights=[0.2, 0.3, 0.25, 0.15, 0.1])[0]
    else:
        quantity = random.choices([1, 2, 3, 5], weights=[0.5, 0.25, 0.15, 0.1])[0]
    
    # Region and city
    region = random.choices(
        list(REGIONS.keys()),
        weights=[0.25, 0.30, 0.25, 0.10, 0.10]
    )[0]
    city = random.choice(REGIONS[region])
    
    # Discount (0-15%, higher for bulk/corporate)
    if channel == "Corporate Direct" and quantity >= 10:
        discount_pct = random.uniform(5, 15)
    elif quantity >= 5:
        discount_pct = random.uniform(2, 8)
    else:
        discount_pct = random.choices([0, 2, 5, 10], weights=[0.5, 0.25, 0.15, 0.1])[0]
    
    # Customer
    customer_name = random.choice(CUSTOMER_NAMES)
    customer_segment = random.choices(CUSTOMER_SEGMENTS, weights=SEGMENT_WEIGHTS)[0]
    
    # Date
    order_date = generate_date(START_DATE, END_DATE)
    
    return {
        "order_id": f"ORD-{record_id:06d}",
        "order_date": order_date.strftime("%Y-%m-%d"),
        "product_name": product_name,
        "category": category,
        "region": region,
        "city": city,
        "customer_name": customer_name,
        "customer_segment": customer_segment,
        "channel": channel,
        "quantity": quantity,
        "unit_price": unit_price,
        "cost_price": cost_price,
        "discount_pct": round(discount_pct, 2)
    }


def main():
    """Generate sample dataset and save to CSV."""
    print(f"Generating {NUM_RECORDS:,} sample sales records...")
    
    records = [generate_record(i + 1) for i in range(NUM_RECORDS)]
    df = pd.DataFrame(records)
    
    # Sort by date
    df = df.sort_values("order_date").reset_index(drop=True)
    
    # Save to CSV
    output_path = "data/sample_sales.csv"
    df.to_csv(output_path, index=False)
    
    # Summary stats
    df["total_revenue"] = df["quantity"] * df["unit_price"]
    print(f"\n{'='*50}")
    print(f"Sample Data Generated Successfully!")
    print(f"{'='*50}")
    print(f"  Records:          {len(df):,}")
    print(f"  Date Range:       {df['order_date'].min()} to {df['order_date'].max()}")
    print(f"  Total Revenue:    ₹{df['total_revenue'].sum():,.2f}")
    print(f"  Categories:       {df['category'].nunique()}")
    print(f"  Products:         {df['product_name'].nunique()}")
    print(f"  Regions:          {df['region'].nunique()}")
    print(f"  Cities:           {df['city'].nunique()}")
    print(f"  Customers:        {df['customer_name'].nunique()}")
    print(f"  Channels:         {df['channel'].nunique()}")
    print(f"  Saved to:         {output_path}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
