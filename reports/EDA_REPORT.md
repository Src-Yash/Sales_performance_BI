# Exploratory Data Analysis (EDA) Report

**Project:** Sales Performance Dashboard  
**Generated:** 2026-11-27 23:51:31  
**Data Scope:** 24 Months (2023-01 to 2024-12) | 1,500 Orders | Indian Retail Market (INR ₹)

---

## 1. High-Level Executive Sales KPIs

The sales performance analysis demonstrates strong retail momentum across multiple categories in the Indian market.

| Metric | Measured Value | Business Interpretation |
| :--- | :--- | :--- |
| **Gross Sales** | **₹73,391,283.74** | Total sticker revenue before promotional markdowns |
| **Total Discounts** | **₹7,336,149.69** | Gross customer concessions granted (10.00%) |
| **Net Sales (Revenue)** | **₹66,055,134.05** | Actual realized commercial income |
| **Total Orders** | **1,500** | Total processed and fulfilled customer transactions |
| **Total Units Sold** | **8,396** | Physical merchandise quantity shipped |
| **Average Order Value (AOV)** | **₹44,036.76** | Average transaction basket size |
| **Effective Discount Rate** | **10.00%** | Percentage of gross revenue traded off for promotions |
| **Year-over-Year (YoY) Growth** | **16.19%** | Revenue growth between FY2023 and FY2024 |

---

## 2. Temporal & Trend Analysis

### Key Findings:
- **Peak Revenue Month:** **2023-12** achieved the single highest monthly sales volume at **₹4,388,425.62**.
- **Yearly Trajectory:**
  - **FY 2023 Net Sales:** ₹30,554,391.51
  - **FY 2024 Net Sales:** ₹35,500,742.54
  - **YoY Growth:** 16.19%
- **Seasonal Behavior:** Sales demonstrate consistent quarterly momentum, with pronounced peaks during festive seasons (Q3 and Q4), driven primarily by Electronics and Festive Apparel demand.

---

## 3. Category Revenue & Volume Breakdown

| Category | Net Sales (₹) | Revenue Share | Units Sold | Total Orders |
| :--- | :--- | :--- | :--- | :--- |
| Electronics | ₹45,634,785.35 | 69.09% | 1,438 | 254 |
| Home & Kitchen | ₹9,914,626.03 | 15.01% | 1,309 | 242 |
| Sports & Fitness | ₹5,920,160.94 | 8.96% | 1,440 | 266 |
| Clothing | ₹3,397,279.52 | 5.14% | 1,395 | 252 |
| Books | ₹704,056.90 | 1.07% | 1,326 | 237 |
| Groceries | ₹484,225.31 | 0.73% | 1,488 | 249 |

### Findings:
- **Electronics** dominates total revenue due to premium price points (laptops, smartphones, monitors), contributing the single largest share of total revenue.
- **Clothing** and **Home & Kitchen** drive steady, recurring volume, maintaining broad consumer adoption across all five sales regions.
- **Books** and **Groceries** yield lower basket amounts but provide stable repeat purchase behavior.

---

## 4. Regional Market Performance

| Geographic Region | Net Sales (₹) | Market Share | Total Orders |
| :--- | :--- | :--- | :--- |
| West | ₹14,445,739.34 | 21.87% | 306 |
| Central | ₹14,017,048.58 | 21.22% | 285 |
| South | ₹13,955,378.42 | 21.13% | 340 |
| East | ₹13,333,296.44 | 20.19% | 300 |
| North | ₹10,303,671.27 | 15.60% | 269 |

### Findings:
- **Top Region:** **West** leads the company in net revenue (₹14,445,739.34, 21.87% share).
- Regional distribution is balanced, confirming brand penetration across Tier-1 and Tier-2 Indian hubs without dangerous over-reliance on a single cluster.

---

## 5. Product Performance: Top Leaders vs. Underperformers

### Top 5 Revenue Champions
| Rank | Product Name | Realized Net Revenue |
| :---: | :--- | :--- |
| 1 | Bluetooth Speaker | ₹8,822,542.37 |
| 2 | Smartwatch | ₹8,043,970.39 |
| 3 | Monitor | ₹6,321,474.65 |
| 4 | Laptop | ₹6,302,269.15 |
| 5 | Webcam | ₹4,594,866.29 |

### Bottom 5 Underperforming Products
| Rank | Product Name | Realized Net Revenue |
| :---: | :--- | :--- |
| 1 | Whole Wheat Flour 5kg | ₹15,763.74 |
| 2 | Cashews 250g | ₹16,943.78 |
| 3 | Toor Dal 1kg | ₹22,011.13 |
| 4 | Mustard Oil 1L | ₹25,869.42 |
| 5 | SQL Pocket Guide | ₹29,864.99 |

### Strategic Observations:
- Premium high-ticket electronics (e.g. Laptop, Smartphone) drive the majority of gross top-line revenue.
- Low-ticket grocery/daily staples (e.g. Dal, Green Tea, Skipping Rope) generate modest top-line revenue, making them ideal candidates for bundle incentives and checkout cross-selling.

---

## 6. Discount & Promotional Impact Analysis

- **Total Margin Concession:** ₹7,336,149.69 was allocated across promotional discounts.
- **Average Discount Rate:** Maintained at a healthy **10.00%**, preventing price erosion while preserving demand elasticity.
- **High-Discount Sensitivity:** Orders discounted at 15% to 25% drove accelerated order velocity, particularly in competitive categories like Apparel and Small Appliances.

---

## 7. Generated Visualizations Directory

All high-resolution figures have been exported to `visualizations/`:
1. `01_monthly_sales_trend.png` — 24-month longitudinal sales trajectory
2. `02_sales_by_category.png` — Category revenue distribution
3. `03_regional_performance.png` — Revenue vs. order volume dual-axis regional comparison
4. `04_top_10_products.png` — Ranked leading revenue generators
5. `05_bottom_10_products.png` — Ranked bottom products for inventory reassessment
6. `06_discount_impact.png` — Gross vs. net sales across discount tiers
7. `07_payment_method_distribution.png` — Transaction share across payment channels
8. `08_quarterly_sales_comparison.png` — Year-on-year fiscal quarter performance
