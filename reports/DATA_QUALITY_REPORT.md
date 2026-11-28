# Data Quality & Validation Report

**Project:** Sales Performance Dashboard  
**Status:** ✅ PASSED  
**Audit Date:** 2026-11-27 23:51:09  
**Auditor:** Automated Data Quality Validation Pipeline (`python/validation.py`)

---

## 1. Executive Summary

This report documents the automated quality assurance, validation checks, and data hygiene auditing performed across the raw and cleaned sales datasets. The objective is to verify that all anomalies, missing entries, duplicates, negative values, and inconsistent labels introduced in the raw stage have been comprehensively addressed.

### Key Metrics Summary
| Metric | Raw Dataset | Cleaned Dataset | Variance / Action |
| :--- | :--- | :--- | :--- |
| **Total Record Count** | 1530 | 1500 | -30 (Duplicates removed) |
| **Total Columns** | 12 | 19 | +7 (Calculated business attributes) |
| **Duplicate Rows** | 30 | 0 | 100% Deduplicated |
| **Missing Values** | 110 | 0 | 100% Imputed or Handled |
| **Negative Quantities** | 15 | 0 | Sanitized (Absolute values) |
| **Negative Prices** | 7 | 0 | Sanitized (Absolute values) |
| **Total Gross Sales** | — | ₹73,391,283.74 | Computed |
| **Total Net Revenue** | — | ₹66,055,134.05 | Computed |

---

## 2. Missing Value Treatment Analysis

Before cleaning, several attributes contained missing entries resulting from data collection dropouts. All missing values were resolved using domain-specific data hygiene rules:

| Column Name | Raw Missing Count | Clean Missing Count | Resolution Strategy |
| :--- | :--- | :--- | :--- |
| `CustomerName` | 22 | 0 | Resolved |
| `Region` | 22 | 0 | Resolved |
| `Quantity` | 22 | 0 | Resolved |
| `UnitPrice` | 22 | 0 | Resolved |
| `Discount` | 22 | 0 | Resolved |
| **Total** | **110** | **0** | **Complete Dataset** |

### Imputation Rules Applied:
1. **CustomerName & Region:** Mapped using historical `CustomerID` records where available; fallback to mode/default.
2. **Category:** Cross-referenced against known `ProductID` catalog.
3. **UnitPrice:** Median unit price of the corresponding product category.
4. **Quantity:** Median order quantity (1 to 5 units).
5. **Discount:** Zero discount (assumed full retail price when unrecorded).

---

## 3. Comprehensive 10-Point Validation Audit

Every cleaned record was subjected to strict data integrity checks before ingestion into the database and Power BI model:

| Validation Test | Status | Finding / Verification Detail |
| :--- | :---: | :--- |
| Primary Key Uniqueness | ✅ Pass | Duplicate OrderIDs found: 0 |
| No Duplicate Rows | ✅ Pass | Duplicate rows found: 0 |
| No Missing Values | ✅ Pass | Total missing values: 0 |
| Valid Dates | ✅ Pass | Invalid dates: 0, Range: 2023-01-02 to 2024-12-30 |
| Positive Integer Quantities | ✅ Pass | Non-positive or non-integer quantities: 0 |
| Positive Unit Prices | ✅ Pass | Non-positive unit prices: 0 |
| Discount Rate Bounds | ✅ Pass | Discounts outside [0.0, 1.0]: 0 |
| Standard Categories | ✅ Pass | Unrecognized categories: [] |
| Standard Regions | ✅ Pass | Unrecognized regions: [] |
| Financial Calculation Integrity | ✅ Pass | Discrepancies in Gross/Discount/Net sales calculations: 0 |

---

## 4. Column Schema & Data Type Verification

| Column Name | Clean Data Type | Description & Domain Constraints |
| :--- | :--- | :--- |
| `OrderID` | `object (str)` | Unique alphanumeric order identifier (PK) |
| `OrderDate` | `object (YYYY-MM-DD)` | Date of order placement |
| `CustomerID` | `object (str)` | Unique customer reference |
| `CustomerName` | `object (str)` | Customer full name |
| `ProductID` | `object (str)` | Unique product catalog SKU |
| `ProductName` | `object (str)` | Descriptive product title |
| `Category` | `object (str)` | Standard retail category (6 distinct classes) |
| `Region` | `object (str)` | Geographical territory (North, South, East, West, Central) |
| `Quantity` | `int64` | Units purchased (strictly integer > 0) |
| `UnitPrice` | `float64` | Price per unit in ₹ INR (strictly > 0) |
| `Discount` | `float64` | Fractional discount rate (bounded in [0.0, 1.0]) |
| `PaymentMethod` | `object (str)` | Valid payment channel (UPI, Cards, Net Banking, COD) |
| `GrossSales` | `float64` | Calculated: Quantity × UnitPrice |
| `DiscountAmount` | `float64` | Calculated: GrossSales × Discount |
| `NetSales` | `float64` | Calculated: GrossSales − DiscountAmount |
| `Year` | `int64` | Calendar year (e.g. 2023, 2024) |
| `Month` | `int64` | Month index (1 to 12) |
| `MonthName` | `object (str)` | Full month string (e.g. January) |
| `Quarter` | `object (str)` | Fiscal calendar quarter (Q1, Q2, Q3, Q4) |

---

## 5. Conclusion & Certification

The processed dataset `data/processed/sales_clean.csv` satisfies all structural, relational, and business constraints. The data is certified **ready for relational loading into Oracle SQL and analytical modeling in Power BI**.
