"""
POST /api/kpis
Returns KPI metrics for the selected period with optional comparison.
"""

import json
import logging
from datetime import datetime
from db.databricks_client import execute_query
from models.schemas import FilterParams

logger = logging.getLogger(__name__)

KPI_QUERY = """
    SELECT
        SUM(gross_revenue)                                                  AS total_sales,
        SUM(gross_margin)                                                   AS total_margin,
        COUNT(DISTINCT sale_id)                                             AS transactions,
        SUM(gross_revenue) / NULLIF(COUNT(DISTINCT sale_id), 0)            AS aov,
        ROUND(SUM(gross_margin) / NULLIF(SUM(gross_revenue), 0) * 100, 2) AS margin_pct,
        SUM(quantity)                                                       AS units_sold
    FROM retail.sales
    WHERE sale_date BETWEEN :start_date AND :end_date
      AND (:region IS NULL OR region IN (:region))
      AND (:brand  IS NULL OR brand  IN (:brand))
"""

INVENTORY_QUERY = """
    SELECT SUM(inventory_value) AS total_inventory_value
    FROM retail.inventory
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM retail.inventory)
      AND (:region IS NULL OR region IN (:region))
      AND (:brand  IS NULL OR brand  IN (:brand))
"""


def get_kpis(params: FilterParams) -> dict:
    db_params = {
        "start_date": params.start_date,
        "end_date": params.end_date,
        "region": ",".join(params.regions) if params.regions else None,
        "brand": ",".join(params.brands) if params.brands else None,
    }

    current = execute_query(KPI_QUERY, db_params)
    current_row = current[0] if current else {}

    # Comparison period
    compare_row = {}
    if params.compare_start and params.compare_end:
        compare_params = {**db_params, "start_date": params.compare_start, "end_date": params.compare_end}
        compare = execute_query(KPI_QUERY, compare_params)
        compare_row = compare[0] if compare else {}

    # Inventory
    inv = execute_query(INVENTORY_QUERY, db_params)
    inventory_value = inv[0].get("total_inventory_value", 0) if inv else 0

    def pct_change(current_val, compare_val):
        if compare_val and compare_val != 0:
            return round((current_val - compare_val) / abs(compare_val) * 100, 2)
        return None

    total_sales = float(current_row.get("total_sales") or 0)
    total_margin = float(current_row.get("total_margin") or 0)
    transactions = int(current_row.get("transactions") or 0)
    aov = float(current_row.get("aov") or 0)
    margin_pct = float(current_row.get("margin_pct") or 0)

    compare_sales = float(compare_row.get("total_sales") or 0)
    compare_margin = float(compare_row.get("total_margin") or 0)
    compare_txn = int(compare_row.get("transactions") or 0)
    compare_aov = float(compare_row.get("aov") or 0)

    return {
        "total_sales": round(total_sales, 2),
        "total_sales_change_pct": pct_change(total_sales, compare_sales),
        "total_margin": round(total_margin, 2),
        "total_margin_change_pct": pct_change(total_margin, compare_margin),
        "margin_pct": margin_pct,
        "transactions": transactions,
        "transactions_change_pct": pct_change(transactions, compare_txn),
        "aov": round(aov, 2),
        "aov_change_pct": pct_change(aov, compare_aov),
        "inventory_value": round(float(inventory_value or 0), 2),
        "units_sold": int(current_row.get("units_sold") or 0),
    }
