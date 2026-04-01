"""
Response Generator — converts raw Databricks query results into
LLM-grounded text responses.

GROUNDING RULE: The LLM only receives real query data and is explicitly
instructed not to use outside knowledge. It summarises; it does not invent.
"""

import os
import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


def _get_client() -> OpenAI:
    return OpenAI(api_key=os.environ["OPENAI_API_KEY"])


def _model() -> str:
    return os.environ.get("OPENAI_MODEL", "gpt-4o")


# ── Chat answer ───────────────────────────────────────────────────────────────

def generate_chat_answer(user_question: str, query_results: list[dict], intent: str) -> str:
    """
    Generate a grounded natural-language answer for the chat endpoint.
    The LLM receives ONLY the query_results and must not invent any numbers.
    """
    if not query_results:
        return "The data available doesn't contain results for that query. Try adjusting your filters or date range."

    data_json = json.dumps(query_results[:50], default=str)  # cap at 50 rows for token efficiency

    prompt = (
        "You are a retail analytics assistant. "
        "Answer ONLY based on the data provided below. "
        "Do NOT use any outside knowledge. Do NOT invent numbers.\n\n"
        f"Data:\n{data_json}\n\n"
        f"User question: {user_question}\n\n"
        "Provide:\n"
        "1. A direct answer (1-2 sentences)\n"
        "2. Key observations from the data (2-3 bullet points)\n\n"
        "If the data does not contain the answer, say: "
        "'The data available doesn't cover that.'"
    )

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=_model(),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("Chat answer generation failed: %s", exc)
        return "Unable to generate a summary at this time. Please review the table data directly."


# ── Performance summary ───────────────────────────────────────────────────────

def generate_performance_summary(kpi_data: dict, trends_data: dict, filters: dict) -> str:
    """
    Generate a 3-paragraph executive summary grounded in KPI + trend data.
    """
    payload = json.dumps({"kpis": kpi_data, "trends": trends_data, "filters": filters}, default=str)

    prompt = (
        "You are a retail business analyst. "
        "Write a 3-paragraph performance summary based ONLY on the data below. "
        "Do NOT invent numbers or reference external benchmarks.\n\n"
        f"Data:\n{payload}\n\n"
        "Structure:\n"
        "Paragraph 1: Overall performance headline (revenue, margin, transactions).\n"
        "Paragraph 2: Notable trends or patterns visible in the data.\n"
        "Paragraph 3: One sentence on what deserves attention next.\n\n"
        "Tone: Professional, concise, data-driven."
    )

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=_model(),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.4,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("Performance summary generation failed: %s", exc)
        return "Summary unavailable. Please review the KPI data directly."


# ── Opportunities ─────────────────────────────────────────────────────────────

def generate_opportunities(analysis_data: dict) -> list[dict]:
    """
    Given a dict of analytical query results, generate structured opportunities.
    Returns a list of {type, title, detail, priority} objects.
    """
    payload = json.dumps(analysis_data, default=str)

    prompt = (
        "You are a retail strategy advisor. "
        "Based ONLY on the data below, identify 3 specific, actionable business opportunities.\n\n"
        f"Data:\n{payload}\n\n"
        "Return a JSON array only — no markdown, no explanation:\n"
        "[\n"
        "  {\n"
        '    "type": one of ["underperforming_region","growth_opportunity","margin_improvement","inventory_risk"],\n'
        '    "title": "short title",\n'
        '    "detail": "1-2 sentence explanation referencing specific numbers from the data",\n'
        '    "priority": one of ["high","medium","low"]\n'
        "  }\n"
        "]"
    )

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=_model(),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.3,
        )
        raw = response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except Exception as exc:
        logger.error("Opportunities generation failed: %s", exc)
        return []
