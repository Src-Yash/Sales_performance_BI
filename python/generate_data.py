"""
generate_data.py
----------------
Generates a realistic synthetic sales dataset for the Sales Performance
Dashboard project.

The raw dataset intentionally contains:
  - Duplicate rows (~2 %)
  - Missing values in several columns (~3 %)
  - Mixed date formats
  - Negative quantities / prices (invalid records for cleaning demo)
  - Inconsistent category / region naming (extra spaces, mixed case)
  - Whitespace in string fields

Usage:
    python generate_data.py

Output:
    data/raw/sales_raw.csv   (~1 500 records before duplication)
"""

import random
import string
import csv
import os
import sys
from pathlib import Path
from datetime import date, timedelta

# ---------------------------------------------------------------------------
# Allow running from any working directory
# ---------------------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).parent))
from utils import get_logger, ensure_dirs, raw_csv_path, section_header

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Seed for reproducibility
# ---------------------------------------------------------------------------
random.seed(42)

# ---------------------------------------------------------------------------
# Reference data — realistic Indian retail context
# ---------------------------------------------------------------------------
CATEGORIES = {
    "Electronics":   ["Smartphone", "Laptop", "Tablet", "Smartwatch", "Earphones",
                       "Bluetooth Speaker", "Power Bank", "USB Hub", "Webcam", "Monitor"],
    "Clothing":      ["Men's T-Shirt", "Women's Kurti", "Jeans", "Formal Shirt",
                       "Jacket", "Saree", "Leggings", "Sports Shorts", "Winter Coat", "Dupatta"],
    "Home & Kitchen":["Mixer Grinder", "Pressure Cooker", "Non-Stick Pan", "Water Purifier",
                       "Air Fryer", "Dinner Set", "Bedsheet Set", "Curtain Pair",
                       "Storage Box", "Wall Clock"],
    "Books":         ["Data Science Handbook", "Python Crash Course", "Business Analytics",
                       "SQL Pocket Guide", "Machine Learning A-Z", "Statistics Textbook",
                       "Power BI Guide", "Excel Mastery", "Database Design", "AI Fundamentals"],
    "Sports & Fitness": ["Yoga Mat", "Resistance Bands", "Dumbbell Set", "Skipping Rope",
                          "Cricket Bat", "Football", "Badminton Racket", "Cycling Helmet",
                          "Running Shoes", "Water Bottle"],
    "Groceries":     ["Basmati Rice 5kg", "Toor Dal 1kg", "Mustard Oil 1L",
                       "Whole Wheat Flour 5kg", "Green Tea 100g", "Almonds 500g",
                       "Cashews 250g", "Honey 500g", "Olive Oil 500ml", "Oats 1kg"],
}

REGIONS = ["North", "South", "East", "West", "Central"]

PAYMENT_METHODS = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery"]

# Indian customer first + last names
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Ananya", "Priya", "Rahul", "Sneha", "Ravi",
    "Kavya", "Arjun", "Pooja", "Suresh", "Meera", "Rohit", "Divya", "Amit",
    "Neha", "Vijay", "Sunita", "Karan", "Deepa", "Nikhil", "Anjali", "Sanjay",
    "Ritika", "Mohit", "Swati", "Ajay", "Rekha", "Gaurav",
]
LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Singh", "Kumar", "Gupta", "Joshi", "Mehta",
    "Nair", "Pillai", "Reddy", "Rao", "Iyer", "Chopra", "Malhotra", "Agarwal",
    "Banerjee", "Das", "Pandey", "Tiwari",
]

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def random_date(start: date, end: date) -> date:
    """Return a random date between start and end (inclusive)."""
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def format_date_randomly(d: date) -> str:
    """Return date in one of several formats to simulate messy data."""
    formats = [
        "%Y-%m-%d",   # ISO — standard
        "%d/%m/%Y",   # Indian / UK style
        "%m-%d-%Y",   # US style
        "%d-%b-%Y",   # e.g. 15-Jan-2024
    ]
    return d.strftime(random.choice(formats))


