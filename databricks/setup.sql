-- ============================================================
-- Retail Analytics Dashboard — Delta Table Setup
-- Run this once in your Databricks workspace
-- ============================================================

CREATE SCHEMA IF NOT EXISTS retail;

-- ============================================================
-- SALES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS retail.sales (
    sale_id           STRING        COMMENT 'Unique transaction identifier',
    sale_date         DATE          COMMENT 'Date of transaction',
    outlet_id         STRING        COMMENT 'Store/outlet identifier',
    outlet_name       STRING        COMMENT 'Human-readable outlet name',
    region            STRING        COMMENT 'Geographic region (e.g. UAE, KSA)',
    brand             STRING        COMMENT 'Brand name (e.g. M&S, ACE, IKEA)',
    product_id        STRING        COMMENT 'SKU identifier',
    product_name      STRING        COMMENT 'Product description',
    category          STRING        COMMENT 'Product category',
    quantity          INT           COMMENT 'Units sold',
    unit_price        DECIMAL(10,2) COMMENT 'Selling price per unit',
    cost_price        DECIMAL(10,2) COMMENT 'Cost per unit',
    gross_revenue     DECIMAL(12,2) COMMENT 'quantity * unit_price',
    gross_margin      DECIMAL(12,2) COMMENT 'gross_revenue - (quantity * cost_price)',
    transaction_count INT           COMMENT '1 per row — used for aggregation'
)
USING DELTA
PARTITIONED BY (region, sale_date)
COMMENT 'Core sales fact table';

-- ============================================================
-- INVENTORY TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS retail.inventory (
    product_id       STRING        COMMENT 'SKU identifier',
    outlet_id        STRING        COMMENT 'Store/outlet identifier',
    region           STRING        COMMENT 'Geographic region',
    brand            STRING        COMMENT 'Brand name',
    stock_quantity   INT           COMMENT 'Units on hand',
    unit_cost        DECIMAL(10,2) COMMENT 'Cost per unit',
    inventory_value  DECIMAL(12,2) COMMENT 'stock_quantity * unit_cost',
    snapshot_date    DATE          COMMENT 'Date of inventory snapshot'
)
USING DELTA
PARTITIONED BY (region, snapshot_date)
COMMENT 'Daily inventory snapshot table';

-- ============================================================
-- OUTLETS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS retail.outlets (
    outlet_id    STRING  COMMENT 'Unique outlet identifier',
    outlet_name  STRING  COMMENT 'Human-readable outlet name',
    region       STRING  COMMENT 'Geographic region',
    brand        STRING  COMMENT 'Brand name',
    city         STRING  COMMENT 'City location',
    is_active    BOOLEAN COMMENT 'Whether the outlet is currently operating'
)
USING DELTA
COMMENT 'Outlet/store dimension table';

-- ============================================================
-- OPTIMIZE & Z-ORDER (run after loading data)
-- ============================================================
-- OPTIMIZE retail.sales ZORDER BY (brand, outlet_id);
-- OPTIMIZE retail.inventory ZORDER BY (brand, outlet_id);
