-- ============================================================================
-- Script 2: Data Loading & ETL Procedures
-- Database Engine: Oracle SQL
-- Project: Sales Performance Dashboard
-- ============================================================================

/*
================================================================================
INSTRUCTIONS FOR LOADING DATA INTO ORACLE SQL
================================================================================

METHOD A: Using Oracle SQL Developer (GUI - Recommended for Students)
--------------------------------------------------------------------------------
1. Open Oracle SQL Developer and connect to your Oracle database schema.
2. In the 'Connections' panel, expand Tables -> Right-click on 'STGSALESCLEAN'
   and select 'Import Data...'.
3. Browse and select your processed CSV file:
   Path: Sales_Performance_Dashboard/data/processed/sales_clean.csv
4. In the Data Import Wizard:
   - Format: Delimited (Comma)
   - Header: Checked (Line 1 contains column names)
   - Encoding: UTF-8
5. Click Next -> Set Import Method: Insert -> Verify column mappings -> Finish.
6. Once the staging table is populated, run Step 2, Step 3, and Step 4 below to
   populate the dimensional Star Schema tables automatically.

METHOD B: Using Oracle SQL*Loader (sqlldr CLI)
--------------------------------------------------------------------------------
Command:
sqlldr userid=username/password@XE control=sales_loader.ctl log=sales_loader.log

================================================================================
*/

-- ============================================================================
-- STEP 1: Populate DimDate (Generates all calendar days for 2023 - 2024)
-- ============================================================================
INSERT INTO DimDate (
    DateKey,
    FullDate,
    CalendarYear,
    CalendarQuarter,
    MonthNumber,
    MonthName,
    DayOfWeek,
    IsWeekend
)
WITH DateGenerator AS (
    SELECT TO_DATE('2023-01-01', 'YYYY-MM-DD') + LEVEL - 1 AS CurrDate
    FROM DUAL
    CONNECT BY LEVEL <= (TO_DATE('2024-12-31', 'YYYY-MM-DD') - TO_DATE('2023-01-01', 'YYYY-MM-DD') + 1)
)
SELECT
    TO_NUMBER(TO_CHAR(CurrDate, 'YYYYMMDD')) AS DateKey,
    CurrDate AS FullDate,
    TO_NUMBER(TO_CHAR(CurrDate, 'YYYY')) AS CalendarYear,
    'Q' || TO_CHAR(CurrDate, 'Q') AS CalendarQuarter,
    TO_NUMBER(TO_CHAR(CurrDate, 'MM')) AS MonthNumber,
    TRIM(TO_CHAR(CurrDate, 'Month')) AS MonthName,
    TRIM(TO_CHAR(CurrDate, 'Day')) AS DayOfWeek,
    CASE WHEN TO_CHAR(CurrDate, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('SAT', 'SUN') THEN 'Y' ELSE 'N' END AS IsWeekend
FROM DateGenerator;

COMMIT;

-- ============================================================================
-- STEP 2: Populate DimRegion
-- ============================================================================
INSERT INTO DimRegion (RegionID, RegionName, Country) VALUES (1, 'North', 'India');
INSERT INTO DimRegion (RegionID, RegionName, Country) VALUES (2, 'South', 'India');
INSERT INTO DimRegion (RegionID, RegionName, Country) VALUES (3, 'East', 'India');
INSERT INTO DimRegion (RegionID, RegionName, Country) VALUES (4, 'West', 'India');
INSERT INTO DimRegion (RegionID, RegionName, Country) VALUES (5, 'Central', 'India');

COMMIT;

-- ============================================================================
-- STEP 3: Populate DimCustomer & DimProduct from Staging Data
-- Run this AFTER importing CSV data into StgSalesClean!
-- ============================================================================

-- Populate DimCustomer
INSERT INTO DimCustomer (CustomerID, CustomerName, RegionID)
SELECT 
    s.CustomerID,
    MIN(s.CustomerName) AS CustomerName,
    MIN(r.RegionID) AS RegionID
FROM StgSalesClean s
LEFT JOIN DimRegion r ON TRIM(s.Region) = r.RegionName
WHERE s.CustomerID IS NOT NULL
GROUP BY s.CustomerID;

COMMIT;

-- Populate DimProduct
INSERT INTO DimProduct (ProductID, ProductName, Category, StandardPrice)
SELECT
    s.ProductID,
    MIN(s.ProductName) AS ProductName,
    MIN(s.Category) AS Category,
    ROUND(AVG(s.UnitPrice), 2) AS StandardPrice
FROM StgSalesClean s
WHERE s.ProductID IS NOT NULL
GROUP BY s.ProductID;

COMMIT;

-- ============================================================================
-- STEP 4: Populate FactSales from Staging Data
-- ============================================================================
INSERT INTO FactSales (
    OrderID,
    DateKey,
    CustomerID,
    ProductID,
    RegionID,
    Quantity,
    UnitPrice,
    DiscountRate,
    GrossSales,
    DiscountAmount,
    NetSales,
    PaymentMethod
)
SELECT
    s.OrderID,
    TO_NUMBER(TO_CHAR(TO_DATE(s.OrderDate, 'YYYY-MM-DD'), 'YYYYMMDD')) AS DateKey,
    s.CustomerID,
    s.ProductID,
    NVL(r.RegionID, 1) AS RegionID,
    s.Quantity,
    s.UnitPrice,
    s.Discount AS DiscountRate,
    s.GrossSales,
    s.DiscountAmount,
    s.NetSales,
    s.PaymentMethod
FROM StgSalesClean s
LEFT JOIN DimRegion r ON TRIM(s.Region) = r.RegionName;

COMMIT;

-- ============================================================================
-- Verification Check
-- ============================================================================
SELECT 'DimDate' AS TableName, COUNT(*) AS RecordCount FROM DimDate
UNION ALL
SELECT 'DimRegion', COUNT(*) FROM DimRegion
UNION ALL
SELECT 'DimCustomer', COUNT(*) FROM DimCustomer
UNION ALL
SELECT 'DimProduct', COUNT(*) FROM DimProduct
UNION ALL
SELECT 'FactSales', COUNT(*) FROM FactSales;
