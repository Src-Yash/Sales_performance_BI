-- ============================================================================
-- Script 1: Database Schema Creation (Star Schema Architecture)
-- Database Engine: Oracle SQL (Compatible with Oracle 11g, 12c, 19c, 21c, 23ai)
-- Project: Sales Performance Dashboard
-- ============================================================================

-- Drop existing tables in reverse dependency order (if re-running script)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE FactSales CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DimProduct CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DimCustomer CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DimRegion CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DimDate CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

-- ============================================================================
-- 1. DimRegion: Geographic Territories
-- ============================================================================
CREATE TABLE DimRegion (
    RegionID        NUMBER(5)           NOT NULL,
    RegionName      VARCHAR2(50)        NOT NULL,
    Country         VARCHAR2(50)        DEFAULT 'India' NOT NULL,
    CONSTRAINT pk_dim_region PRIMARY KEY (RegionID),
    CONSTRAINT uq_dim_region_name UNIQUE (RegionName)
);

COMMENT ON TABLE DimRegion IS 'Dimension storing standardized geographical sales regions';
COMMENT ON COLUMN DimRegion.RegionID IS 'Primary key identifier for region';
COMMENT ON COLUMN DimRegion.RegionName IS 'Territory name (North, South, East, West, Central)';

-- ============================================================================
-- 2. DimCustomer: Customer Master
-- ============================================================================
CREATE TABLE DimCustomer (
    CustomerID      VARCHAR2(20)        NOT NULL,
    CustomerName    VARCHAR2(100)       NOT NULL,
    RegionID        NUMBER(5),
    CONSTRAINT pk_dim_customer PRIMARY KEY (CustomerID),
    CONSTRAINT fk_customer_region FOREIGN KEY (RegionID) 
        REFERENCES DimRegion(RegionID)
);

COMMENT ON TABLE DimCustomer IS 'Dimension storing customer demographic and regional mapping';
COMMENT ON COLUMN DimCustomer.CustomerID IS 'Alphanumeric unique customer ID (e.g., CUST0001)';
COMMENT ON COLUMN DimCustomer.CustomerName IS 'Full name of retail customer';

-- ============================================================================
-- 3. DimProduct: Product Catalog
-- ============================================================================
CREATE TABLE DimProduct (
    ProductID       VARCHAR2(20)        NOT NULL,
    ProductName     VARCHAR2(150)       NOT NULL,
    Category        VARCHAR2(50)        NOT NULL,
    StandardPrice   NUMBER(12, 2)       NOT NULL,
    CONSTRAINT pk_dim_product PRIMARY KEY (ProductID),
    CONSTRAINT chk_product_price CHECK (StandardPrice >= 0)
);

COMMENT ON TABLE DimProduct IS 'Dimension catalog of retail products and categories';
COMMENT ON COLUMN DimProduct.ProductID IS 'Product SKU identifier (e.g., ELE0001)';
COMMENT ON COLUMN DimProduct.Category IS 'Standardized merchandise category';
COMMENT ON COLUMN DimProduct.StandardPrice IS 'Base catalog price in INR (₹)';

-- ============================================================================
-- 4. DimDate: Calendar & Time Hierarchy
-- ============================================================================
CREATE TABLE DimDate (
    DateKey         NUMBER(8)           NOT NULL, -- Format: YYYYMMDD
    FullDate        DATE                NOT NULL,
    CalendarYear    NUMBER(4)           NOT NULL,
    CalendarQuarter VARCHAR2(5)         NOT NULL, -- Q1, Q2, Q3, Q4
    MonthNumber     NUMBER(2)           NOT NULL, -- 1 to 12
    MonthName       VARCHAR2(20)        NOT NULL, -- January, February, etc.
    DayOfWeek       VARCHAR2(15)        NOT NULL, -- Monday, Tuesday, etc.
    IsWeekend       CHAR(1)             DEFAULT 'N' NOT NULL, -- Y / N
    CONSTRAINT pk_dim_date PRIMARY KEY (DateKey),
    CONSTRAINT uq_dim_date_fulldate UNIQUE (FullDate),
    CONSTRAINT chk_dim_date_weekend CHECK (IsWeekend IN ('Y', 'N'))
);

