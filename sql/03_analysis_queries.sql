-- ============================================================================
-- Script 3: Analytical SQL Queries
-- Database Engine: Oracle SQL
-- Project: Sales Performance Dashboard
-- Description: 20 Advanced Analytical and Business Intelligence Queries
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Total Net Sales (Realized Commercial Revenue)
-- Purpose: Primary top-line revenue KPI
-- ----------------------------------------------------------------------------
SELECT 
    TO_CHAR(SUM(NetSales), 'FM999,999,999,990.00') AS Total_Net_Sales_INR
FROM FactSales;


-- ----------------------------------------------------------------------------
-- 2. Gross Sales (Total Sticker Price Value)
-- Purpose: Total revenue generated prior to promotional markdowns
-- ----------------------------------------------------------------------------
SELECT 
    TO_CHAR(SUM(GrossSales), 'FM999,999,999,990.00') AS Total_Gross_Sales_INR
FROM FactSales;


-- ----------------------------------------------------------------------------
-- 3. Total Discounts Granted & Effective Discount Rate
-- Purpose: Evaluate margin sacrificed to drive sales volume
-- ----------------------------------------------------------------------------
SELECT 
    TO_CHAR(SUM(DiscountAmount), 'FM999,999,999,990.00') AS Total_Discount_INR,
    ROUND((SUM(DiscountAmount) / SUM(GrossSales)) * 100, 2) AS Effective_Discount_Pct
FROM FactSales;


-- ----------------------------------------------------------------------------
-- 4. Total Number of Orders & Customer Reach
-- Purpose: Track volume of fulfilled transactions and unique buyers
-- ----------------------------------------------------------------------------
SELECT 
    COUNT(OrderID) AS Total_Orders,
    COUNT(DISTINCT CustomerID) AS Unique_Customers
FROM FactSales;


-- ----------------------------------------------------------------------------
-- 5. Total Physical Quantity (Units Sold)
-- Purpose: Inventory throughput and operational fulfillment load
-- ----------------------------------------------------------------------------
SELECT 
    TO_CHAR(SUM(Quantity), 'FM999,999,999') AS Total_Units_Sold,
    ROUND(AVG(Quantity), 2) AS Avg_Units_Per_Order
FROM FactSales;


-- ----------------------------------------------------------------------------
-- 6. Average Order Value (AOV)
-- Purpose: Commercial health check on average transaction basket size
-- ----------------------------------------------------------------------------
SELECT 
    TO_CHAR(ROUND(SUM(NetSales) / COUNT(OrderID), 2), 'FM999,999,990.00') AS Average_Order_Value_INR
FROM FactSales;


-- ----------------------------------------------------------------------------
-- 7. Monthly Sales Trend Analysis
-- Purpose: Examine month-by-month revenue trajectory over the 24-month horizon
-- ----------------------------------------------------------------------------
SELECT 
    d.CalendarYear,
    d.MonthNumber,
    d.MonthName,
    COUNT(f.OrderID) AS Order_Count,
    SUM(f.Quantity) AS Units_Sold,
    ROUND(SUM(f.NetSales), 2) AS Monthly_Net_Sales_INR
FROM FactSales f
JOIN DimDate d ON f.DateKey = d.DateKey
GROUP BY d.CalendarYear, d.MonthNumber, d.MonthName
ORDER BY d.CalendarYear, d.MonthNumber;


-- ----------------------------------------------------------------------------
-- 8. Quarterly Sales Performance
-- Purpose: Macro-level revenue review for executive management
-- ----------------------------------------------------------------------------
SELECT 
    d.CalendarYear,
    d.CalendarQuarter,
    COUNT(f.OrderID) AS Orders,
    ROUND(SUM(f.NetSales), 2) AS Quarterly_Revenue_INR,
    ROUND(AVG(f.NetSales), 2) AS Quarterly_AOV_INR
FROM FactSales f
JOIN DimDate d ON f.DateKey = d.DateKey
GROUP BY d.CalendarYear, d.CalendarQuarter
ORDER BY d.CalendarYear, d.CalendarQuarter;


-- ----------------------------------------------------------------------------
-- 9. Category-Wise Performance Breakdown
-- Purpose: Compare total revenue, units sold, and average price across categories
-- ----------------------------------------------------------------------------
SELECT 
    p.Category,
    COUNT(f.OrderID) AS Orders_Count,
    SUM(f.Quantity) AS Total_Units,
    ROUND(SUM(f.GrossSales), 2) AS Gross_Revenue_INR,
    ROUND(SUM(f.DiscountAmount), 2) AS Total_Discount_INR,
    ROUND(SUM(f.NetSales), 2) AS Net_Revenue_INR
FROM FactSales f
JOIN DimProduct p ON f.ProductID = p.ProductID
GROUP BY p.Category
ORDER BY Net_Revenue_INR DESC;


-- ----------------------------------------------------------------------------
-- 10. Regional Market Breakdown
-- Purpose: Assess sales distribution and market penetration across territories
-- ----------------------------------------------------------------------------
SELECT 
    r.RegionName,
    COUNT(f.OrderID) AS Orders_Count,
    SUM(f.Quantity) AS Total_Units,
    ROUND(SUM(f.NetSales), 2) AS Regional_Net_Sales_INR,
    ROUND(AVG(f.NetSales), 2) AS Regional_AOV_INR
