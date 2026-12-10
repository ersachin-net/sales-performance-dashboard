"""Generate a realistic Kaggle-style Retail & E-Commerce CSV with deterministic anomalies.

This script creates `data/raw/kaggle_retail_sales.csv` containing 5,000+ clean base
transactions across 24 months (2024-01 to 2025-12), 4 regions, 4 product categories,
and 24 SKUs, plus intentional edge cases to verify all key test cases:
  - Null critical & non-critical values
  - Exact duplicate order line items
  - Negative amounts (both legitimate customer returns and invalid negative prices)
  - Malformed date formats & impossible calendar dates
  - Currency-formatted strings ("$1,249.50")
  - Unstandardized region names (" west ", "WEST", "W.", "east", "south-region")
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_OUTPUT = BASE_DIR / "data" / "raw" / "kaggle_retail_sales.csv"

PRODUCTS = [
    # (product_id, product_name, category, sub_category, unit_price, unit_cost)
    ("PROD-1001", "ProBook 15 Ultra Laptop", "Technology", "Laptops", 1199.00, 840.00),
    ("PROD-1002", "UltraWide 34 Curved Monitor", "Technology", "Monitors", 649.00, 440.00),
    ("PROD-1003", "NoiseCancel Pro Headphones", "Technology", "Audio", 299.00, 175.00),
    ("PROD-1004", "SmartHome Hub Max", "Technology", "Smart Devices", 189.00, 110.00),
    ("PROD-1005", "4K Action Camera X", "Technology", "Cameras", 399.00, 245.00),
    ("PROD-1006", "Mechanical Tactile Keyboard", "Technology", "Accessories", 149.00, 78.00),
    ("PROD-2001", "ErgoFlex Executive Chair", "Furniture", "Chairs", 489.00, 310.00),
    ("PROD-2002", "Standing Desk Pro 60in", "Furniture", "Desks", 599.00, 390.00),
    ("PROD-2003", "Modular Oak Bookcase", "Furniture", "Storage", 329.00, 210.00),
    ("PROD-2004", "Acoustic Lounge Sofa", "Furniture", "Seating", 899.00, 610.00),
    ("PROD-2005", "LED Architect Task Lamp", "Furniture", "Lighting", 89.00, 44.00),
    ("PROD-2006", "Conference Glass Table", "Furniture", "Tables", 749.00, 505.00),
    ("PROD-3001", "LaserJet Toner Value Pack", "Office Supplies", "Consumables", 129.00, 62.00),
    ("PROD-3002", "HeavyDuty Paper Shredder", "Office Supplies", "Machines", 219.00, 132.00),
    ("PROD-3003", "Premium Gel Pen Box (24ct)", "Office Supplies", "Writing", 28.00, 11.00),
    ("PROD-3004", "Thermal Label Printer", "Office Supplies", "Machines", 179.00, 102.00),
    ("PROD-3005", "Eco Recycled Copy Paper Case", "Office Supplies", "Paper", 54.00, 29.00),
    ("PROD-3006", "Executive Leather Binder", "Office Supplies", "Binders", 42.00, 18.00),
    ("PROD-4001", "Merino All-Weather Jacket", "Apparel", "Outerwear", 229.00, 118.00),
    ("PROD-4002", "AeroStride Running Shoes", "Apparel", "Footwear", 159.00, 82.00),
    ("PROD-4003", "Commuter Tech Backpack", "Apparel", "Bags", 139.00, 66.00),
    ("PROD-4004", "Organic Cotton Polo", "Apparel", "Tops", 68.00, 28.00),
    ("PROD-4005", "Travel Compression Socks", "Apparel", "Accessories", 24.00, 8.50),
    ("PROD-4006", "Waterproof Trail Boots", "Apparel", "Footwear", 189.00, 98.00),
]

GEOGRAPHY = {
    "West": [
        ("California", "Los Angeles"),
        ("California", "San Francisco"),
        ("Washington", "Seattle"),
        ("Oregon", "Portland"),
    ],
    "East": [
        ("New York", "New York City"),
        ("Massachusetts", "Boston"),
        ("Pennsylvania", "Philadelphia"),
        ("New Jersey", "Newark"),
    ],
    "Central": [
        ("Illinois", "Chicago"),
        ("Texas", "Austin"),
        ("Texas", "Dallas"),
        ("Minnesota", "Minneapolis"),
    ],
    "South": [
        ("Florida", "Miami"),
        ("Georgia", "Atlanta"),
        ("North Carolina", "Charlotte"),
        ("Tennessee", "Nashville"),
    ],
}

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
CHANNELS = ["Online", "In-Store", "Mobile App"]

# Weights create realistic regional and seasonal variation
REGION_WEIGHTS = {"West": 0.33, "East": 0.29, "Central": 0.21, "South": 0.17}
CHANNEL_WEIGHTS = [0.54, 0.27, 0.19]


def _seasonal_multiplier(month: int) -> float:
    """Q4 holiday peak and mild Q3 back-to-school lift."""
    return {
        1: 0.78, 2: 0.80, 3: 0.92, 4: 0.95,
        5: 1.00, 6: 1.05, 7: 0.98, 8: 1.08,
        9: 1.10, 10: 1.15, 11: 1.38, 12: 1.52,
    }[month]


def generate_dataset(output_path: Path = RAW_OUTPUT, seed: int = 42, target_clean_rows: int = 5000) -> Path:
    rng = random.Random(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Build 200 customers
    customers = [
        (
            f"CUST-{1000 + i}",
            f"Customer {1000 + i}",
            rng.choice(SEGMENTS),
        )
        for i in range(1, 201)
    ]

    start_date = date(2024, 1, 1)
    total_days = 730  # 2024-01-01 to 2025-12-30

    headers = [
        "order_id",
        "line_item_no",
        "order_date",
        "customer_id",
        "customer_name",
        "segment",
        "sales_channel",
        "region",
        "country",
        "state_province",
        "city",
        "product_id",
        "product_name",
        "category",
        "sub_category",
        "quantity",
        "unit_price",
        "discount_pct",
        "sales_amount",
        "cost_amount",
        "profit_amount",
        "order_status",
    ]

    rows: list[list[str]] = []
    regions_list = list(REGION_WEIGHTS.keys())
    region_probs = list(REGION_WEIGHTS.values())

    # Generate clean base orders (approx 3,600 orders -> ~5,000 lines)
    order_seq = 10000
    while len(rows) < target_clean_rows:
        order_seq += 1
        # Sample date biased by seasonal multiplier
        while True:
            cand_date = start_date + timedelta(days=rng.randint(0, total_days))
            if rng.random() < _seasonal_multiplier(cand_date.month) / 1.55:
                break

        # 2025 grows ~14% over 2024 by slightly more items/higher value
        order_id = f"ORD-{cand_date.year}-{order_seq}"
        cust_id, cust_name, segment = rng.choice(customers)
        channel = rng.choices(CHANNELS, weights=CHANNEL_WEIGHTS, k=1)[0]
        region = rng.choices(regions_list, weights=region_probs, k=1)[0]
        state_prov, city = rng.choice(GEOGRAPHY[region])

        num_lines = rng.choices([1, 2, 3], weights=[0.65, 0.25, 0.10], k=1)[0]
        chosen_products = rng.sample(PRODUCTS, k=num_lines)

        for idx, prod in enumerate(chosen_products, start=1):
            prod_id, prod_name, cat, sub_cat, unit_price, unit_cost = prod
            qty = rng.choices([1, 2, 3, 4, 5], weights=[0.45, 0.28, 0.14, 0.08, 0.05], k=1)[0]
            discount = rng.choices([0.0, 0.05, 0.10, 0.15, 0.20], weights=[0.50, 0.20, 0.15, 0.10, 0.05], k=1)[0]

            gross = qty * unit_price
            net_sales = round(gross * (1.0 - discount), 2)
            cost = round(qty * unit_cost, 2)
            profit = round(net_sales - cost, 2)

            # ~3.2% legitimate customer returns
            is_return = rng.random() < 0.032
            if is_return:
                status = "Returned"
                net_sales_str = f"{-net_sales:.2f}"
                cost_str = f"{-cost:.2f}"
                profit_str = f"{-profit:.2f}"
                qty_str = str(-qty)
            else:
                status = "Completed"
                net_sales_str = f"{net_sales:.2f}"
                cost_str = f"{cost:.2f}"
                profit_str = f"{profit:.2f}"
                qty_str = str(qty)

            # Occasionally format clean rows with messy but recoverable Kaggle formatting
            date_roll = rng.random()
            if date_roll < 0.04:
                date_str = cand_date.strftime("%m/%d/%Y")
            elif date_roll < 0.07:
                date_str = cand_date.strftime("%d-%b-%Y")
            else:
                date_str = cand_date.strftime("%Y-%m-%d")

            region_str = region
            if rng.random() < 0.03:
                region_str = rng.choice([f" {region.lower()} ", region.upper(), f"{region} "])

            sales_display = f"${net_sales_str}" if (not is_return and rng.random() < 0.025) else net_sales_str

            rows.append([
                order_id,
                str(idx),
                date_str,
                cust_id,
                cust_name,
                segment,
                channel,
                region_str,
                "United States",
                state_prov,
                city,
                prod_id,
                prod_name,
                cat,
                sub_cat,
                qty_str,
                f"{unit_price:.2f}",
                f"{discount:.2f}",
                sales_display,
                cost_str,
                profit_str,
                status,
            ])

    # --- Inject Explicit Key Test-Case Anomalies (tracked deterministically) ---
    # 1. Exact duplicate rows (15 duplicates of existing valid rows)
    for dup_idx in range(15):
        rows.append(list(rows[dup_idx * 17]))

    # 2. Null critical fields (8 rows: missing order_id, order_date, product_id, or sales_amount)
    null_cases = [
        ("", "1", "2025-03-14", "CUST-1001", "Customer 1001", "Consumer", "Online", "West", "United States", "California", "Los Angeles", "PROD-1001", "ProBook 15 Ultra Laptop", "Technology", "Laptops", "1", "1199.00", "0.00", "1199.00", "840.00", "359.00", "Completed"),
        ("ORD-2025-99001", "1", "", "CUST-1002", "Customer 1002", "Corporate", "Online", "East", "United States", "New York", "New York City", "PROD-1002", "UltraWide 34 Curved Monitor", "Technology", "Monitors", "1", "649.00", "0.00", "649.00", "440.00", "209.00", "Completed"),
        ("ORD-2025-99002", "1", "2025-04-11", "CUST-1003", "Customer 1003", "Consumer", "In-Store", "Central", "United States", "Illinois", "Chicago", "", "Standing Desk Pro 60in", "Furniture", "Desks", "1", "599.00", "0.00", "599.00", "390.00", "209.00", "Completed"),
        ("ORD-2025-99003", "1", "2025-05-19", "CUST-1004", "Customer 1004", "Home Office", "Mobile App", "South", "United States", "Florida", "Miami", "PROD-2001", "ErgoFlex Executive Chair", "Furniture", "Chairs", "2", "489.00", "0.00", "", "620.00", "0.00", "Completed"),
    ]
    rows.extend([list(r) for r in null_cases * 2])

    # 3. Null non-critical customer fields (6 rows - should be imputed and kept!)
    for i in range(6):
        rows.append([
            f"ORD-2025-9910{i}", "1", "2025-06-15", "", "", "Consumer", "Online",
            "West", "United States", "Washington", "Seattle", "PROD-1003",
            "NoiseCancel Pro Headphones", "Technology", "Audio", "1",
            "299.00", "0.00", "299.00", "175.00", "124.00", "Completed",
        ])

    # 4. Invalid negative amounts on Completed orders (not marked as Returned -> quarantine!)
    for i in range(6):
        rows.append([
            f"ORD-2025-9920{i}", "1", "2025-07-20", "CUST-1010", "Customer 1010",
            "Corporate", "Online", "East", "United States", "Massachusetts", "Boston",
            "PROD-2002", "Standing Desk Pro 60in", "Furniture", "Desks", "1",
            "-599.00", "0.00", "-599.00", "390.00", "-989.00", "Completed",
        ])

    # 5. Malformed / impossible dates (5 rows -> quarantine!)
    bad_dates = ["2025-02-30", "13/45/2025", "not-a-date", "2025-99-01", "99-Xyz-2025"]
    for i, bad_d in enumerate(bad_dates):
        rows.append([
            f"ORD-2025-9930{i}", "1", bad_d, "CUST-1020", "Customer 1020",
            "Consumer", "In-Store", "Central", "United States", "Texas", "Austin",
            "PROD-3002", "HeavyDuty Paper Shredder", "Office Supplies", "Machines", "1",
            "219.00", "0.00", "219.00", "132.00", "87.00", "Completed",
        ])

    # 6. Malformed numeric / currency errors (4 rows -> quarantine!)
    bad_amounts = ["N/A", "USD --", "12.34.56", "ERROR"]
    for i, bad_amt in enumerate(bad_amounts):
        rows.append([
            f"ORD-2025-9940{i}", "1", "2025-08-14", "CUST-1030", "Customer 1030",
            "Home Office", "Online", "South", "United States", "Georgia", "Atlanta",
            "PROD-4001", "Merino All-Weather Jacket", "Apparel", "Outerwear", "1",
            "229.00", "0.00", bad_amt, "118.00", "111.00", "Completed",
        ])

    # 7. Dirty region aliases that MUST normalize cleanly for Region Slicer
    dirty_regions = [
        (" w. ", "West", "California", "San Francisco"),
        ("WEST", "West", "Oregon", "Portland"),
        ("east ", "East", "New York", "New York City"),
        (" central", "Central", "Texas", "Dallas"),
        ("SOUTH-US", "South", "North Carolina", "Charlotte"),
    ]
    for i, (dirty_reg, _, st, ct) in enumerate(dirty_regions):
        rows.append([
            f"ORD-2025-9950{i}", "1", "2025-09-10", "CUST-1040", "Customer 1040",
            "Consumer", "Online", dirty_reg, "United States", st, ct,
            "PROD-1006", "Mechanical Tactile Keyboard", "Technology", "Accessories", "2",
            "149.00", "0.00", "$298.00", "156.00", "142.00", "Completed",
        ])

    rng.shuffle(rows)

    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        writer.writerows(rows)

    return output_path


if __name__ == "__main__":
    out = generate_dataset()
    print(f"Generated Kaggle-style retail CSV at: {out}")
