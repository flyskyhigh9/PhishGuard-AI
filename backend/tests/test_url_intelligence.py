import pytest

from app.core.config import get_settings
from app.services.brands.brand_store import load_brand_profiles, match_brand
from app.services.scoring.risk import classify
from app.services.url_analyzer.analyzer import analyze_url
from app.services.url_analyzer.lexical import (
    levenshtein_distance,
    normalize_url,
    shannon_entropy,
)
from app.services.url_analyzer.safety import validate_url_safety


def test_normalize_adds_https_and_lowercases_hostname() -> None:
    result = normalize_url("Example.COM/login")
    assert result.normalized_url == "https://example.com/login"
    assert result.hostname == "example.com"


def test_levenshtein_distance() -> None:
    assert levenshtein_distance("hdfcbank.com", "hdfcbank.com") == 0
    assert levenshtein_distance("hdfcbank.co", "hdfcbank.com") == 1


def test_entropy_empty_and_nonempty() -> None:
    assert shannon_entropy("") == 0
    assert shannon_entropy("aaaa") == 0
    assert shannon_entropy("abcd") == 2


def test_ssrf_blocks_localhost_outside_demo_fixture() -> None:
    settings = get_settings()
    normalized = normalize_url("http://127.0.0.1:8000/")
    safety = validate_url_safety(normalized, settings)
    assert safety.allowed is False


def test_ssrf_allows_known_demo_fixture_in_demo_mode() -> None:
    settings = get_settings()
    normalized = normalize_url(
        "http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/"
    )
    safety = validate_url_safety(normalized, settings)
    assert safety.allowed is True
    assert safety.is_demo_fixture is True
    assert safety.demo_fixture_type == "phishing_like"


def test_brand_matching_detects_hdfc_from_tokens() -> None:
    settings = get_settings()
    brands = load_brand_profiles(settings)
    match = match_brand(
        hostname="secure-hdfc-login.example",
        registered_domain="secure-hdfc-login.example",
        url_tokens=["secure", "hdfc", "login"],
        profiles=brands,
    )
    assert match.brand is not None
    assert match.brand.brand_id == "hdfc_bank"
    assert match.domain_mismatch is True


@pytest.mark.parametrize(
    ("score", "expected"),
    [(0, "BENIGN"), (49.9, "BENIGN"), (50, "SUSPICIOUS"), (85, "HIGH_RISK_PHISHING")],
)
def test_classification_thresholds(score: float, expected: str) -> None:
    assert classify(score, get_settings()) == expected


def test_analyze_demo_fixture_returns_explainable_result() -> None:
    signals, score, duration_ms = analyze_url(
        "http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/?session=secure-login&verify=account-update",
        get_settings(),
    )
    assert duration_ms >= 0
    assert signals["demo_fixture"]["is_demo_fixture"] is True
    assert signals["brand"]["target_brand"] == "HDFC Bank"
    assert signals["ml"]["status"] == "not_evaluated"
    assert signals["visual"]["status"] == "not_evaluated"
    assert score.risk_score >= 50
    assert score.evidence
