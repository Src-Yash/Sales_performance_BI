# Power BI Dashboard Visual Design Specification

**Project:** Sales Performance Dashboard  
**Target Resolution:** 16:9 Canvas (1280 × 720 px or 1920 × 1080 px)  
**Theme Palette:** Professional Enterprise Corporate Blue & Modern Slate  
- Primary Brand Color: `#1E3A8A` (Deep Sapphire Blue)  
- Accent / Trend Color: `#3B82F6` (Electric Blue)  
- Secondary Metric: `#10B981` (Emerald Green)  
- Alert / Markdown: `#EF4444` (Ruby Red)  
- Canvas Background: `#F8FAFC` (Off-white / Slate 50)  
- Card Background: `#FFFFFF` (Pure White with subtle card drop-shadow)  
- Font: Segoe UI / Aptos  

---

## Page 1: Executive Sales Overview

### Purpose
High-level command center for executive leadership, offering real-time visibility into top-line sales, order volume, regional footprint, and temporal trends.

### Layout Grid

```
+--------------------------------------------------------------------------------------------------+
| HEADER BANNER: Sales Performance Executive Overview | Global Date Filter: 2023 - 2024           |
+--------------------------------------------------------------------------------------------------+
| SLICER BAR: [Year: All]  |  [Region: All]  |  [Category: All]  |  [Payment Method: All]          |
+--------------------------------------------------------------------------------------------------+
| KPI 1: Total Sales   | KPI 2: Gross Sales | KPI 3: Total Disc  | KPI 4: Orders | KPI 5: Units | KPI 6: AOV |
| ₹66.06 M             | ₹73.39 M           | ₹7.34 M (10.0%)    | 1,500         | 8,367        | ₹44,037    |
+--------------------------------------------------------------------------------------------------+
| [VISUAL 1: Line & Area Chart]                       | [VISUAL 2: Donut Chart]                    |
| Monthly Net Sales Trend (2023 - 2024)               | Sales by Category Contribution             |
| X: Year-Month | Y: Net Sales (₹)                     | Legend: Category | Values: Net Sales       |
+-----------------------------------------------------+--------------------------------------------+
| [VISUAL 3: Clustered Column Chart]                  | [VISUAL 4: Horizontal Bar Chart]           |
| Net Sales by Region (North, South, East, West, Central)| Top 5 Revenue-Driving Products           |
| X: Region | Y: Total Sales                          | Y: ProductName | X: Net Sales (₹)          |
+--------------------------------------------------------------------------------------------------+
```

### Visual Specifications
1. **Top Slicers:**
   - Dropdown or Tile Slicers for `Year`, `Region`, `Category`, `PaymentMethod`.
2. **KPI Card Row:**
   - Single-value KPI Cards or Multi-Row Card:
     - Card 1: `[Total Sales]` (Accent font bold, Display units: Millions or Lakhs).
     - Card 2: `[Gross Sales]`.
     - Card 3: `[Total Discount]`.
     - Card 4: `[Total Orders]`.
     - Card 5: `[Total Quantity]`.
     - Card 6: `[Average Order Value]`.
3. **Monthly Trend:**
   - Chart Type: Area Chart or Line Chart with Data Markers.
   - Values: `[Total Sales]`, Axis: `DimDate[Year-Month]`.
4. **Category Breakdown:**
   - Chart Type: Donut Chart.
   - Details: `DimProduct[Category]`, Values: `[Total Sales]`, Data labels: Percent of total + Value.
5. **Regional Comparison:**
   - Chart Type: Clustered Column Chart.
   - X-Axis: `DimRegion[RegionName]`, Y-Axis: `[Total Sales]`, Data labels ON.
6. **Top 5 Champions:**
   - Chart Type: Horizontal Bar Chart.
   - Y-Axis: `DimProduct[ProductName]` (Filtered via Visual Filter -> Top 5 by `[Total Sales]`).

---

## Page 2: Product Performance & Category Deep Dive

### Purpose
Product and inventory analytics dashboard for merchandising managers, identifying bestselling hero products, laggards, and pricing efficiency.

### Layout Grid

