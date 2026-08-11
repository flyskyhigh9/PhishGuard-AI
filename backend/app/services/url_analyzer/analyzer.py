from __future__ import annotations

import time

from app.core.config import Settings
from app.services.brands.brand_store import load_brand_profiles, match_brand
from app.services.scoring.risk import ScoreResult, score_analysis
from app.services.url_analyzer.lexical import extract_lexical_features, normalize_url
from app.services.url_analyzer.safety import validate_url_safety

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


def analyze_url(raw_url: str, settings: Settings) -> tuple[dict, ScoreResult, int]:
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

    signals = {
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
            "credential_terms": credential_terms,
            "note": "DOM/form detection requires the browser sandbox slice.",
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
            "status": "not_evaluated",
            "source": "THREAT_INTELLIGENCE",
            "threat_feed_match": False,
            "matches": [],
            "note": "Local and external threat feeds are not implemented yet.",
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
        "timing": {
            "url_analysis_ms": None,
            "metadata_ms": 0,
            "browser_rendering_ms": 0,
            "screenshot_ms": 0,
            "visual_embedding_ms": 0,
            "ml_inference_ms": 0,
            "final_scoring_ms": None,
        },
    }

    score_start = time.perf_counter()
    score = score_analysis(signals, settings)
    score_ms = round((time.perf_counter() - score_start) * 1000)
    total_ms = round((time.perf_counter() - start) * 1000)
    signals["timing"]["url_analysis_ms"] = max(total_ms - score_ms, 0)
    signals["timing"]["final_scoring_ms"] = score_ms
    signals["timing"]["total_ms"] = total_ms
    return signals, score, total_ms
