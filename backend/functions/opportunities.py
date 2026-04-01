"""
POST /api/opportunities
Runs analytical queries to find underperformers and growth opportunities,
then generates AI-grounded opportunity cards.
"""

import logging
from db.databricks_client import execute_query
from ai.response_generator import generate_opportunities
from models.schemas import FilterParams

logger = logging.getLogger(__name__)

BOTTOM_OUTLETS_QUERY = """
    SELECT
        o.outlet_name, o.region, o.brand,
        SUM(s.gross_revenue)                                                AS revenue,
        ROUND(SUM(s.gross_margin)/NULLIF(SUM(s.gross_revenue),0)*100,2)    AS margin_pct,
        COUNT(DISTINCT s.sale_id)                                           AS transactions,
        AVG(SUM(s.gross_revenue)) OVER ()                                   AS avg_revenue
    FROM retail.outlets o
    JOIN retail.sales s ON o.outlet_id = s.outlet_id
    WHERE s.sale_date BETWEEN :start_date AND :end_date
      AND (:region IS NULL OR o.region IN (:region))
      AND (:brand  IS NULL OR o.brand  IN (:brand))
    GROUP BY o.outlet_name, o.region, o.brand
    ORDER BY revenue ASC
    LIMIT 5
"""

REGION_COMPARISON_QUERY = """
    SELECT
        region,
        SUM(gross_revenue)                                                  AS revenue,
        ROUND(SUM(gross_margin)/NULLIF(SUM(gross_revenue),0)*100,2)        AS margin_pct,
        COUNT(DISTINCT sale_id)                                             AS transactions,
        SUM(gross_revenue)/NULLIF(COUNT(DISTINCT sale_id),0)               AS aov
    FROM retail.sales
    WHERE sale_date BETWEEN :start_date AND :end_date
      AND (:brand IS NULL OR brand IN (:brand))
    GROUP BY region
    ORDER BY revenue DESC
"""

HIGH_MARGIN_BRANDS_QUERY = """
    SELECT
        brand,
        ROUND(SUM(gross_margin)/NULLIF(SUM(gross_revenue),0)*100,2) AS margin_pct,
        SUM(gross_revenue)                                           AS revenue
    FROM retail.sales
    WHERE sale_date BETWEEN :start_date AND :end_date
      AND (:region IS NULL OR region IN (:region))
    GROUP BY brand
    ORDER BY margin_pct DESC
"""

DECLINING_CATEGORIES_QUERY = """
    WITH monthly AS (
        SELECT
            category,
            DATE_TRUNC('month', sale_date) AS month,
            SUM(gross_revenue) AS revenue
        FROM retail.sales
        WHERE sale_date BETWEEN :start_date AND :end_date
          AND (:region IS NULL OR region IN (:region))
          AND (:brand  IS NULL OR brand  IN (:brand))
        GROUP BY category, DATE_TRUNC('month', sale_date)
    ),
    ranked AS (
        SELECT *,
            LAG(revenue) OVER (PARTITION BY category ORDER BY month) AS prev_revenue
        FROM monthly
    )
    SELECT
        category,
        ROUND(AVG((revenue - prev_revenue)/NULLIF(prev_revenue,0)*100),2) AS avg_mom_growth
    FROM ranked
    WHERE prev_revenue IS NOT NULL
    GROUP BY category
    ORDER BY avg_mom_growth ASC
    LIMIT 5
"""


def get_opportunities(params: FilterParams) -> dict:
    db_params = {
        "start_date": params.start_date,
        "end_date": params.end_date,
        "region": ",".join(params.regions) if params.regions else None,
        "brand": ",".join(params.brands) if params.brands else None,
    }

    analysis_data = {
        "bottom_outlets": execute_query(BOTTOM_OUTLETS_QUERY, db_params),
        "region_comparison": execute_query(REGION_COMPARISON_QUERY, db_params),
        "high_margin_brands": execute_query(HIGH_MARGIN_BRANDS_QUERY, db_params),
        "declining_categories": execute_query(DECLINING_CATEGORIES_QUERY, db_params),
    }

    opportunities = generate_opportunities(analysis_data)

    return {"opportunities": opportunities}
