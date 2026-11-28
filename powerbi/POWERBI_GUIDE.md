# Step-by-Step Power BI Desktop Build Guide

**Project:** Sales Performance Dashboard  
**Dataset Path:** `Sales_Performance_Dashboard/data/processed/sales_clean.csv`  

This guide provides a comprehensive, click-by-click manual for students and developers to construct the Power BI dashboard in Power BI Desktop from scratch.

---

## Step 1: Launch Power BI Desktop & Load Data

1. Open **Power BI Desktop**.
2. On the startup splash screen, click **Get Data** (or go to **Home -> Get Data -> Text/CSV**).
3. Navigate to your project folder and select:
   `c:\Users\prashant\Desktop\Sales_Performance_Dashboard\data\processed\sales_clean.csv`
4. In the preview window:
   - Ensure File Origin is set to **UTF-8**.
   - Delimiter is set to **Comma**.
   - Click **Transform Data** to open the **Power Query Editor**.

---

## Step 2: Validate Data Types in Power Query Editor

Verify the inferred data types in Power Query:
- `OrderID`, `CustomerID`, `CustomerName`, `ProductID`, `ProductName`, `Category`, `Region`, `PaymentMethod`, `MonthName`, `Quarter`: **Text** (`type text`)
- `OrderDate`: **Date** (`type date`)
- `Quantity`, `Year`, `Month`: **Whole Number** (`Int64.Type`)
- `UnitPrice`, `Discount`, `GrossSales`, `DiscountAmount`, `NetSales`: **Decimal Number** or **Fixed Decimal Number** (`type number`)

*Tip:* Rename the query from `sales_clean` to **`FactSales`**.  
Click **Home -> Close & Apply**.

---

## Step 3: Configure Table & Date Properties

1. In the **Report View**, click on the **Data** pane on the right.
2. Select the `OrderDate` column:
   - Go to the **Column tools** tab at the top.
   - Format: `yyyy-mm-dd`.
3. Format Financial Columns:
   - Select `UnitPrice`, `GrossSales`, `DiscountAmount`, `NetSales`.
   - In **Column tools**, set Format to Currency: **`₹ English (India)`** or Standard Currency.
4. Format `Discount`:
   - Set Format to **Percentage** (`0.0%`).

---

## Step 4: Create Dedicated DAX Measures Table

Keeping measures organized in a separate table is an industry best practice:
1. On the **Home** tab, click **Enter Data**.
2. Set the table name to: **`_DAX_Measures`**.
3. Leave Column1 blank and click **Load**.
4. In the Data pane, right-click `_DAX_Measures` -> click **New Measure**.
5. Copy and paste each measure from `powerbi/DAX_MEASURES.md`, including:
   - `Total Sales`
   - `Gross Sales`
   - `Total Discount`
   - `Total Orders`
   - `Total Quantity`
   - `Average Order Value`
   - `Discount Rate`
   - `Previous Month Sales`
   - `MoM Growth Pct`
   - `YoY Growth`
6. (Optional) Delete the empty `Column1` from `_DAX_Measures` so the table icon turns into a calculator icon.

---

## Step 5: Build Dashboard Page 1: "Executive Overview"

1. Rename `Page 1` at the bottom to **`Executive Overview`**.
2. **Add Header Banner:**
   - Click **Insert -> Shapes -> Rectangle**.
   - Fill color: Deep Navy (`#1E3A8A`).
   - Insert a Text Box: *"Sales Performance Executive Overview"* (White, 20pt, Bold).
3. **Add Global Slicers (Top Bar):**
   - Click the **Slicer** icon in the Visualizations pane.
   - Field: `Year` -> Slicer settings: Tile or Dropdown.
   - Add 3 more slicers: `Region`, `Category`, `PaymentMethod`.
4. **Create KPI Cards (6 cards in a horizontal row):**
   - Click the **Card** visual icon.
   - Card 1: Field = `[Total Sales]`. Format Callout Value: Font size 22, Display units: Millions or Thousands.
   - Card 2: Field = `[Gross Sales]`.
   - Card 3: Field = `[Total Discount]`.
   - Card 4: Field = `[Total Orders]`.
   - Card 5: Field = `[Total Quantity]`.
   - Card 6: Field = `[Average Order Value]`.
5. **Add Monthly Sales Trend:**
   - Visual: **Area Chart** or **Line Chart**.
   - X-axis: `OrderDate` (or `Year` and `MonthName`).
   - Y-axis: `[Total Sales]`.
   - Format: Enable Data Markers and Data Labels.
6. **Add Sales by Category:**
   - Visual: **Donut Chart**.
   - Legend: `Category`.
   - Values: `[Total Sales]`.
7. **Add Sales by Region:**
   - Visual: **Clustered Column Chart**.
   - X-axis: `Region`.
   - Y-axis: `[Total Sales]`.
8. **Add Top 5 Products:**
   - Visual: **Clustered Bar Chart** (Horizontal).
   - Y-axis: `ProductName`.
   - X-axis: `[Total Sales]`.
   - Filters pane: On `ProductName` -> Filter type: **Top N** -> Show items: Top 5 By value: `[Total Sales]` -> Click **Apply filter**.

---

## Step 6: Build Dashboard Page 2: "Product Performance"

1. Add a new page and rename to **`Product Performance`**.
2. **Visual 1: Top 10 Products by Sales:**
   - Clustered Bar Chart.
   - Y-axis: `ProductName`, X-axis: `[Total Sales]`.
   - Filter: Top 10 by `[Total Sales]`.
3. **Visual 2: Top 10 Products by Quantity:**
   - Clustered Bar Chart.
   - Y-axis: `ProductName`, X-axis: `[Total Quantity]`.
   - Filter: Top 10 by `[Total Quantity]`.
4. **Visual 3: Price vs Volume Scatter Plot:**
   - Visual: **Scatter Chart**.
   - Values: `ProductName`.
   - X-axis: `UnitPrice`.
   - Y-axis: `[Total Quantity]`.
   - Size: `[Total Sales]`.
   - Legend: `Category`.
5. **Visual 4: Detailed Merchandise Matrix:**
   - Visual: **Matrix**.
   - Rows: `Category`, then `ProductName`.
   - Values: `[Total Orders]`, `[Total Quantity]`, `[Total Sales]`, `[Total Discount]`, `[Discount Rate]`.

---

## Step 7: Build Dashboard Page 3: "Regional & Discount Analysis"

1. Add a new page and rename to **`Regional & Discount Analysis`**.
2. **Visual 1: Regional Sales & Orders Dual-Axis:**
   - Visual: **Line and Clustered Column Chart**.
   - Shared X-axis: `Region`.
   - Column Y-axis: `[Total Sales]`.
   - Line Y-axis: `[Total Orders]`.
3. **Visual 2: Discount Amount by Category:**
   - Visual: **Clustered Bar Chart**.
   - Y-axis: `Category`, X-axis: `[Total Discount]`.
4. **Visual 3: Discount Impact (Gross vs Net Sales):**
   - Visual: **Clustered Column Chart**.
   - Create a conditional column in Power Query or use `Discount`:
     X-axis: `Discount` (or `DiscountTier`).
     Y-axis: `[Gross Sales]` and `[Total Sales]`.
5. **Visual 4: Payment Method Breakdown:**
   - Visual: **Pie or Donut Chart**.
   - Legend: `PaymentMethod`, Values: `[Total Orders]`.

---

## Step 8: Save and Publish

1. Click **File -> Save As** -> Save as `Sales_Performance_Dashboard.pbix`.
2. (Optional) Click **Publish** to upload to your Power BI Service workspace for web sharing.
