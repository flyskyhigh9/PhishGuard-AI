from __future__ import annotations

import logging
import time

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.services.brands.brand_store import load_brand_profiles, match_brand
from app.services.scoring.risk import ScoreResult, score_analysis
from app.services.url_analyzer.lexical import extract_lexical_features, normalize_url
from app.services.url_analyzer.safety import validate_url_safety

logger = logging.getLogger(__name__)

CREDENTIAL_TERMS = {
    "account",
    "authenticate",
    "login",
    "otp",
    "password",
    "secure",
    "signin",
    "verification",
    "verify",
}


def analyze_url(
    raw_url: str,
    settings: Settings,
    db: Session | None = None,
) -> tuple[dict, ScoreResult, int]:
    """Analyse a URL and return (signals, score, duration_ms).

    Parameters
    ----------
    raw_url:
        The raw URL submitted by the user.
    settings:
        Application settings.
    db:
        Optional SQLAlchemy session used for the local blocklist lookup.
        When None, only in-memory and external feed checks run.
    """
    start = time.perf_counter()
    normalized = normalize_url(raw_url)
    lexical = extract_lexical_features(normalized)
    safety = validate_url_safety(normalized, settings)
    lexical["has_ip_host"] = bool(safety.ip_host)

    if not safety.allowed:
        raise ValueError(safety.reason)

    profiles = load_brand_profiles(settings)
    brand_match = match_brand(
        hostname=normalized.hostname,
        registered_domain=lexical["registered_domain"],
        url_tokens=lexical["tokens"],
        profiles=profiles,
    )
    credential_terms = sorted(set(lexical["tokens"]).intersection(CREDENTIAL_TERMS))
    credential_score = min(100.0, len(credential_terms) * 18.0)
    # Authorized brand domains routinely use credential-related URL terms (e.g. /signin, /account).
    # These are normal for genuine brand pages — suppress the score so it isn't misleading.
    authorized_domain = brand_match.authorized_domain
    if authorized_domain:
        credential_score = 0.0

    # ── Threat Intelligence ───────────────────────────────────────────────────
    threat_start = time.perf_counter()
    threat_result = _run_threat_intel(
        url=lexical["normalized_url"],
        hostname=normalized.hostname,
        settings=settings,
        db=db,
    )
    threat_ms = round((time.perf_counter() - threat_start) * 1000)

    # Serialize matches for JSON storage
    threat_matches_json = [
        {
            "source": m.source,
            "threat_type": m.threat_type,
            "url_status": m.url_status,
            "reference": m.reference,
            "tags": m.tags,
        }
        for m in threat_result.matches
    ]

    # Build the initial signals dict (without AI web search — needed by AI prompt)
    signals: dict = {
        "lexical": lexical,
        "security": {
            "status": "evaluated",
            "source": "HEURISTIC",
            "allowed": safety.allowed,
            "reason": safety.reason,
            "ssrf_protection": "static_host_checks_with_demo_fixture_allowlist",
            "ip_host": safety.ip_host,
        },
        "brand": {
            "status": "evaluated",
            "source": "HEURISTIC",
            "target_brand": brand_match.brand.display_name if brand_match.brand else None,
            "brand_id": brand_match.brand.brand_id if brand_match.brand else None,
            "brand_similarity_score": brand_match.score,
            "closest_legitimate_domain": brand_match.closest_domain,
            "levenshtein_distance": brand_match.levenshtein_distance,
            "normalized_edit_similarity": brand_match.normalized_edit_similarity,
            "token_similarity": brand_match.token_similarity,
            "authorized_domain": brand_match.authorized_domain,
            "brand_domain_mismatch": brand_match.domain_mismatch,
        },
        "credential": {
            "status": "partially_evaluated",
            "source": "HEURISTIC",
            "credential_form_detected": None,
            "credential_intention_score": round(credential_score, 2),
            "credential_terms": credential_terms if not authorized_domain else [],
            "note": (
                "Credential signals suppressed — authorized brand domain detected."
                if authorized_domain
                else "DOM/form detection requires the browser sandbox slice."
            ),
        },
        "metadata": {
            "status": "not_evaluated",
            "source": "METADATA",
            "note": "DNS, SSL, WHOIS, ASN, and domain age are not implemented yet.",
        },
        "visual": {
            "status": "not_evaluated",
            "source": "VISUAL",
            "visual_similarity_score": None,
            "note": "Screenshot and visual embeddings are not implemented yet.",
        },
        "threat_intelligence": {
            "status": "evaluated",
            "source": "THREAT_INTELLIGENCE",
            "threat_feed_match": threat_result.threat_feed_match,
            "local_blocklist_match": threat_result.local_blocklist_match,
            "matches": threat_matches_json,
            "checked_feeds": threat_result.checked_feeds,
            "note": (
                f"Checked feeds: {', '.join(threat_result.checked_feeds) or 'none'}. "
                + (
                    f"{len(threat_result.matches)} match(es) found."
                    if threat_result.threat_feed_match
                    else "No matches found in checked feeds."
                )
            ),
        },
        "ml": {
            "status": "not_evaluated",
            "source": "ML",
            "ml_score": None,
            "model_version": settings.model_version,
            "note": "No trained model artifact is configured.",
        },
        "demo_fixture": {
            "status": "evaluated",
            "source": "DEMO_FIXTURE",
            "is_demo_fixture": safety.is_demo_fixture,
            "fixture_type": safety.demo_fixture_type,
        },
        "ai_web_search": {
            "status": "disabled",
            "source": "AI_WEB_SEARCH",
            "score": None,
            "classification": None,
            "reasoning": None,
            "osint_snippets_found": False,
            "duration_ms": 0,
            "note": "AI web search is disabled. Set ENABLE_AI_WEB_SEARCH=true to enable.",
        },
        "timing": {
            "url_analysis_ms": None,
            "threat_intel_ms": threat_ms,
            "metadata_ms": 0,
            "browser_rendering_ms": 0,
            "screenshot_ms": 0,
            "visual_embedding_ms": 0,
            "ml_inference_ms": 0,
            "ai_web_search_ms": 0,
            "final_scoring_ms": None,
        },
    }

    # ── AI Web Search ─────────────────────────────────────────────────────────
    if settings.enable_ai_web_search and settings.enable_ai_explanations:
        ai_web_result = _run_ai_web_search(
            url=lexical["normalized_url"],
            hostname=normalized.hostname,
            registered_domain=lexical["registered_domain"],
            signals=signals,
            settings=settings,
        )
        signals["ai_web_search"] = {
            "status": "evaluated" if not ai_web_result.error else "failed",
            "source": "AI_WEB_SEARCH",
            "score": round(ai_web_result.score, 2),
            "classification": ai_web_result.classification,
            "reasoning": ai_web_result.reasoning,
            "osint_snippets_found": bool(ai_web_result.osint_text),
            "osint_text": ai_web_result.osint_text[:500] if ai_web_result.osint_text else None,
            "duration_ms": ai_web_result.duration_ms,
            "note": ai_web_result.error or "AI web reputation assessment complete.",
        }
        signals["timing"]["ai_web_search_ms"] = ai_web_result.duration_ms

    # ── Final scoring ─────────────────────────────────────────────────────────
    score_start = time.perf_counter()
    score = score_analysis(signals, settings)
    score_ms = round((time.perf_counter() - score_start) * 1000)
    total_ms = round((time.perf_counter() - start) * 1000)
    signals["timing"]["url_analysis_ms"] = max(total_ms - score_ms, 0)
    signals["timing"]["final_scoring_ms"] = score_ms
    signals["timing"]["total_ms"] = total_ms
    return signals, score, total_ms


