# Key Performance Indicator (KPI) Definitions

This document details the business and mathematical formulas used across Python, Oracle SQL, and Power BI DAX.

---

## 1. Core Revenue Metrics

### Gross Sales
- **Business Meaning:** Total sticker value of merchandise sold before applying any discounts or promotional deductions.
- **Mathematical Formula:**  
  $$\text{Gross Sales} = \sum (\text{Quantity} \times \text{UnitPrice})$$
- **Power BI DAX:**
  ```dax
  Gross Sales = SUMX(FactSales, FactSales[Quantity] * FactSales[UnitPrice])
  ```
- **Oracle SQL:**
  ```sql
  SELECT SUM(Quantity * UnitPrice) AS Gross_Sales FROM FactSales;
  ```

---

### Total Discount Amount
- **Business Meaning:** Total financial concessions, coupons, and rebates given to customers.
- **Mathematical Formula:**  
  $$\text{Total Discount} = \sum (\text{Gross Sales} \times \text{Discount})$$
- **Power BI DAX:**
  ```dax
  Total Discount = SUM(FactSales[DiscountAmount])
  ```

---

### Net Sales (Realized Revenue)
- **Business Meaning:** The actual top-line revenue collected after deducting promotional discounts.
- **Mathematical Formula:**  
  $$\text{Net Sales} = \text{Gross Sales} - \text{Total Discount}$$
- **Power BI DAX:**
  ```dax
  Total Sales = SUM(FactSales[NetSales])
  ```

---

## 2. Operational & Volume Metrics

### Total Orders
- **Business Meaning:** Count of distinct customer transaction orders placed.
- **Mathematical Formula:**  
  $$\text{Total Orders} = \text{COUNT}(\text{OrderID})$$
- **Power BI DAX:**
  ```dax
  Total Orders = DISTINCTCOUNT(FactSales[OrderID])
  ```

---

### Total Quantity (Units Sold)
- **Business Meaning:** Physical count of individual item units purchased and dispatched.
- **Mathematical Formula:**  
  $$\text{Units Sold} = \sum \text{Quantity}$$
- **Power BI DAX:**
  ```dax
  Units Sold = SUM(FactSales[Quantity])
  ```

---

### Average Order Value (AOV)
- **Business Meaning:** Average financial revenue generated per customer transaction order. Indicates basket size health.
- **Mathematical Formula:**  
  $$\text{AOV} = \frac{\text{Net Sales}}{\text{Total Orders}}$$
- **Power BI DAX:**
  ```dax
  Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)
  ```

---

## 3. Growth & Diagnostic Metrics

### Effective Discount Rate
- **Business Meaning:** Percentage of gross billing surrendered as promotional markdowns.
- **Formula:**  
  $$\text{Discount Rate} = \frac{\text{Total Discount}}{\text{Gross Sales}} \times 100$$
- **Power BI DAX:**
  ```dax
  Discount Rate = DIVIDE([Total Discount], [Gross Sales], 0)
  ```

---

### Month-over-Month (MoM) Growth %
- **Business Meaning:** Relative percentage change in net sales compared to the immediate prior month.
- **Formula:**  
  $$\text{MoM Growth} = \frac{\text{NetSales}_{t} - \text{NetSales}_{t-1}}{\text{NetSales}_{t-1}} \times 100$$
- **Power BI DAX:**
  ```dax
  MoM Growth = 
  VAR CurrentSales = [Total Sales]
  VAR PriorSales = [Previous Month Sales]
  RETURN
      DIVIDE(CurrentSales - PriorSales, PriorSales, 0)
  ```

---

### Year-over-Year (YoY) Growth %
- **Business Meaning:** Long-term annual revenue expansion comparing the current period with the same calendar period in the previous year.
- **Formula:**  
  $$\text{YoY Growth} = \frac{\text{NetSales}_{\text{Current Year}} - \text{NetSales}_{\text{Prior Year}}}{\text{NetSales}_{\text{Prior Year}}} \times 100$$
- **Power BI DAX:**
  ```dax
  YoY Growth = 
  VAR SalesLastYear = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(DimDate[Date]))
  RETURN
      DIVIDE([Total Sales] - SalesLastYear, SalesLastYear, 0)
  ```
