"""
SQL Builder — maps classified intents to pre-written, parameterized SQL templates.

SAFETY RULE: User input NEVER touches SQL strings directly.
All values are passed as named parameters (:param) to the Databricks connector.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ── SQL Templates ─────────────────────────────────────────────────────────────
# Each template uses :named_param placeholders.
# The Databricks SQL connector handles escaping.

TEMPLATES: dict[str, str] = {

    "kpi_lookup": """
        SELECT
            SUM(gross_revenue)                                              AS total_sales,
            SUM(gross_margin)                                               AS total_margin,
            COUNT(DISTINCT sale_id)                                         AS transactions,
            SUM(gross_revenue) / NULLIF(COUNT(DISTINCT sale_id), 0)        AS aov,
            ROUND(SUM(gross_margin) / NULLIF(SUM(gross_revenue), 0) * 100, 2) AS margin_pct
        FROM retail.sales
        WHERE sale_date BETWEEN :start_date AND :end_date
          AND (:region IS NULL OR region = :region)
          AND (:brand  IS NULL OR brand  = :brand)
    """,

    "outlet_query": """
        SELECT
            o.outlet_id,
            o.outlet_name,
            o.region,
            o.brand,
            o.city,
            COUNT(DISTINCT o.outlet_id)                                     AS outlet_count,
            SUM(s.gross_revenue)                                            AS revenue,
            SUM(s.gross_margin)                                             AS margin,
            ROUND(SUM(s.gross_margin) / NULLIF(SUM(s.gross_revenue),0)*100,2) AS margin_pct,
            COUNT(DISTINCT s.sale_id)                                       AS transactions
        FROM retail.outlets o
        LEFT JOIN retail.sales s
               ON o.outlet_id = s.outlet_id
              AND s.sale_date BETWEEN :start_date AND :end_date
        WHERE o.is_active = true
          AND (:region IS NULL OR o.region = :region)
          AND (:brand  IS NULL OR o.brand  = :brand)
        GROUP BY o.outlet_id, o.outlet_name, o.region, o.brand, o.city
        ORDER BY revenue DESC NULLS LAST
        LIMIT 50
    """,

    "trend_analysis": """
        SELECT
            DATE_TRUNC('month', sale_date)                                  AS month,
            SUM(gross_revenue)                                              AS revenue,
            SUM(gross_margin)                                               AS margin,
            COUNT(DISTINCT sale_id)                                         AS transactions,
            SUM(quantity)                                                   AS units_sold
        FROM retail.sales
        WHERE sale_date BETWEEN :start_date AND :end_date
          AND (:region IS NULL OR region = :region)
          AND (:brand  IS NULL OR brand  = :brand)
        GROUP BY DATE_TRUNC('month', sale_date)
        ORDER BY month
    """,

    "comparison": """
        WITH current_period AS (
            SELECT
                SUM(gross_revenue)              AS revenue,
                SUM(gross_margin)               AS margin,
                COUNT(DISTINCT sale_id)         AS transactions
            FROM retail.sales
            WHERE sale_date BETWEEN :start_date AND :end_date
              AND (:region IS NULL OR region = :region)
              AND (:brand  IS NULL OR brand  = :brand)
        ),
        compare_period AS (
            SELECT
                SUM(gross_revenue)              AS revenue,
                SUM(gross_margin)               AS margin,
                COUNT(DISTINCT sale_id)         AS transactions
            FROM retail.sales
            WHERE sale_date BETWEEN :compare_start AND :compare_end
              AND (:region IS NULL OR region = :region)
              AND (:brand  IS NULL OR brand  = :brand)
        )
        SELECT
            c.revenue                                                       AS current_revenue,
            p.revenue                                                       AS compare_revenue,
            ROUND((c.revenue - p.revenue) / NULLIF(p.revenue, 0) * 100, 2) AS revenue_change_pct,
            c.margin                                                        AS current_margin,
            p.margin                                                        AS compare_margin,
            ROUND((c.margin - p.margin) / NULLIF(p.margin, 0) * 100, 2)   AS margin_change_pct,
            c.transactions                                                  AS current_transactions,
            p.transactions                                                  AS compare_transactions,
            ROUND((c.transactions - p.transactions) / NULLIF(p.transactions, 0) * 100, 2) AS txn_change_pct
        FROM current_period c, compare_period p
    """,

    "product_query": """
        SELECT
            product_id,
            product_name,
            category,
            brand,
            SUM(quantity)                                                   AS units_sold,
            SUM(gross_revenue)                                              AS revenue,
            SUM(gross_margin)                                               AS margin,
            ROUND(SUM(gross_margin) / NULLIF(SUM(gross_revenue),0)*100,2)  AS margin_pct
        FROM retail.sales
        WHERE sale_date BETWEEN :start_date AND :end_date
          AND (:region IS NULL OR region = :region)
          AND (:brand  IS NULL OR brand  = :brand)
        GROUP BY product_id, product_name, category, brand
        ORDER BY revenue DESC
        LIMIT 20
    """,

    "region_breakdown": """
        SELECT
            region,
            SUM(gross_revenue)                                              AS revenue,
            SUM(gross_margin)                                               AS margin,
            ROUND(SUM(gross_margin) / NULLIF(SUM(gross_revenue),0)*100,2)  AS margin_pct,
            COUNT(DISTINCT sale_id)                                         AS transactions,
            SUM(gross_revenue) / NULLIF(COUNT(DISTINCT sale_id), 0)        AS aov
        FROM retail.sales
        WHERE sale_date BETWEEN :start_date AND :end_date
          AND (:brand IS NULL OR brand = :brand)
        GROUP BY region
        ORDER BY revenue DESC
    """,

    "inventory_query": """
        SELECT
            i.region,
            i.brand,
            o.outlet_name,
            COUNT(DISTINCT i.product_id)                                   AS sku_count,
            SUM(i.stock_quantity)                                           AS total_stock,
            SUM(i.inventory_value)                                         AS total_inventory_value
        FROM retail.inventory i
        JOIN retail.outlets o ON i.outlet_id = o.outlet_id
        WHERE i.snapshot_date = (SELECT MAX(snapshot_date) FROM retail.inventory)
          AND (:region IS NULL OR i.region = :region)
          AND (:brand  IS NULL OR i.brand  = :brand)
        GROUP BY i.region, i.brand, o.outlet_name
        ORDER BY total_inventory_value DESC
    """,
}


def build_query(intent: str, params: dict) -> tuple[str, dict]:
    """
    Return (sql_template, cleaned_params) for the given intent.
    Raises ValueError for unknown intents.
    """
    if intent not in TEMPLATES:
        raise ValueError(f"No SQL template for intent: {intent}")

    template = TEMPLATES[intent]
    clean = _sanitize_params(params)
    logger.info("Built query for intent=%s params=%s", intent, list(clean.keys()))
    return template, clean


def _sanitize_params(params: dict) -> dict:
    """Ensure all param values are safe scalar types."""
    safe = {}
    for k, v in params.items():
        if v is None:
            safe[k] = None
        elif isinstance(v, (str, int, float, bool)):
            safe[k] = v
        else:
            # coerce anything else to string
            safe[k] = str(v)
    return safe