```
+--------------------------------------------------------------------------------------------------+
| HEADER: Product Performance & Merchandising Analytics                                            |
+--------------------------------------------------------------------------------------------------+
| SLICER BAR: [Category Selector: All]  |  [Product Search Bar]  |  [Quarter Slicer: All]           |
+--------------------------------------------------------------------------------------------------+
| [VISUAL 1: Ranked Bar Chart]                        | [VISUAL 2: Ranked Bar Chart]                |
| Top 10 Products by Net Revenue                      | Top 10 Products by Volume (Units Sold)      |
| Y: ProductName | X: [Total Sales]                   | Y: ProductName | X: [Total Quantity]        |
+-----------------------------------------------------+--------------------------------------------+
| [VISUAL 3: Scatter Plot / Bubble Chart]             | [VISUAL 4: Comprehensive Matrix Table]     |
| Price vs Volume vs Revenue Matrix                   | Product Details with In-line Sparklines    |
| X: UnitPrice | Y: Total Quantity | Size: Total Sales| Columns: Product, Category, Units, Rev, AOV|
+--------------------------------------------------------------------------------------------------+
```

### Visual Specifications
1. **Top 10 by Revenue:**
   - Chart Type: Clustered Bar Chart.
   - Filter: Top 10 by `[Total Sales]`.
   - Data labels enabled with INR formatting.
2. **Top 10 by Units Sold:**
   - Chart Type: Clustered Bar Chart.
   - Filter: Top 10 by `[Total Quantity]`.
   - Color: Accent Green (`#10B981`) to visually contrast against revenue.
3. **Price Elasticity & Volume Matrix:**
   - Chart Type: Scatter Chart.
   - X-Axis: `FactSales[UnitPrice]`.
   - Y-Axis: `[Total Quantity]`.
   - Bubble Size: `[Total Sales]`.
   - Legend / Tooltips: `DimProduct[ProductName]`, `Category`.
4. **Merchandise Performance Table:**
   - Visual Type: Matrix.
   - Rows: `Category` > `ProductName`.
   - Values: `[Total Orders]`, `[Total Quantity]`, `[Total Sales]`, `[Total Discount]`, `[Discount Rate]`.
   - Formatting: Conditional data bars on `[Total Sales]`.

---

## Page 3: Regional & Discount Analysis

### Purpose
Tactical diagnostic view examining territorial penetration, marketing discount efficiency, and payment gateway distribution.

### Layout Grid

```
+--------------------------------------------------------------------------------------------------+
| HEADER: Regional Footprint & Promotional Discount Strategy                                       |
+--------------------------------------------------------------------------------------------------+
| [VISUAL 1: Regional Sales & Order Volume Map / Dual Axis]                                         |
| Clustered Column & Line Chart: Column = [Total Sales], Line = [Total Orders]                     |
| X-Axis: DimRegion[RegionName]                                                                    |
+-----------------------------------------------------+--------------------------------------------+
| [VISUAL 2: Stacked Bar Chart]                       | [VISUAL 3: Discount Impact Cluster Chart]  |
| Promotional Discount Granted by Category            | Gross Sales vs. Net Sales by Discount Tier |
| Y: Category | X: [Total Discount]                   | X: Discount % Tier | Y: Revenue (Gross/Net)|
+-----------------------------------------------------+--------------------------------------------+
| [VISUAL 4: Ribbon / Stacked Column Chart]           | [VISUAL 5: Donut Chart]                    |
| Monthly Sales Trajectory by Region                  | Payment Gateway Adoption Share             |
| X: Month | Y: Net Sales | Legend: Region            | Values: [Total Orders] | Legend: Payment   |
+--------------------------------------------------------------------------------------------------+
```

### Visual Specifications
1. **Regional Dual-Axis:**
   - Chart Type: Line and Clustered Column Chart.
   - X-Axis: `DimRegion[RegionName]`.
   - Column Y-Axis: `[Total Sales]`.
   - Line Y-Axis: `[Total Orders]`.
2. **Discount by Category:**
   - Chart Type: Clustered Bar Chart.
   - Y-Axis: `DimProduct[Category]`, X-Axis: `[Total Discount]`.
3. **Discount Tier Impact:**
   - Chart Type: Clustered Column Chart.
   - X-Axis: Discount Tier (`0%`, `5%`, `10%`, `15%`, `20%`, `25%`).
   - Y-Axis Series: `[Gross Sales]` vs. `[Total Sales]`.
4. **Regional Longitudinal Trend:**
   - Chart Type: 100% Stacked Column Chart or Stacked Area Chart.
   - X-Axis: `DimDate[MonthName]`, Y-Axis: `[Total Sales]`, Legend: `RegionName`.
5. **Payment Method Mix:**
   - Chart Type: Donut Chart.
   - Values: `[Total Orders]`, Legend: `PaymentMethod`.