def generate_product_id(category: str, index: int) -> str:
    prefix = "".join(w[0] for w in category.split())[:3].upper()
    return f"{prefix}{index:04d}"


def generate_customer_id(index: int) -> str:
    return f"CUST{index:04d}"


def unit_price_for_category(category: str) -> float:
    """Return a realistic price range per category (Indian ₹)."""
    ranges = {
        "Electronics":        (500,  80000),
        "Clothing":           (200,   5000),
        "Home & Kitchen":     (300,  15000),
        "Books":              (150,   1200),
        "Sports & Fitness":   (200,  10000),
        "Groceries":          (50,    1000),
    }
    lo, hi = ranges.get(category, (100, 5000))
    return round(random.uniform(lo, hi), 2)


# ---------------------------------------------------------------------------
# Intentional data-quality issues
# ---------------------------------------------------------------------------
INCONSISTENT_CATEGORIES = {
    "Electronics":      ["electronics", "ELECTRONICS", " Electronics", "electronic"],
    "Clothing":         ["clothing", "CLOTHING", "Clothings", " clothing "],
    "Home & Kitchen":   ["home & kitchen", "Home&Kitchen", " Home & Kitchen", "HOME & KITCHEN"],
    "Books":            ["books", "BOOKS", " Books"],
    "Sports & Fitness": ["Sports", "sports & fitness", "SPORTS & FITNESS", "sports"],
    "Groceries":        ["groceries", "GROCERIES", " Groceries"],
}

INCONSISTENT_REGIONS = {
    "North":   ["north", "NORTH", " North "],
    "South":   ["south", "SOUTH", "South "],
    "East":    ["east", "EAST", " East"],
    "West":    ["west", "WEST", "West "],
    "Central": ["central", "CENTRAL", " Central"],
}


def messy_category(cat: str) -> str:
    """With 15 % probability return a messy variant of the category name."""
    if random.random() < 0.15:
        return random.choice(INCONSISTENT_CATEGORIES[cat])
    return cat


def messy_region(region: str) -> str:
    """With 15 % probability return a messy variant of the region name."""
    if random.random() < 0.15:
        return random.choice(INCONSISTENT_REGIONS[region])
    return region


# ---------------------------------------------------------------------------
# Main generation logic
# ---------------------------------------------------------------------------

def generate_base_records(n: int = 1500) -> list[dict]:
    """Generate n clean base records."""
    start_date = date(2023, 1, 1)
    end_date   = date(2024, 12, 31)

    # Build a fixed pool of customers (300 unique customers)
    num_customers = 300
    customer_pool = [
        {
            "customer_id":   generate_customer_id(i),
            "customer_name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "region":        random.choice(REGIONS),
        }
        for i in range(1, num_customers + 1)
    ]

    # Build a fixed pool of products
    product_pool = []
    prod_idx = 1
    for category, products in CATEGORIES.items():
        for product_name in products:
            product_pool.append({
                "product_id":   generate_product_id(category, prod_idx),
                "product_name": product_name,
                "category":     category,
                "unit_price":   unit_price_for_category(category),
            })
            prod_idx += 1

    records = []
    for order_num in range(1, n + 1):
        order_id  = f"ORD{order_num:05d}"
        cust      = random.choice(customer_pool)
        prod      = random.choice(product_pool)
        order_dt  = random_date(start_date, end_date)
        quantity  = random.randint(1, 10)
        discount  = round(random.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20, 0.25]), 2)
        payment   = random.choice(PAYMENT_METHODS)

        records.append({
            "OrderID":        order_id,
            "OrderDate":      format_date_randomly(order_dt),
            "CustomerID":     cust["customer_id"],
            "CustomerName":   cust["customer_name"],
            "ProductID":      prod["product_id"],
            "ProductName":    prod["product_name"],
            "Category":       messy_category(prod["category"]),
            "Region":         messy_region(cust["region"]),
            "Quantity":       quantity,
            "UnitPrice":      prod["unit_price"],
            "Discount":       discount,
            "PaymentMethod":  payment,
        })

    return records


