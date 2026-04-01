-- ============================================================
-- Retail Analytics Dashboard — Sample Data
-- Run after setup.sql to populate tables for development/testing
-- ============================================================

-- Outlets
INSERT INTO retail.outlets VALUES
('O001', 'M&S Dubai Mall',          'UAE', 'M&S',  'Dubai',  true),
('O002', 'M&S Mall of Emirates',    'UAE', 'M&S',  'Dubai',  true),
('O003', 'M&S Abu Dhabi Mall',      'UAE', 'M&S',  'Abu Dhabi', true),
('O004', 'ACE Festival City',       'UAE', 'ACE',  'Dubai',  true),
('O005', 'ACE Mirdif City Centre',  'UAE', 'ACE',  'Dubai',  true),
('O006', 'IKEA Dubai Festival City','UAE', 'IKEA', 'Dubai',  true),
('O007', 'IKEA Abu Dhabi',          'UAE', 'IKEA', 'Abu Dhabi', true),
('O008', 'M&S Riyadh Park',         'KSA', 'M&S',  'Riyadh', true),
('O009', 'M&S Red Sea Mall',        'KSA', 'M&S',  'Jeddah', true),
('O010', 'ACE Riyadh',              'KSA', 'ACE',  'Riyadh', true),
('O011', 'IKEA Jeddah',             'KSA', 'IKEA', 'Jeddah', true),
('O012', 'M&S The Avenues',         'KWT', 'M&S',  'Kuwait City', true),
('O013', 'ACE The Avenues',         'KWT', 'ACE',  'Kuwait City', true);

-- ============================================================
-- Sales Data (last 13 months for YoY comparison)
-- ============================================================

-- Helper: generate sales rows
-- UAE / M&S — strong performer
INSERT INTO retail.sales
SELECT
    CONCAT('TXN-', CAST(id AS STRING)) AS sale_id,
    sale_date,
    outlet_id,
    outlet_name,
    region,
    brand,
    product_id,
    product_name,
    category,
    quantity,
    unit_price,
    cost_price,
    ROUND(quantity * unit_price, 2)                         AS gross_revenue,
    ROUND(quantity * unit_price - quantity * cost_price, 2) AS gross_margin,
    1                                                        AS transaction_count
FROM (
    SELECT
        EXPLODE(SEQUENCE(1, 2000)) AS id,
        DATE_ADD('2024-01-01', CAST(RAND() * 455 AS INT)) AS sale_date,
        CASE WHEN RAND() < 0.5 THEN 'O001' ELSE 'O002' END AS outlet_id,
        CASE WHEN RAND() < 0.5 THEN 'M&S Dubai Mall' ELSE 'M&S Mall of Emirates' END AS outlet_name,
        'UAE'   AS region,
        'M&S'   AS brand,
        CONCAT('SKU-', CAST(CAST(RAND() * 50 AS INT) AS STRING)) AS product_id,
        CASE CAST(RAND() * 5 AS INT)
            WHEN 0 THEN 'Mens Shirt'
            WHEN 1 THEN 'Womens Dress'
            WHEN 2 THEN 'Kids Jeans'
            WHEN 3 THEN 'Accessories'
            ELSE 'Home Textiles'
        END AS product_name,
        CASE CAST(RAND() * 3 AS INT)
            WHEN 0 THEN 'Apparel'
            WHEN 1 THEN 'Kids'
            ELSE 'Home'
        END AS category,
        CAST(RAND() * 4 + 1 AS INT)             AS quantity,
        ROUND(RAND() * 200 + 50, 2)             AS unit_price,
        ROUND(RAND() * 100 + 20, 2)             AS cost_price
);

-- UAE / ACE
INSERT INTO retail.sales
SELECT
    CONCAT('TXN-ACE-', CAST(id AS STRING)) AS sale_id,
    DATE_ADD('2024-01-01', CAST(RAND() * 455 AS INT)) AS sale_date,
    CASE WHEN RAND() < 0.6 THEN 'O004' ELSE 'O005' END AS outlet_id,
    CASE WHEN RAND() < 0.6 THEN 'ACE Festival City' ELSE 'ACE Mirdif City Centre' END AS outlet_name,
    'UAE' AS region,
    'ACE' AS brand,
    CONCAT('SKU-ACE-', CAST(CAST(RAND() * 40 AS INT) AS STRING)) AS product_id,
    CASE CAST(RAND() * 4 AS INT)
        WHEN 0 THEN 'Power Tools'
        WHEN 1 THEN 'Garden Furniture'
        WHEN 2 THEN 'Storage Solutions'
        ELSE 'Paint & Decor'
    END AS product_name,
    CASE CAST(RAND() * 3 AS INT)
        WHEN 0 THEN 'Tools'
        WHEN 1 THEN 'Garden'
        ELSE 'Decor'
    END AS category,
    CAST(RAND() * 3 + 1 AS INT)   AS quantity,
    ROUND(RAND() * 300 + 30, 2)   AS unit_price,
    ROUND(RAND() * 150 + 15, 2)   AS cost_price,
    ROUND(quantity * unit_price, 2)                         AS gross_revenue,
    ROUND(quantity * unit_price - quantity * cost_price, 2) AS gross_margin,
    1                                                        AS transaction_count
