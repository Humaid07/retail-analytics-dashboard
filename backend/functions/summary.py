"""
POST /api/summary
Generates an AI performance summary grounded in real KPI + trend data.
"""

import logging
from ai.response_generator import generate_performance_summary
from functions.kpis import get_kpis
from functions.trends import get_trends
from models.schemas import FilterParams

logger = logging.getLogger(__name__)


def get_summary(params: FilterParams) -> dict:
    # Fetch real data first — LLM receives this, not user input
    kpi_data = get_kpis(params)
    trends_data = get_trends(params)

    filters_context = {
        "start_date": params.start_date,
        "end_date": params.end_date,
        "regions": params.regions,
        "brands": params.brands,
    }

    summary_text = generate_performance_summary(kpi_data, trends_data, filters_context)

    return {
        "summary": summary_text,
        "kpi_snapshot": kpi_data,
    }
