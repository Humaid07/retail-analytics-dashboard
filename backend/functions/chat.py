"""
POST /api/chat
Natural language → SQL → grounded response pipeline.
"""

import logging
from datetime import date, timedelta
from ai.intent_classifier import classify_intent, extract_query_params, is_safe_query
from ai.sql_builder import build_query
from ai.response_generator import generate_chat_answer
from db.databricks_client import execute_query
from models.schemas import ChatRequest

logger = logging.getLogger(__name__)

UNKNOWN_RESPONSE = {
    "answer": "I can only answer questions about sales, outlets, inventory, and performance data for your retail portfolio.",
    "table": None,
    "chart": None,
    "explanation": None,
    "sql_used": None,
}

BLOCKED_RESPONSE = {
    "answer": "That query contains terms that are not allowed. Please ask a business question about your retail data.",
    "table": None,
    "chart": None,
    "explanation": None,
    "sql_used": None,
}


def handle_chat(request: ChatRequest) -> dict:
    message = request.message.strip()

    # Safety check first
    if not is_safe_query(message):
        logger.warning("Blocked chat message: %s", message[:80])
        return BLOCKED_RESPONSE

    # Classify intent
    intent = classify_intent(message)
    if intent in ("unknown", "blocked"):
        return UNKNOWN_RESPONSE if intent == "unknown" else BLOCKED_RESPONSE

    # Resolve date context
    today = date.today().isoformat()
    context_filters = request.context or {}

    # Extract parameters from natural language
    extracted = extract_query_params(message, today)

    # Apply defaults: if no dates extracted, use last 30 days
    start_date = extracted.get("start_date") or _default_start(today)
    end_date = extracted.get("end_date") or today
    region = extracted.get("region") or (
        context_filters.get("current_filters", {}).get("regions", [None])[0]
        if context_filters.get("current_filters", {}).get("regions")
        else None
    )
    brand = extracted.get("brand") or None

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "region": region,
        "brand": brand,
        "compare_start": None,
        "compare_end": None,
    }

    # For comparison intent, default compare to same period last year
    if intent == "comparison":
        if not params.get("compare_start"):
            start_dt = date.fromisoformat(start_date)
            end_dt = date.fromisoformat(end_date)
            params["compare_start"] = (start_dt - timedelta(days=365)).isoformat()
            params["compare_end"] = (end_dt - timedelta(days=365)).isoformat()

    # Build + execute query
    try:
        sql_template, clean_params = build_query(intent, params)
        rows = execute_query(sql_template, clean_params)
    except ValueError as exc:
        logger.error("SQL build error: %s", exc)
        return UNKNOWN_RESPONSE
    except Exception as exc:
        logger.error("Query execution error: %s", exc)
        return {
            "answer": "There was an error retrieving data. Please try again.",
            "table": None,
            "chart": None,
            "explanation": None,
            "sql_used": None,
        }

    # Generate grounded answer
    answer_text = generate_chat_answer(message, rows, intent)

    # Format table
    table = _format_table(rows)

    # Format chart
    chart = _format_chart(rows, intent)

    return {
        "answer": answer_text,
        "table": table,
        "chart": chart,
        "explanation": f"Based on data from {start_date} to {end_date}.",
        "sql_used": intent,  # expose intent, not raw SQL, for transparency
    }


def _format_table(rows: list[dict]) -> dict | None:
    if not rows:
        return None
    columns = list(rows[0].keys())
    data_rows = [[r.get(c) for c in columns] for r in rows]
    return {"columns": columns, "rows": data_rows}


def _format_chart(rows: list[dict], intent: str) -> dict | None:
    if not rows:
        return None

    # Trend — line chart
    if intent == "trend_analysis" and "label" in rows[0]:
        return {
            "type": "line",
            "x": [r["label"] for r in rows],
            "y": [float(r.get("revenue") or 0) for r in rows],
            "metric": "Revenue",
        }

    # Outlet or region — bar chart
    if intent in ("outlet_query", "region_breakdown"):
        label_key = "outlet_name" if "outlet_name" in rows[0] else "region"
        return {
            "type": "bar",
            "x": [r.get(label_key, "") for r in rows],
            "y": [float(r.get("revenue") or 0) for r in rows],
            "metric": "Revenue",
        }

    # Comparison — grouped bar
    if intent == "comparison" and rows:
        r = rows[0]
        return {
            "type": "grouped_bar",
            "labels": ["Revenue", "Margin", "Transactions"],
            "current": [
                float(r.get("current_revenue") or 0),
                float(r.get("current_margin") or 0),
                float(r.get("current_transactions") or 0),
            ],
            "compare": [
                float(r.get("compare_revenue") or 0),
                float(r.get("compare_margin") or 0),
                float(r.get("compare_transactions") or 0),
            ],
        }

    return None


def _default_start(today: str) -> str:
    dt = date.fromisoformat(today)
    return (dt - timedelta(days=30)).isoformat()