def inject_data_quality_issues(records: list[dict]) -> list[dict]:
    """
    Inject realistic data-quality problems into the record list.

    Issues introduced:
      1. Missing values in CustomerName, Region, Quantity, UnitPrice, Discount
      2. Negative quantities  (~1 %)
      3. Negative prices      (~0.5 %)
      4. Duplicate rows       (~2 %)
      5. Extra whitespace in CustomerName / ProductName
    """
    n = len(records)
    noisy = list(records)   # shallow copy

    # -- 1. Missing values ---------------------------------------------------
    missing_fields = ["CustomerName", "Region", "Quantity", "UnitPrice", "Discount"]
    for field in missing_fields:
        indices = random.sample(range(n), k=int(n * 0.015))   # 1.5 % per field
        for i in indices:
            noisy[i] = dict(noisy[i])   # make a copy before mutating
            noisy[i][field] = ""

    # -- 2. Negative quantities ----------------------------------------------
    for i in random.sample(range(n), k=int(n * 0.01)):
        noisy[i] = dict(noisy[i])
        noisy[i]["Quantity"] = -abs(int(noisy[i]["Quantity"] or 1))

    # -- 3. Negative prices --------------------------------------------------
    for i in random.sample(range(n), k=int(n * 0.005)):
        noisy[i] = dict(noisy[i])
        noisy[i]["UnitPrice"] = -abs(float(noisy[i]["UnitPrice"] or 100))

    # -- 4. Extra whitespace in names ----------------------------------------
    for i in random.sample(range(n), k=int(n * 0.05)):
        noisy[i] = dict(noisy[i])
        name = noisy[i].get("CustomerName", "")
        if name:
            noisy[i]["CustomerName"] = "  " + name + "  "

    # -- 5. Duplicate rows (~2 %) --------------------------------------------
    num_dupes = int(n * 0.02)
    dupes = [dict(random.choice(noisy)) for _ in range(num_dupes)]
    noisy.extend(dupes)

    # Shuffle so duplicates are not all at the end
    random.shuffle(noisy)
    return noisy


def save_to_csv(records: list[dict], filepath: Path) -> None:
    """Write records (list of dicts) to a CSV file."""
    if not records:
        logger.warning("No records to save.")
        return
    fieldnames = list(records[0].keys())
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    ensure_dirs()
    logger.info(section_header("Sales Data Generation"))

    logger.info("Step 1: Generating 1500 base records …")
    base_records = generate_base_records(n=1500)
    logger.info(f"         Base records created : {len(base_records)}")

    logger.info("Step 2: Injecting data-quality issues …")
    noisy_records = inject_data_quality_issues(base_records)
    logger.info(f"         Total records (with dupes) : {len(noisy_records)}")

    output_path = raw_csv_path()
    logger.info(f"Step 3: Saving raw dataset → {output_path}")
    save_to_csv(noisy_records, output_path)

    logger.info(section_header("Generation Complete"))
    logger.info(f"  Raw CSV saved : {output_path}")
    logger.info(f"  Total rows    : {len(noisy_records)}")
    logger.info("  Data-quality issues introduced:")
    logger.info("    • Missing values in CustomerName, Region, Quantity, UnitPrice, Discount")
    logger.info("    • Negative quantities (~1 %)")
    logger.info("    • Negative unit prices (~0.5 %)")
    logger.info("    • Extra whitespace in CustomerName (~5 %)")
    logger.info("    • Mixed date formats (4 different formats)")
    logger.info("    • Inconsistent category / region casing & spacing (~15 %)")
    logger.info("    • Duplicate rows (~2 %)")


if __name__ == "__main__":
    main()