def _run_threat_intel(
    url: str,
    hostname: str,
    settings: Settings,
    db: Session | None,
):
    """Run threat intelligence checks; returns ThreatIntelResult."""
    try:
        from app.services.threat_intel.feeds import check_all_feeds  # noqa: PLC0415
        return check_all_feeds(url=url, hostname=hostname, settings=settings, db=db)
    except Exception as exc:
        logger.warning("Threat intel checks failed: %s", exc)
        # Return safe default on unexpected error
        from app.services.threat_intel.feeds import ThreatIntelResult  # noqa: PLC0415
        return ThreatIntelResult(threat_feed_match=False)


def _run_ai_web_search(
    url: str,
    hostname: str,
    registered_domain: str,
    signals: dict,
    settings: Settings,
):
    """Run AI web reputation search; returns AIWebReputationResult."""
    try:
        from app.services.ai.web_search import get_ai_web_reputation  # noqa: PLC0415
        return get_ai_web_reputation(
            url=url,
            hostname=hostname,
            registered_domain=registered_domain,
            signals=signals,
            settings=settings,
        )
    except Exception as exc:
        logger.warning("AI web search failed: %s", exc)
        from app.services.ai.web_search import AIWebReputationResult  # noqa: PLC0415
        return AIWebReputationResult(
            score=0.0,
            classification="BENIGN",
            reasoning="AI web search failed unexpectedly.",
            osint_text="",
            duration_ms=0,
            error=str(exc),
        )