FROM (SELECT EXPLODE(SEQUENCE(1, 1500)) AS id);

-- UAE / IKEA
INSERT INTO retail.sales
SELECT
    CONCAT('TXN-IKEA-', CAST(id AS STRING)) AS sale_id,
    DATE_ADD('2024-01-01', CAST(RAND() * 455 AS INT)) AS sale_date,
    CASE WHEN RAND() < 0.55 THEN 'O006' ELSE 'O007' END AS outlet_id,
    CASE WHEN RAND() < 0.55 THEN 'IKEA Dubai Festival City' ELSE 'IKEA Abu Dhabi' END AS outlet_name,
    'UAE' AS region,
    'IKEA' AS brand,
    CONCAT('SKU-IKEA-', CAST(CAST(RAND() * 60 AS INT) AS STRING)) AS product_id,
    CASE CAST(RAND() * 4 AS INT)
        WHEN 0 THEN 'Sofa'
        WHEN 1 THEN 'Bookshelf'
        WHEN 2 THEN 'Bed Frame'
        ELSE 'Kitchen Storage'
    END AS product_name,
    CASE CAST(RAND() * 3 AS INT)
        WHEN 0 THEN 'Living Room'
        WHEN 1 THEN 'Bedroom'
        ELSE 'Kitchen'
    END AS category,
    CAST(RAND() * 2 + 1 AS INT)   AS quantity,
    ROUND(RAND() * 800 + 100, 2)  AS unit_price,
    ROUND(RAND() * 400 + 50, 2)   AS cost_price,
    ROUND(quantity * unit_price, 2)                         AS gross_revenue,
    ROUND(quantity * unit_price - quantity * cost_price, 2) AS gross_margin,
    1                                                        AS transaction_count
FROM (SELECT EXPLODE(SEQUENCE(1, 1200)) AS id);

-- KSA / M&S (slightly underperforming vs UAE)
INSERT INTO retail.sales
SELECT
    CONCAT('TXN-KSA-', CAST(id AS STRING)) AS sale_id,
    DATE_ADD('2024-01-01', CAST(RAND() * 455 AS INT)) AS sale_date,
    CASE WHEN RAND() < 0.55 THEN 'O008' ELSE 'O009' END AS outlet_id,
    CASE WHEN RAND() < 0.55 THEN 'M&S Riyadh Park' ELSE 'M&S Red Sea Mall' END AS outlet_name,
    'KSA' AS region,
    'M&S' AS brand,
    CONCAT('SKU-', CAST(CAST(RAND() * 50 AS INT) AS STRING)) AS product_id,
    CASE CAST(RAND() * 4 AS INT)
        WHEN 0 THEN 'Mens Shirt'
        WHEN 1 THEN 'Womens Dress'
        WHEN 2 THEN 'Kids Jeans'
        ELSE 'Accessories'
    END AS product_name,
    CASE CAST(RAND() * 2 AS INT)
        WHEN 0 THEN 'Apparel'
        ELSE 'Kids'
    END AS category,
    CAST(RAND() * 3 + 1 AS INT)   AS quantity,
    ROUND(RAND() * 180 + 40, 2)   AS unit_price,
    ROUND(RAND() * 90 + 20, 2)    AS cost_price,
    ROUND(quantity * unit_price, 2)                         AS gross_revenue,
    ROUND(quantity * unit_price - quantity * cost_price, 2) AS gross_margin,
    1                                                        AS transaction_count
FROM (SELECT EXPLODE(SEQUENCE(1, 1000)) AS id);

-- Inventory snapshot (latest)
INSERT INTO retail.inventory
SELECT
    CONCAT('SKU-', CAST(id AS STRING))    AS product_id,
    outlet_id,
    region,
    brand,
    CAST(RAND() * 200 + 10 AS INT)        AS stock_quantity,
    ROUND(RAND() * 150 + 20, 2)           AS unit_cost,
    ROUND(stock_quantity * unit_cost, 2)  AS inventory_value,
    CURRENT_DATE()                         AS snapshot_date
FROM (
    SELECT id, outlet_id, region, brand
    FROM (SELECT EXPLODE(SEQUENCE(1, 30)) AS id)
    CROSS JOIN (
        SELECT outlet_id, region, brand FROM retail.outlets WHERE is_active = true
    )
);