COMMENT ON TABLE DimDate IS 'Calendar dimension supporting temporal reporting hierarchies';
COMMENT ON COLUMN DimDate.DateKey IS 'Surrogate integer key formatted as YYYYMMDD';

-- ============================================================================
-- 5. FactSales: Grain: 1 Row per Order Transaction Line
-- ============================================================================
CREATE TABLE FactSales (
    OrderID         VARCHAR2(20)        NOT NULL,
    DateKey         NUMBER(8)           NOT NULL,
    CustomerID      VARCHAR2(20)        NOT NULL,
    ProductID       VARCHAR2(20)        NOT NULL,
    RegionID        NUMBER(5)           NOT NULL,
    Quantity        NUMBER(6)           NOT NULL,
    UnitPrice       NUMBER(12, 2)       NOT NULL,
    DiscountRate    NUMBER(5, 4)        DEFAULT 0.0000 NOT NULL,
    GrossSales      NUMBER(14, 2)       NOT NULL,
    DiscountAmount  NUMBER(14, 2)       DEFAULT 0.00 NOT NULL,
    NetSales        NUMBER(14, 2)       NOT NULL,
    PaymentMethod   VARCHAR2(50)        NOT NULL,
    CONSTRAINT pk_fact_sales PRIMARY KEY (OrderID),
    CONSTRAINT fk_fact_date FOREIGN KEY (DateKey) 
        REFERENCES DimDate(DateKey),
    CONSTRAINT fk_fact_customer FOREIGN KEY (CustomerID) 
        REFERENCES DimCustomer(CustomerID),
    CONSTRAINT fk_fact_product FOREIGN KEY (ProductID) 
        REFERENCES DimProduct(ProductID),
    CONSTRAINT fk_fact_region FOREIGN KEY (RegionID) 
        REFERENCES DimRegion(RegionID),
    CONSTRAINT chk_fact_qty CHECK (Quantity > 0),
    CONSTRAINT chk_fact_price CHECK (UnitPrice > 0),
    CONSTRAINT chk_fact_discount CHECK (DiscountRate BETWEEN 0.0 AND 1.0)
);

COMMENT ON TABLE FactSales IS 'Central fact table recording sales transactions and financial metrics';
COMMENT ON COLUMN FactSales.OrderID IS 'Unique sales order primary key';
COMMENT ON COLUMN FactSales.GrossSales IS 'Quantity * UnitPrice';
COMMENT ON COLUMN FactSales.DiscountAmount IS 'GrossSales * DiscountRate';
COMMENT ON COLUMN FactSales.NetSales IS 'GrossSales - DiscountAmount (Realized Revenue)';

-- Create performance indexes for relational joins and window analysis
CREATE INDEX idx_fact_date ON FactSales(DateKey);
CREATE INDEX idx_fact_product ON FactSales(ProductID);
CREATE INDEX idx_fact_customer ON FactSales(CustomerID);
CREATE INDEX idx_fact_region ON FactSales(RegionID);

-- Also create a denormalized staging / flat table for quick single-table imports
CREATE TABLE StgSalesClean (
    OrderID         VARCHAR2(20),
    OrderDate       VARCHAR2(20),
    CustomerID      VARCHAR2(20),
    CustomerName    VARCHAR2(100),
    ProductID       VARCHAR2(20),
    ProductName     VARCHAR2(150),
    Category        VARCHAR2(50),
    Region          VARCHAR2(50),
    Quantity        NUMBER(6),
    UnitPrice       NUMBER(12, 2),
    Discount        NUMBER(5, 4),
    PaymentMethod   VARCHAR2(50),
    GrossSales      NUMBER(14, 2),
    DiscountAmount  NUMBER(14, 2),
    NetSales        NUMBER(14, 2),
    SalesYear       NUMBER(4),
    SalesMonth      NUMBER(2),
    MonthName       VARCHAR2(20),
    Quarter         VARCHAR2(10)
);

COMMENT ON TABLE StgSalesClean IS 'Staging landing table for 1-to-1 CSV data import from sales_clean.csv';
