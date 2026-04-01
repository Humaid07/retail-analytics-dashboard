-- ============================================================
-- Retail Analytics Dashboard — Databricks Views
-- Run after setup.sql
-- ============================================================

-- KPI Summary View
CREATE OR REPLACE VIEW retail.vw_kpi_summary AS
SELECT
    region,
    brand,
    sale_date,
    SUM(gross_revenue)                                          AS revenue,
    SUM(gross_margin)                                           AS margin,
    COUNT(DISTINCT sale_id)                                     AS transactions,
    SUM(gross_revenue) / NULLIF(COUNT(DISTINCT sale_id), 0)    AS aov,
    SUM(quantity)                                               AS units_sold
FROM retail.sales
GROUP BY region, brand, sale_date;

-- Outlet Performance View
CREATE OR REPLACE VIEW retail.vw_outlet_performance AS
SELECT
    s.outlet_id,
    o.outlet_name,
    o.region,
    o.brand,
    o.city,
    o.is_active,
    SUM(s.gross_revenue)                                        AS revenue,
    SUM(s.gross_margin)                                         AS margin,
    ROUND(SUM(s.gross_margin) / NULLIF(SUM(s.gross_revenue), 0) * 100, 2) AS margin_pct,
    COUNT(DISTINCT s.sale_id)                                   AS transactions,
    SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT s.sale_id), 0) AS aov
FROM retail.sales s
JOIN retail.outlets o ON s.outlet_id = o.outlet_id
GROUP BY s.outlet_id, o.outlet_name, o.region, o.brand, o.city, o.is_active;

-- Monthly Trends View
CREATE OR REPLACE VIEW retail.vw_monthly_trends AS
SELECT
    region,
    brand,
    DATE_TRUNC('month', sale_date)                             AS month,
    SUM(gross_revenue)                                          AS revenue,
    SUM(gross_margin)                                           AS margin,
    COUNT(DISTINCT sale_id)                                     AS transactions,
    SUM(quantity)                                               AS units_sold
FROM retail.sales
GROUP BY region, brand, DATE_TRUNC('month', sale_date);

-- Category Performance View
CREATE OR REPLACE VIEW retail.vw_category_performance AS
SELECT
    region,
    brand,
    category,
    SUM(gross_revenue)                                          AS revenue,
    SUM(gross_margin)                                           AS margin,
    ROUND(SUM(gross_margin) / NULLIF(SUM(gross_revenue), 0) * 100, 2) AS margin_pct,
    SUM(quantity)                                               AS units_sold
FROM retail.sales
GROUP BY region, brand, category;
