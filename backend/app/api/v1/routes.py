from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.analysis import Analysis
from app.schemas.analysis import (
    AnalysisHistoryItem,
    AnalyzeRequest,
    AnalyzeResponse,
    BrandProfileResponse,
)
from app.schemas.health import (
    AIProviderProbeResponse,
    AIProviderStatusResponse,
    HealthResponse,
    ModelInfoResponse,
)
from app.services.ai.provider import (
    AI_PROVIDER_EXCEPTIONS,
    NvidiaAIProvider,
    build_analysis_explanation_prompt,
    get_ai_provider_status,
)
from app.services.brands.brand_store import load_brand_profiles
from app.services.url_analyzer.analyzer import analyze_url

router = APIRouter()
DatabaseSession = Annotated[Session, Depends(get_db)]


def _analysis_to_response(analysis: Analysis) -> AnalyzeResponse:
    return AnalyzeResponse(
        analysis_id=analysis.id,
        url=analysis.url,
        normalized_url=analysis.normalized_url or analysis.url,
        hostname=analysis.hostname or "",
        risk_score=analysis.risk_score or 0.0,
        classification=analysis.classification,
        target_brand=analysis.target_brand,
        analysis_duration_ms=analysis.duration_ms or 0,
        signals=analysis.signals or {},
        evidence=analysis.evidence or [],
        screenshot_url=None,
        model_version=analysis.model_version,
        timestamp=analysis.timestamp,
    )


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        app_env=settings.app_env,
        demo_mode=settings.demo_mode,
        api_version="v1",
    )


@router.get("/model/info", response_model=ModelInfoResponse, tags=["system"])
def model_info() -> ModelInfoResponse:
    settings = get_settings()
    model_available = (
        settings.model_version != "not_available"
        and bool(settings.model_artifact_path)
    )
    return ModelInfoResponse(
        model_version=settings.model_version,
        model_available=model_available,
        model_type="Not evaluated" if not model_available else "Structured ML",
        artifact_path=settings.model_artifact_path or None,
        status=(
            "No trained model artifact is configured yet."
            if not model_available
            else "Model artifact is configured."
        ),
    )


@router.get("/ai/provider", response_model=AIProviderStatusResponse, tags=["system"])
def ai_provider() -> AIProviderStatusResponse:
    status = get_ai_provider_status(get_settings())
    return AIProviderStatusResponse(**status.__dict__)


@router.get("/ai/probe", response_model=AIProviderProbeResponse, tags=["system"])
def ai_probe() -> AIProviderProbeResponse:
    settings = get_settings()
    status = get_ai_provider_status(settings)
    if status.status != "Ready.":
        return AIProviderProbeResponse(
            provider=status.provider,
            model=status.model,
            enabled=status.enabled,
            configured=status.configured,
            ready=False,
            status=status.status,
        )

    try:
        result = NvidiaAIProvider(settings).completion(
            "Reply with exactly: PHISHGUARD_AI_READY",
            max_tokens=32,
        )
    except AI_PROVIDER_EXCEPTIONS as exc:  # pragma: no cover - external service.
        return AIProviderProbeResponse(
            provider=status.provider,
            model=status.model,
            enabled=status.enabled,
            configured=status.configured,
            ready=False,
            status=f"Probe failed: {exc}",
        )

    return AIProviderProbeResponse(
        provider=status.provider,
        model=result.model,
        enabled=status.enabled,
        configured=status.configured,
        ready=True,
        status="Live probe succeeded.",
        duration_ms=result.duration_ms,
        response_preview=result.content[:160],
        reasoning_received=bool(result.reasoning_content),
    )


@router.post("/analyze", response_model=AnalyzeResponse, tags=["analysis"])
def analyze(
    payload: AnalyzeRequest,
    db: DatabaseSession,
) -> AnalyzeResponse:
    settings = get_settings()
    try:
        signals, score, duration_ms = analyze_url(payload.url, settings, db=db)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    lexical = signals["lexical"]
    brand = signals["brand"]
    signals["risk_score"] = score.risk_score
    signals["classification"] = score.classification
    signals["ai_explanation"] = {
        "status": "disabled",
        "source": "AI_PROVIDER",
        "provider": "nvidia",
        "model": settings.nvidia_model,
        "content": None,
        "duration_ms": None,
        "reasoning_received": False,
        "risk_scoring_enabled": False,
    }
    if settings.enable_ai_explanations:
        try:
            prompt = build_analysis_explanation_prompt(signals, score.evidence)
            ai_result = NvidiaAIProvider(settings).completion(prompt, max_tokens=512)
            signals["ai_explanation"] = {
                "status": "generated",
                "source": "AI_PROVIDER",
                "provider": "nvidia",
                "model": ai_result.model,
                "content": ai_result.content,
                "duration_ms": ai_result.duration_ms,
                "reasoning_received": bool(ai_result.reasoning_content),
                "risk_scoring_enabled": False,
            }
        except AI_PROVIDER_EXCEPTIONS as exc:  # pragma: no cover - external service.
            signals["ai_explanation"] = {
                "status": "failed",
                "source": "AI_PROVIDER",
                "provider": "nvidia",
                "model": settings.nvidia_model,
                "content": None,
                "duration_ms": None,
                "reasoning_received": False,
                "risk_scoring_enabled": False,
                "error": str(exc),
            }
    analysis = Analysis(
        url=payload.url,
        normalized_url=lexical["normalized_url"],
        hostname=lexical["hostname"],
        duration_ms=duration_ms,
        risk_score=score.risk_score,
        classification=score.classification,
        target_brand=brand["target_brand"],
        ml_score=None,
        visual_score=None,
        lexical_score=lexical["lexical_score"],
        credential_score=signals["credential"]["credential_intention_score"],
        threat_feed_match=signals["threat_intelligence"]["threat_feed_match"],
        screenshot_path=None,
        model_version=settings.model_version,
        status="COMPLETED",
        signals=signals,
        evidence=score.evidence,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return _analysis_to_response(analysis)


@router.get(
    "/analysis/{analysis_id}",
    response_model=AnalyzeResponse,
    tags=["analysis"],
)
def get_analysis(
    analysis_id: str,
    db: DatabaseSession,
) -> AnalyzeResponse:
    analysis = db.get(Analysis, analysis_id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return _analysis_to_response(analysis)


@router.get(
    "/history",
    response_model=list[AnalysisHistoryItem],
    tags=["analysis"],
)
def history(db: DatabaseSession) -> list[AnalysisHistoryItem]:
    analyses = db.scalars(
        select(Analysis).order_by(Analysis.timestamp.desc()).limit(50)
    ).all()
    return [
        AnalysisHistoryItem(
            id=analysis.id,
            url=analysis.url,
            normalized_url=analysis.normalized_url,
            hostname=analysis.hostname,
            timestamp=analysis.timestamp,
            duration_ms=analysis.duration_ms,
            risk_score=analysis.risk_score,
            classification=analysis.classification,
            target_brand=analysis.target_brand,
            model_version=analysis.model_version,
            status=analysis.status,
        )
        for analysis in analyses
    ]


@router.get("/brands", response_model=list[BrandProfileResponse], tags=["brands"])
def brands() -> list[BrandProfileResponse]:
    return [
        BrandProfileResponse(
            brand_id=brand.brand_id,
            display_name=brand.display_name,
            legitimate_domains=brand.legitimate_domains,
            reference_urls=brand.reference_urls,
            keywords=brand.keywords,
            aliases=brand.aliases,
        )
        for brand in load_brand_profiles(get_settings())
    ]