FROM FactSales f
JOIN DimRegion r ON f.RegionID = r.RegionID
GROUP BY r.RegionName
ORDER BY Regional_Net_Sales_INR DESC;


-- ----------------------------------------------------------------------------
-- 11. Top 10 Revenue-Generating Products (Using DENSE_RANK)
-- Purpose: Identify commercial bestsellers and hero products
-- ----------------------------------------------------------------------------
WITH ProductSales AS (
    SELECT 
        p.ProductID,
        p.ProductName,
        p.Category,
        SUM(f.Quantity) AS Units_Sold,
        SUM(f.NetSales) AS Total_Net_Sales,
        DENSE_RANK() OVER (ORDER BY SUM(f.NetSales) DESC) AS Sales_Rank
    FROM FactSales f
    JOIN DimProduct p ON f.ProductID = p.ProductID
    GROUP BY p.ProductID, p.ProductName, p.Category
)
SELECT 
    Sales_Rank,
    ProductID,
    ProductName,
    Category,
    Units_Sold,
    ROUND(Total_Net_Sales, 2) AS Net_Sales_INR
FROM ProductSales
WHERE Sales_Rank <= 10
ORDER BY Sales_Rank;


-- ----------------------------------------------------------------------------
-- 12. Bottom 10 Underperforming Products
-- Purpose: Surface low-velocity items for bundling or catalog pruning
-- ----------------------------------------------------------------------------
WITH ProductSales AS (
    SELECT 
        p.ProductID,
        p.ProductName,
        p.Category,
        SUM(f.Quantity) AS Units_Sold,
        SUM(f.NetSales) AS Total_Net_Sales,
        DENSE_RANK() OVER (ORDER BY SUM(f.NetSales) ASC) AS Low_Sales_Rank
    FROM FactSales f
    JOIN DimProduct p ON f.ProductID = p.ProductID
    GROUP BY p.ProductID, p.ProductName, p.Category
)
SELECT 
    Low_Sales_Rank,
    ProductID,
    ProductName,
    Category,
    Units_Sold,
    ROUND(Total_Net_Sales, 2) AS Net_Sales_INR
FROM ProductSales
WHERE Low_Sales_Rank <= 10
ORDER BY Low_Sales_Rank;


-- ----------------------------------------------------------------------------
-- 13. Best-Performing Region & Its Category Leader
-- Purpose: Identify what drives the top region's success
-- ----------------------------------------------------------------------------
WITH BestRegion AS (
    SELECT RegionID
    FROM (
        SELECT RegionID, SUM(NetSales) AS Total_Rev
        FROM FactSales
        GROUP BY RegionID
        ORDER BY Total_Rev DESC
    )
    WHERE ROWNUM = 1
)
SELECT 
    r.RegionName,
    p.Category,
    ROUND(SUM(f.NetSales), 2) AS Category_Revenue_INR
FROM FactSales f
JOIN DimRegion r ON f.RegionID = r.RegionID
JOIN DimProduct p ON f.ProductID = p.ProductID
WHERE f.RegionID = (SELECT RegionID FROM BestRegion)
GROUP BY r.RegionName, p.Category
ORDER BY Category_Revenue_INR DESC;


-- ----------------------------------------------------------------------------
-- 14. Category-Wise Revenue Percentage of Total Company Sales
-- Purpose: Ratio-to-Report analytical function demo
-- ----------------------------------------------------------------------------
SELECT 
    p.Category,
    ROUND(SUM(f.NetSales), 2) AS Category_Net_Sales_INR,
    ROUND(RATIO_TO_REPORT(SUM(f.NetSales)) OVER () * 100, 2) AS Revenue_Share_Pct
FROM FactSales f
JOIN DimProduct p ON f.ProductID = p.ProductID
GROUP BY p.Category
ORDER BY Category_Net_Sales_INR DESC;


-- ----------------------------------------------------------------------------
-- 15. Month-over-Month (MoM) Sales Growth Analysis (LAG Window Function)
-- Purpose: Measure sequential revenue momentum and pinpoint inflection points
-- ----------------------------------------------------------------------------
WITH MonthlyData AS (
    SELECT 
        d.CalendarYear,
        d.MonthNumber,
        d.MonthName,
        SUM(f.NetSales) AS Current_Month_Sales
    FROM FactSales f
    JOIN DimDate d ON f.DateKey = d.DateKey
    GROUP BY d.CalendarYear, d.MonthNumber, d.MonthName
)
SELECT 
    CalendarYear,
    MonthNumber,
    MonthName,
    ROUND(Current_Month_Sales, 2) AS Current_Sales_INR,
    ROUND(LAG(Current_Month_Sales, 1) OVER (ORDER BY CalendarYear, MonthNumber), 2) AS Prior_Month_Sales_INR,
    ROUND(
        ((Current_Month_Sales - LAG(Current_Month_Sales, 1) OVER (ORDER BY CalendarYear, MonthNumber)) 
        / NULLIF(LAG(Current_Month_Sales, 1) OVER (ORDER BY CalendarYear, MonthNumber), 0)) * 100, 
        2
    ) AS MoM_Growth_Pct
