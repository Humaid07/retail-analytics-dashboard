"""
POST /api/trends
Returns monthly time-series data for charting.
"""

import logging
from db.databricks_client import execute_query
from models.schemas import FilterParams

logger = logging.getLogger(__name__)

TRENDS_QUERY = """
    SELECT
        DATE_FORMAT(DATE_TRUNC('month', sale_date), 'MMM yyyy') AS label,
        DATE_TRUNC('month', sale_date)                           AS month_date,
        SUM(gross_revenue)                                       AS revenue,
        SUM(gross_margin)                                        AS margin,
        COUNT(DISTINCT sale_id)                                  AS transactions,
        SUM(quantity)                                            AS units_sold
    FROM retail.sales
    WHERE sale_date BETWEEN :start_date AND :end_date
      AND (:region IS NULL OR region IN (:region))
      AND (:brand  IS NULL OR brand  IN (:brand))
    GROUP BY DATE_TRUNC('month', sale_date), DATE_FORMAT(DATE_TRUNC('month', sale_date), 'MMM yyyy')
    ORDER BY month_date
"""


def get_trends(params: FilterParams) -> dict:
    db_params = {
        "start_date": params.start_date,
        "end_date": params.end_date,
        "region": ",".join(params.regions) if params.regions else None,
        "brand": ",".join(params.brands) if params.brands else None,
    }

    rows = execute_query(TRENDS_QUERY, db_params)

    labels = [r["label"] for r in rows]
    revenue = [round(float(r.get("revenue") or 0), 2) for r in rows]
    margin = [round(float(r.get("margin") or 0), 2) for r in rows]
    transactions = [int(r.get("transactions") or 0) for r in rows]
    units_sold = [int(r.get("units_sold") or 0) for r in rows]

    return {
        "labels": labels,
        "datasets": {
            "revenue": revenue,
            "margin": margin,
            "transactions": transactions,
            "units_sold": units_sold,
        },
    }
