from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AnalyzeRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


class AnalyzeResponse(BaseModel):
    analysis_id: str
    url: str
    normalized_url: str
    hostname: str
    risk_score: float
    classification: str
    target_brand: str | None
    analysis_duration_ms: int
    signals: dict[str, Any]
    evidence: list[str]
    screenshot_url: str | None
    model_version: str
    timestamp: datetime

    model_config = ConfigDict(protected_namespaces=())


class AnalysisHistoryItem(BaseModel):
    id: str
    url: str
    normalized_url: str | None
    hostname: str | None
    timestamp: datetime
    duration_ms: int | None
    risk_score: float | None
    classification: str
    target_brand: str | None
    model_version: str
    status: str


class BrandProfileResponse(BaseModel):
    brand_id: str
    display_name: str
    legitimate_domains: list[str]
    reference_urls: list[str]
    keywords: list[str]
    aliases: list[str]
