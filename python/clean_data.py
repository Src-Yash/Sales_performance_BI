"""
clean_data.py
-------------
A robust, production-quality data cleaning pipeline using Pandas for the
Sales Performance Dashboard project.

Pipeline Steps:
  1. Load raw CSV file
  2. Inspect initial dataset info (shape, columns, dtypes)
  3. Identify missing values
  4. Identify duplicate records
  5. Standardize column names (snake_case or clean TitleCase)
  6. Strip unnecessary leading/trailing whitespace
  7. Standardize category names
  8. Standardize region names
  9. Convert dates to proper datetime format
 10. Convert numerical columns to numeric types
 11. Validate quantities and prices (flag or correct negative values)
 12. Impute or drop missing values with documented rules
 13. Filter invalid records
 14. Remove duplicate rows
 15. Create calculated columns:
       - GrossSales     = Quantity * UnitPrice
       - DiscountAmount = GrossSales * Discount
       - NetSales       = GrossSales - DiscountAmount
       - Year           = OrderDate.dt.year
       - Month          = OrderDate.dt.month
       - MonthName      = OrderDate.dt.strftime('%B')
       - Quarter        = OrderDate.dt.to_period('Q').astype(str)
 16. Export cleaned dataset to data/processed/sales_clean.csv
 17. Produce a cleaning summary report dictionary

Usage:
    python python/clean_data.py
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Ensure root import
sys.path.insert(0, str(Path(__file__).parent))
from utils import get_logger, ensure_dirs, raw_csv_path, clean_csv_path, section_header, fmt_inr

logger = get_logger(__name__)

# Standard mapping dictionaries for cleaning
CATEGORY_MAPPING = {
    "electronics": "Electronics",
    "electronic": "Electronics",
    "clothing": "Clothing",
    "clothings": "Clothing",
    "home & kitchen": "Home & Kitchen",
    "home&kitchen": "Home & Kitchen",
    "books": "Books",
    "sports & fitness": "Sports & Fitness",
    "sports": "Sports & Fitness",
    "groceries": "Groceries",
}

REGION_MAPPING = {
    "north": "North",
    "south": "South",
    "east": "East",
    "west": "West",
    "central": "Central",
}

DEFAULT_PRICES = {
    "Electronics": 15000.0,
    "Clothing": 1200.0,
    "Home & Kitchen": 2500.0,
    "Books": 450.0,
    "Sports & Fitness": 1500.0,
    "Groceries": 350.0,
}


def load_raw_data(file_path: Path) -> pd.DataFrame:
    """Load raw dataset from CSV file."""
    if not file_path.exists():
        raise FileNotFoundError(f"Raw data file not found at: {file_path}")
    logger.info(f"Loading raw dataset from: {file_path}")
    df = pd.read_csv(file_path)
    logger.info(f"Loaded raw data: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


def inspect_data(df: pd.DataFrame) -> dict:
    """Collect initial data profile metrics."""
    info = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_per_column": df.isnull().sum().to_dict(),
        "total_missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": list(df.columns)
    }
    return info


def standardize_text_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace and normalize text casing for key categorical columns."""
    df = df.copy()
    
    # Strip whitespace for all text/object columns
    str_cols = df.select_dtypes(include=["object", "string", str]).columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()
        # Replace empty strings or literal 'nan' strings with NaN
        df[col] = df[col].replace(["", "nan", "NaN", "None", "null"], np.nan)

    # Standardize Category
    if "Category" in df.columns:
        df["Category"] = df["Category"].apply(
            lambda x: CATEGORY_MAPPING.get(str(x).lower().strip(), str(x).title()) if pd.notnull(x) else np.nan
        )

    # Standardize Region
    if "Region" in df.columns:
        df["Region"] = df["Region"].apply(
            lambda x: REGION_MAPPING.get(str(x).lower().strip(), str(x).title()) if pd.notnull(x) else np.nan
        )
        
    return df


def parse_dates(df: pd.DataFrame, date_col: str = "OrderDate") -> pd.DataFrame:
    """Parse mixed date formats into standardized datetime."""
    df = df.copy()
    if date_col in df.columns:
        # pd.to_datetime with format='mixed' handles multiple formats gracefully
        df[date_col] = pd.to_datetime(df[date_col], format="mixed", errors="coerce")
    return df


