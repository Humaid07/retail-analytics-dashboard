"""
Azure Functions v2 — Retail Analytics Dashboard Backend
All business logic, data fetching, and AI processing lives here.
"""

import json
import logging
import os
import azure.functions as func

from models.schemas import FilterParams, ChatRequest, OutletsRequest, SummaryRequest
from functions.kpis import get_kpis
from functions.trends import get_trends
from functions.outlets import get_outlets
from functions.summary import get_summary
from functions.opportunities import get_opportunities
from functions.chat import handle_chat

logger = logging.getLogger(__name__)

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGINS", "*")


def _cors_headers() -> dict:
    return {
        "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
        "Content-Type": "application/json",
    }


def _ok(data: dict) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps(data, default=str),
        status_code=200,
        headers=_cors_headers(),
    )


def _error(message: str, status: int = 400) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps({"error": message}),
        status_code=status,
        headers=_cors_headers(),
    )


def _parse_body(req: func.HttpRequest, model):
    """Parse and validate request body against a Pydantic model."""
    try:
        body = req.get_json()
        return model(**body)
    except Exception as exc:
        raise ValueError(f"Invalid request body: {exc}") from exc


# ── Health check ─────────────────────────────────────────────────────────────

@app.route(route="health", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    return _ok({"status": "ok", "service": "retail-analytics-backend"})


# ── KPIs ──────────────────────────────────────────────────────────────────────

@app.route(route="kpis", methods=["POST", "OPTIONS"])
def kpis(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=_cors_headers())
    try:
        params = _parse_body(req, FilterParams)
        result = get_kpis(params)
        return _ok(result)
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        logger.exception("KPI endpoint error")
        return _error("Internal server error", 500)


# ── Trends ────────────────────────────────────────────────────────────────────

@app.route(route="trends", methods=["POST", "OPTIONS"])
def trends(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=_cors_headers())
    try:
        params = _parse_body(req, FilterParams)
        result = get_trends(params)
        return _ok(result)
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        logger.exception("Trends endpoint error")
        return _error("Internal server error", 500)


# ── Outlets ───────────────────────────────────────────────────────────────────

@app.route(route="outlets", methods=["POST", "OPTIONS"])
def outlets(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=_cors_headers())
    try:
        params = _parse_body(req, OutletsRequest)
        result = get_outlets(params)
        return _ok(result)
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        logger.exception("Outlets endpoint error")
        return _error("Internal server error", 500)


# ── Summary ───────────────────────────────────────────────────────────────────

@app.route(route="summary", methods=["POST", "OPTIONS"])
def summary(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=_cors_headers())
    try:
        params = _parse_body(req, FilterParams)
        result = get_summary(params)
        return _ok(result)
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        logger.exception("Summary endpoint error")
        return _error("Internal server error", 500)


# ── Opportunities ─────────────────────────────────────────────────────────────

@app.route(route="opportunities", methods=["POST", "OPTIONS"])
def opportunities(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=_cors_headers())
    try:
        params = _parse_body(req, FilterParams)
        result = get_opportunities(params)
        return _ok(result)
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        logger.exception("Opportunities endpoint error")
        return _error("Internal server error", 500)


# ── Chat ──────────────────────────────────────────────────────────────────────

@app.route(route="chat", methods=["POST", "OPTIONS"])
def chat(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=_cors_headers())
    try:
        request = _parse_body(req, ChatRequest)
        result = handle_chat(request)
        return _ok(result)
    except ValueError as exc:
        return _error(str(exc))
    except Exception as exc:
        logger.exception("Chat endpoint error")
        return _error("Internal server error", 500)
