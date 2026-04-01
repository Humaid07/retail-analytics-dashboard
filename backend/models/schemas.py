from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class FilterParams(BaseModel):
    start_date: str = Field(..., description="ISO date string YYYY-MM-DD")
    end_date: str = Field(..., description="ISO date string YYYY-MM-DD")
    compare_start: Optional[str] = None
    compare_end: Optional[str] = None
    regions: Optional[list[str]] = None   # e.g. ["UAE", "KSA"]
    brands: Optional[list[str]] = None    # e.g. ["M&S", "ACE"]


class ChatMessage(BaseModel):
    role: str   # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    context: Optional[dict] = None
    conversation_history: Optional[list[ChatMessage]] = []


class OutletsRequest(FilterParams):
    group_by: Optional[str] = "outlet"  # "region" | "brand" | "outlet"


class SummaryRequest(FilterParams):
    kpi_data: Optional[dict] = None
    trends_data: Optional[dict] = None