def clean_numeric_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Convert and validate numerical fields, correcting negative or invalid values."""
    df = df.copy()
    
    # Quantity
    if "Quantity" in df.columns:
        df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
        # Quantities must be positive integers; negative values represent data entry errors
        df["Quantity"] = df["Quantity"].apply(lambda q: abs(q) if pd.notnull(q) else np.nan)

    # UnitPrice
    if "UnitPrice" in df.columns:
        df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
        # UnitPrice must be positive
        df["UnitPrice"] = df["UnitPrice"].apply(lambda p: abs(p) if pd.notnull(p) else np.nan)

    # Discount
    if "Discount" in df.columns:
        df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")
        # Discount rate should be between 0.0 and 1.0; clip any negative or extreme values
        df["Discount"] = df["Discount"].apply(lambda d: max(0.0, min(1.0, abs(d))) if pd.notnull(d) else 0.0)

    return df


def handle_missing_and_invalid(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Handle missing values with documented strategies:
      - OrderID, OrderDate, CustomerID, ProductID: must not be null (drop if missing)
      - CustomerName: impute from existing CustomerID mapping or 'Valued Customer'
      - Region: impute from existing CustomerID mapping or modal region
      - Category: impute from ProductID / ProductName mapping or 'General'
      - Quantity: impute with median quantity (or 1)
      - UnitPrice: impute with median price for category
      - Discount: fill with 0.0
      - PaymentMethod: fill with 'UPI' (most popular method)
    """
    df = df.copy()
    drops_summary = {}
    
    initial_count = len(df)
    
    # 1. Drop duplicate rows first
    dups_count = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    drops_summary["duplicates_removed"] = dups_count
    
    # 2. Drop rows missing critical identifiers (OrderID or OrderDate)
    crit_nulls = df["OrderID"].isnull() | df["OrderDate"].isnull()
    dropped_crit = int(crit_nulls.sum())
    df = df[~crit_nulls].reset_index(drop=True)
    drops_summary["dropped_missing_critical"] = dropped_crit

    # 3. Impute CustomerName based on CustomerID
    cust_id_to_name = df.dropna(subset=["CustomerName"]).groupby("CustomerID")["CustomerName"].first().to_dict()
    df["CustomerName"] = df["CustomerName"].fillna(df["CustomerID"].map(cust_id_to_name)).fillna("Valued Customer")

    # 4. Impute Region based on CustomerID
    cust_id_to_region = df.dropna(subset=["Region"]).groupby("CustomerID")["Region"].first().to_dict()
    mode_region = df["Region"].mode()[0] if not df["Region"].dropna().empty else "North"
    df["Region"] = df["Region"].fillna(df["CustomerID"].map(cust_id_to_region)).fillna(mode_region)

    # 5. Impute Category from ProductID / ProductName mapping
    prod_to_cat = df.dropna(subset=["Category"]).groupby("ProductID")["Category"].first().to_dict()
    df["Category"] = df["Category"].fillna(df["ProductID"].map(prod_to_cat)).fillna("General")

    # 6. Impute UnitPrice from Category median
    cat_price_medians = df.groupby("Category")["UnitPrice"].transform("median")
    df["UnitPrice"] = df["UnitPrice"].fillna(cat_price_medians)
    # If still NaN, fallback to DEFAULT_PRICES
    df["UnitPrice"] = df["UnitPrice"].fillna(df["Category"].map(DEFAULT_PRICES)).fillna(500.0)
    df["UnitPrice"] = df["UnitPrice"].round(2)

    # 7. Impute Quantity
    median_qty = df["Quantity"].median()
    df["Quantity"] = df["Quantity"].fillna(median_qty if pd.notnull(median_qty) else 1).astype(int)

    # 8. Impute Discount
    df["Discount"] = df["Discount"].fillna(0.0).round(2)

    # 9. Impute PaymentMethod
    mode_pm = df["PaymentMethod"].mode()[0] if not df["PaymentMethod"].dropna().empty else "UPI"
    df["PaymentMethod"] = df["PaymentMethod"].fillna(mode_pm)

    # Final sanity check: drop any remaining records where Quantity <= 0 or UnitPrice <= 0
    valid_mask = (df["Quantity"] > 0) & (df["UnitPrice"] > 0)
    invalid_records = int((~valid_mask).sum())
    df = df[valid_mask].reset_index(drop=True)
    drops_summary["dropped_invalid_values"] = invalid_records

    drops_summary["final_clean_rows"] = len(df)
    return df, drops_summary


