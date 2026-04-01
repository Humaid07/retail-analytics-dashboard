import os
import json
import logging
from openai import AzureOpenAI, OpenAI

logger = logging.getLogger(__name__)

# ── Intent keyword map ────────────────────────────────────────────────────────
INTENT_KEYWORDS: dict[str, list[str]] = {
    "outlet_query":      ["outlet", "store", "branch", "how many outlets", "branches", "locations"],
    "kpi_lookup":        ["total sales", "revenue", "margin", "transactions", "aov", "average order"],
    "trend_analysis":    ["trend", "monthly", "weekly", "over time", "growth", "decline", "history"],
    "comparison":        ["compare", "vs", "versus", "last year", "previous", "yoy", "year over year"],
    "product_query":     ["product", "sku", "category", "item", "top selling", "best seller"],
    "region_breakdown":  ["by region", "uae", "ksa", "kwt", "regional", "breakdown", "country"],
    "inventory_query":   ["inventory", "stock", "on hand", "inventory value"],
}

SAFE_INTENTS = set(INTENT_KEYWORDS.keys())

# ── Blocklist — reject immediately if any of these appear ────────────────────
SQL_BLOCKLIST = [
    "drop", "delete", "update", "insert", "truncate",
    "alter", "create", "exec", "execute", "grant", "revoke",
    "--", "/*", "*/", "xp_", "@@",
]


def is_safe_query(message: str) -> bool:
    """Return False if the user message contains dangerous SQL keywords."""
    lowered = message.lower()
    return not any(bad in lowered for bad in SQL_BLOCKLIST)


def classify_intent(message: str) -> str:
    """
    Classify a user message into one of the known intents.

    Strategy:
    1. Keyword match (fast, no API cost).
    2. LLM fallback for ambiguous queries.
    3. Return 'unknown' if neither produces a safe result.
    """
    if not is_safe_query(message):
        logger.warning("Blocked unsafe query: %s", message[:80])
        return "blocked"

    lowered = message.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(kw in lowered for kw in keywords):
            logger.info("Keyword-classified intent: %s", intent)
            return intent

    # LLM fallback
    try:
        client = _get_openai_client()
        prompt = (
            "You are a classification system for a retail analytics assistant.\n"
            "Classify the user query into EXACTLY ONE of these categories:\n"
            "outlet_query, kpi_lookup, trend_analysis, comparison, "
            "product_query, region_breakdown, inventory_query, unknown\n\n"
            f'User query: "{message}"\n\n'
            "Reply with only the category name. Nothing else."
        )
        response = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o"),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10,
            temperature=0,
        )
        intent = response.choices[0].message.content.strip().lower()
        if intent in SAFE_INTENTS:
            logger.info("LLM-classified intent: %s", intent)
            return intent
    except Exception as exc:
        logger.error("Intent classification LLM call failed: %s", exc)

    return "unknown"


def extract_query_params(message: str, today: str) -> dict:
    """
    Use LLM to extract structured parameters from a natural language query.
    Returns only what is explicitly mentioned; everything else is null.
    """
    client = _get_openai_client()
    prompt = (
        "Extract query parameters from the user message as JSON.\n"
        "Only extract what is explicitly mentioned. Use null for anything not mentioned.\n"
        f"Today's date: {today}\n\n"
        f'User: "{message}"\n\n'
        "Return JSON only — no markdown, no explanation:\n"
        "{\n"
        '  "region": null or string (e.g. "UAE"),\n'
        '  "brand": null or string (e.g. "M&S"),\n'
        '  "start_date": null or "YYYY-MM-DD",\n'
        '  "end_date": null or "YYYY-MM-DD",\n'
        '  "group_by": null or one of ["region","brand","outlet","category"]\n'
        "}"
    )
    try:
        response = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o"),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0,
        )
        raw = response.choices[0].message.content.strip()
        # strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except Exception as exc:
        logger.error("Parameter extraction failed: %s", exc)
        return {}


def _get_openai_client():
    return OpenAI(api_key=os.environ["OPENAI_API_KEY"])