FROM MonthlyData
ORDER BY CalendarYear, MonthNumber;


-- ----------------------------------------------------------------------------
-- 16. Cumulative Running Total of Sales (Window Frame Function)
-- Purpose: Monitor cumulative progress towards annual enterprise targets
-- ----------------------------------------------------------------------------
SELECT 
    d.CalendarYear,
    d.MonthNumber,
    d.MonthName,
    ROUND(SUM(f.NetSales), 2) AS Monthly_Sales_INR,
    ROUND(
        SUM(SUM(f.NetSales)) OVER (
            PARTITION BY d.CalendarYear 
            ORDER BY d.MonthNumber 
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 
        2
    ) AS Cumulative_YTD_Sales_INR
FROM FactSales f
JOIN DimDate d ON f.DateKey = d.DateKey
GROUP BY d.CalendarYear, d.MonthNumber, d.MonthName
ORDER BY d.CalendarYear, d.MonthNumber;


-- ----------------------------------------------------------------------------
-- 17. Ranking Products Within Each Category (PARTITION BY Window Function)
-- Purpose: Pinpoint top 3 winners inside every individual merchandising category
-- ----------------------------------------------------------------------------
WITH RankedProducts AS (
    SELECT 
        p.Category,
        p.ProductName,
        SUM(f.NetSales) AS Category_Product_Sales,
        DENSE_RANK() OVER (
            PARTITION BY p.Category 
            ORDER BY SUM(f.NetSales) DESC
        ) AS Rank_In_Category
    FROM FactSales f
    JOIN DimProduct p ON f.ProductID = p.ProductID
    GROUP BY p.Category, p.ProductName
)
SELECT 
    Category,
    Rank_In_Category,
    ProductName,
    ROUND(Category_Product_Sales, 2) AS Sales_INR
FROM RankedProducts
WHERE Rank_In_Category <= 3
ORDER BY Category, Rank_In_Category;


-- ----------------------------------------------------------------------------
-- 18. Discount Tier Impact Analysis
-- Purpose: Analyze discount sensitivity, order velocity, and margin capture
-- ----------------------------------------------------------------------------
SELECT 
    CASE 
        WHEN DiscountRate = 0 THEN '0% No Discount'
        WHEN DiscountRate <= 0.05 THEN '1% - 5% Low'
        WHEN DiscountRate <= 0.15 THEN '6% - 15% Moderate'
        ELSE '16% - 25% Heavy'
    END AS Discount_Tier,
    COUNT(OrderID) AS Total_Orders,
    SUM(Quantity) AS Total_Units,
    ROUND(SUM(GrossSales), 2) AS Gross_Sales_INR,
    ROUND(SUM(DiscountAmount), 2) AS Discount_Amount_INR,
    ROUND(SUM(NetSales), 2) AS Net_Sales_INR,
    ROUND((SUM(DiscountAmount) / SUM(GrossSales)) * 100, 2) AS Effective_Disc_Pct
FROM FactSales
GROUP BY 
    CASE 
        WHEN DiscountRate = 0 THEN '0% No Discount'
        WHEN DiscountRate <= 0.05 THEN '1% - 5% Low'
        WHEN DiscountRate <= 0.15 THEN '6% - 15% Moderate'
        ELSE '16% - 25% Heavy'
    END
ORDER BY Total_Orders DESC;


-- ----------------------------------------------------------------------------
-- 19. Customer-Level Sales & VIP Segment Identification
-- Purpose: Identify top 10 most valuable accounts for loyalty incentives
-- ----------------------------------------------------------------------------
SELECT 
    c.CustomerID,
    c.CustomerName,
    r.RegionName,
    COUNT(f.OrderID) AS Lifetime_Orders,
    SUM(f.Quantity) AS Lifetime_Units,
    ROUND(SUM(f.NetSales), 2) AS Lifetime_Net_Spend_INR
FROM FactSales f
JOIN DimCustomer c ON f.CustomerID = c.CustomerID
JOIN DimRegion r ON f.RegionID = r.RegionID
GROUP BY c.CustomerID, c.CustomerName, r.RegionName
ORDER BY Lifetime_Net_Spend_INR DESC
FETCH FIRST 10 ROWS ONLY;


-- ----------------------------------------------------------------------------
-- 20. Payment Channel Performance & Average Basket Size
-- Purpose: Track digital adoption and financial settlement method shares
-- ----------------------------------------------------------------------------
SELECT 
    f.PaymentMethod,
    COUNT(f.OrderID) AS Transaction_Count,
    ROUND(RATIO_TO_REPORT(COUNT(f.OrderID)) OVER () * 100, 2) AS Transaction_Share_Pct,
    ROUND(SUM(f.NetSales), 2) AS Total_Turnover_INR,
    ROUND(AVG(f.NetSales), 2) AS Avg_Transaction_Value_INR
FROM FactSales f
GROUP BY f.PaymentMethod
ORDER BY Total_Turnover_INR DESC;