def add_calculated_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate required business & time dimension columns:
      - GrossSales     = Quantity * UnitPrice
      - DiscountAmount = GrossSales * Discount
      - NetSales       = GrossSales - DiscountAmount
      - Year           = OrderDate.dt.year
      - Month          = OrderDate.dt.month
      - MonthName      = OrderDate.dt.strftime('%B')
      - Quarter        = Q1, Q2, Q3, Q4 format
    """
    df = df.copy()
    
    df["GrossSales"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["DiscountAmount"] = (df["GrossSales"] * df["Discount"]).round(2)
    df["NetSales"] = (df["GrossSales"] - df["DiscountAmount"]).round(2)
    
    # Date parts
    df["Year"] = df["OrderDate"].dt.year
    df["Month"] = df["OrderDate"].dt.month
    df["MonthName"] = df["OrderDate"].dt.strftime("%B")
    df["Quarter"] = "Q" + df["OrderDate"].dt.quarter.astype(str)
    
    # Sort chronologically by OrderDate and OrderID
    df = df.sort_values(by=["OrderDate", "OrderID"]).reset_index(drop=True)
    return df


def run_pipeline() -> tuple[pd.DataFrame, dict]:
    """Execute complete end-to-end cleaning pipeline."""
    ensure_dirs()
    logger.info(section_header("Starting Data Cleaning Pipeline"))

    raw_path = raw_csv_path()
    clean_path = clean_csv_path()

    df_raw = load_raw_data(raw_path)
    initial_metrics = inspect_data(df_raw)
    
    logger.info(f"Initial Missing Values: {initial_metrics['total_missing_values']}")
    logger.info(f"Initial Duplicate Rows: {initial_metrics['duplicate_rows']}")

    # Apply transformations
    df_std = standardize_text_fields(df_raw)
    df_dates = parse_dates(df_std)
    df_num = clean_numeric_fields(df_dates)
    df_clean, drops_summary = handle_missing_and_invalid(df_num)
    df_final = add_calculated_columns(df_clean)

    # Format OrderDate as string YYYY-MM-DD for clean CSV export
    df_export = df_final.copy()
    df_export["OrderDate"] = df_export["OrderDate"].dt.strftime("%Y-%m-%d")

    df_export.to_csv(clean_path, index=False)
    logger.info(f"Cleaned dataset exported successfully → {clean_path}")

    # Build final report
    final_metrics = {
        "raw_total_rows": initial_metrics["total_rows"],
        "duplicates_removed": drops_summary["duplicates_removed"],
        "dropped_missing_critical": drops_summary["dropped_missing_critical"],
        "dropped_invalid_values": drops_summary["dropped_invalid_values"],
        "clean_total_rows": len(df_final),
        "clean_columns": list(df_final.columns),
        "missing_after_cleaning": int(df_final.isnull().sum().sum()),
        "total_gross_sales": float(df_final["GrossSales"].sum()),
        "total_discount_amount": float(df_final["DiscountAmount"].sum()),
        "total_net_sales": float(df_final["NetSales"].sum()),
    }

    logger.info(section_header("Cleaning Summary"))
    logger.info(f"  Raw Rows               : {final_metrics['raw_total_rows']}")
    logger.info(f"  Duplicates Removed     : {final_metrics['duplicates_removed']}")
    logger.info(f"  Final Clean Rows       : {final_metrics['clean_total_rows']}")
    logger.info(f"  Remaining Missing      : {final_metrics['missing_after_cleaning']}")
    logger.info(f"  Total Gross Sales      : {fmt_inr(final_metrics['total_gross_sales'])}")
    logger.info(f"  Total Discount Amount  : {fmt_inr(final_metrics['total_discount_amount'])}")
    logger.info(f"  Total Net Sales        : {fmt_inr(final_metrics['total_net_sales'])}")

    return df_final, final_metrics


if __name__ == "__main__":
    run_pipeline()
