"""
POST /api/outlets
Returns outlet/store performance data.
"""

import logging
from db.databricks_client import execute_query
from models.schemas import OutletsRequest

logger = logging.getLogger(__name__)

OUTLETS_QUERY = """
    SELECT
        o.outlet_id,
        o.outlet_name,
        o.region,
        o.brand,
        o.city,
        SUM(s.gross_revenue)                                                AS revenue,
        SUM(s.gross_margin)                                                 AS margin,
        ROUND(SUM(s.gross_margin) / NULLIF(SUM(s.gross_revenue),0)*100, 2) AS margin_pct,
        COUNT(DISTINCT s.sale_id)                                           AS transactions,
        SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT s.sale_id), 0)        AS aov
    FROM retail.outlets o
    LEFT JOIN retail.sales s
           ON o.outlet_id = s.outlet_id
          AND s.sale_date BETWEEN :start_date AND :end_date
    WHERE o.is_active = true
      AND (:region IS NULL OR o.region IN (:region))
      AND (:brand  IS NULL OR o.brand  IN (:brand))
    GROUP BY o.outlet_id, o.outlet_name, o.region, o.brand, o.city
    ORDER BY revenue DESC NULLS LAST
    LIMIT 100
"""

OUTLETS_COUNT_QUERY = """
    SELECT region, brand, COUNT(*) AS outlet_count
    FROM retail.outlets
    WHERE is_active = true
      AND (:region IS NULL OR region IN (:region))
      AND (:brand  IS NULL OR brand  IN (:brand))
    GROUP BY region, brand
    ORDER BY outlet_count DESC
"""


def get_outlets(params: OutletsRequest) -> dict:
    db_params = {
        "start_date": params.start_date,
        "end_date": params.end_date,
        "region": ",".join(params.regions) if params.regions else None,
        "brand": ",".join(params.brands) if params.brands else None,
    }

    rows = execute_query(OUTLETS_QUERY, db_params)
    counts = execute_query(OUTLETS_COUNT_QUERY, db_params)

    outlets = [
        {
            "outlet_id": r["outlet_id"],
            "outlet_name": r["outlet_name"],
            "region": r["region"],
            "brand": r["brand"],
            "city": r["city"],
            "revenue": round(float(r.get("revenue") or 0), 2),
            "margin": round(float(r.get("margin") or 0), 2),
            "margin_pct": float(r.get("margin_pct") or 0),
            "transactions": int(r.get("transactions") or 0),
            "aov": round(float(r.get("aov") or 0), 2),
        }
        for r in rows
    ]

    return {
        "outlets": outlets,
        "total_outlets": sum(c["outlet_count"] for c in counts),
        "by_region": [
            {"region": c["region"], "brand": c["brand"], "count": c["outlet_count"]}
            for c in counts
        ],
    }
