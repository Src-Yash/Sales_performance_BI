# Power BI DAX Measures Reference Guide

**Project:** Sales Performance Dashboard  
**Author:** Senior Data Analyst & BI Developer  
**Audience:** Second-Year B.Tech Data Analyst Project Submission & Evaluators  

This document provides a beginner-friendly, production-ready catalogue of all Data Analysis Expressions (DAX) measures used in the Sales Performance Dashboard.

---

## 1. Dimensional Model & Relationships

Before authoring DAX measures, ensure your Power BI Model View is configured with the following star schema relationships:

```
          +-----------------+
          |    DimDate      |
          |  (DateKey: 1)   |
          +--------+--------+
                   |
                   | 1 : Many
                   v
+------------------+------------------+
|               FactSales             |
| (DateKey, CustomerID, ProductID,    |
|               RegionID)             |
+-----+------------+------------+-----+
      |            |            |
      | Many : 1   | Many : 1   | Many : 1
      v            v            v
+-----+----+ +-----+----+ +-----+----+
|DimCustomer| |DimProduct| |DimRegion |
+----------+ +----------+ +----------+
```

| Relationship | From Table & Column | To Table & Column | Cardinality | Cross Filter |
| :--- | :--- | :--- | :--- | :--- |
| **Sales to Date** | `FactSales[DateKey]` | `DimDate[DateKey]` | Many-to-One (*:1) | Single |
| **Sales to Customer** | `FactSales[CustomerID]` | `DimCustomer[CustomerID]` | Many-to-One (*:1) | Single |
| **Sales to Product** | `FactSales[ProductID]` | `DimProduct[ProductID]` | Many-to-One (*:1) | Single |
| **Sales to Region** | `FactSales[RegionID]` | `DimRegion[RegionID]` | Many-to-One (*:1) | Single |

*Note:* If importing the flat table `sales_clean.csv` directly without snowflake dimensions, `FactSales` represents `sales_clean`.

---

## 2. Core KPI Measures

### 1. Total Net Sales (Realized Revenue)
```dax
Total Sales = 
SUM(FactSales[NetSales])
```
* **Explanation:** Sums the realized revenue (after promotional markdowns) across all selected rows.
* **Format:** Currency (`₹ #,##0.00`)

---

### 2. Gross Sales
```dax
Gross Sales = 
SUMX(FactSales, FactSales[Quantity] * FactSales[UnitPrice])
```
* **Explanation:** Calculates the total sticker price revenue before any discount is applied by iterating row-by-row over quantity multiplied by unit price.
* **Format:** Currency (`₹ #,##0.00`)

---

### 3. Total Discount Amount
```dax
Total Discount = 
SUM(FactSales[DiscountAmount])
```
* **Explanation:** Aggregates the total financial concession value deducted from gross sales.
* **Format:** Currency (`₹ #,##0.00`)

---

### 4. Total Orders
```dax
Total Orders = 
DISTINCTCOUNT(FactSales[OrderID])
```
* **Explanation:** Counts the total number of unique order transactions fulfilled.
* **Format:** Whole Number (`#,##0`)

---

### 5. Units Sold (Total Quantity)
```dax
Total Quantity = 
SUM(FactSales[Quantity])
```
* **Explanation:** Sums the physical merchandise quantity sold and dispatched.
* **Format:** Whole Number (`#,##0`)

---

### 6. Average Order Value (AOV)
```dax
Average Order Value = 
DIVIDE([Total Sales], [Total Orders], 0)
```
* **Explanation:** Divides total realized sales by total orders. Using `DIVIDE` prevents division-by-zero runtime crashes.
* **Format:** Currency (`₹ #,##0.00`)

---

### 7. Effective Discount Rate (%)
```dax
Discount Rate = 
DIVIDE([Total Discount], [Gross Sales], 0)
```
* **Explanation:** Measures the percentage of gross turnover sacrificed to promotional discounts.
* **Format:** Percentage (`0.0%`)

---

## 3. Time Intelligence & Growth Measures

### 8. Previous Month Sales
```dax
Previous Month Sales = 
CALCULATE(
    [Total Sales],
    DATEADD(DimDate[FullDate], -1, MONTH)
)
```
* **Explanation:** Evaluates `[Total Sales]` shifted exactly one calendar month back in time.
* **Format:** Currency (`₹ #,##0.00`)

---

### 9. Month-over-Month (MoM) Growth Amount
```dax
MoM Sales Growth Amount = 
VAR CurrentSales = [Total Sales]
VAR PriorMonth = [Previous Month Sales]
RETURN
    IF(
        ISBLANK(PriorMonth),
        BLANK(),
        CurrentSales - PriorMonth
    )
```
* **Explanation:** Computes the absolute rupee variance in sales compared to the preceding month.
* **Format:** Currency (`₹ #,##0.00`)

---

### 10. Month-over-Month (MoM) Growth Percentage
```dax
MoM Growth Pct = 
VAR CurrentSales = [Total Sales]
VAR PriorMonth = [Previous Month Sales]
RETURN
    DIVIDE(CurrentSales - PriorMonth, PriorMonth, BLANK())
```
* **Explanation:** Calculates the percentage rate of monthly revenue expansion or contraction.
* **Format:** Percentage (`+0.0%;-0.0%;0.0%`)

---

### 11. Year-over-Year (YoY) Sales Growth
```dax
YoY Growth = 
VAR SalesThisYear = [Total Sales]
VAR SalesLastYear = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(DimDate[FullDate]))
RETURN
    DIVIDE(SalesThisYear - SalesLastYear, SalesLastYear, BLANK())
```
* **Explanation:** Compares net sales of the current selected time period to the exact equivalent period in the previous calendar year.
* **Format:** Percentage (`+0.0%;-0.0%;0.0%`)

---

### 12. Year-to-Date (YTD) Sales
```dax
YTD Sales = 
TOTALYTD([Total Sales], DimDate[FullDate])
```
* **Explanation:** Computes the cumulative running total of net sales from January 1st to the current date of each fiscal year.
* **Format:** Currency (`₹ #,##0.00`)

---

## 4. Advanced Ranking & Dynamic Measures

### 13. Top Product Sales
```dax
Top Product Sales = 
CALCULATE(
    [Total Sales],
    TOPN(1, ALL(DimProduct[ProductName]), [Total Sales], DESC)
)
```
* **Explanation:** Returns the revenue of the highest-performing single product regardless of current product slicer filters.
* **Format:** Currency (`₹ #,##0.00`)

---

### 14. Product Revenue Share %
```dax
Product Sales Share = 
DIVIDE([Total Sales], CALCULATE([Total Sales], ALL(DimProduct)), 0)
```
* **Explanation:** Calculates what percentage of total company revenue a specific product accounts for.
* **Format:** Percentage (`0.00%`)

---

### 15. Regional Sales Contribution %
```dax
Regional Sales Share = 
DIVIDE([Total Sales], CALCULATE([Total Sales], ALL(DimRegion)), 0)
```
* **Explanation:** Calculates what percentage of total company revenue each geographic territory contributes.
* **Format:** Percentage (`0.00%`)

---

## 5. Verification Checklist for Power BI

1. Create a dedicated measure storage table:
   * Click **Home -> Enter Data** -> Name the table `_DAX_Measures` -> Click Load.
   * Right-click `_DAX_Measures` -> Click **New Measure** and paste the expressions above.
2. Ensure dates in `DimDate` or `FactSales[OrderDate]` are formatted as Data Type: **Date**.
3. Mark `DimDate` as an official Date Table (`Table tools -> Mark as date table`).
