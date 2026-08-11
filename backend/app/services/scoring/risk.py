from __future__ import annotations

from dataclasses import dataclass

from app.core.config import Settings


@dataclass(frozen=True)
class ScoreResult:
    risk_score: float
    classification: str
    evidence: list[str]


def classify(score: float, settings: Settings) -> str:
    if score >= settings.high_risk_threshold:
        return "HIGH_RISK_PHISHING"
    if score >= settings.suspicious_threshold:
        return "SUSPICIOUS"
    return "BENIGN"


def score_analysis(signals: dict, settings: Settings) -> ScoreResult:
    lexical = signals["lexical"]
    brand = signals["brand"]
    credential = signals["credential"]
    threat = signals["threat_intelligence"]
    demo = signals["demo_fixture"]

    lexical_score = float(lexical["lexical_score"])
    brand_score = 100.0 if brand["brand_domain_mismatch"] else 0.0
    credential_score = float(credential["credential_intention_score"])
    threat_score = 100.0 if threat["threat_feed_match"] else 0.0
    demo_score = 100.0 if demo["fixture_type"] in {"phishing_like", "brand_impersonation"} else 0.0

    weighted = (
        lexical_score * settings.heuristic_weight_lexical
        + brand_score * settings.heuristic_weight_brand_mismatch
        + credential_score * settings.heuristic_weight_credential
        + threat_score * settings.heuristic_weight_threat_intel
        + demo_score * settings.heuristic_weight_demo_fixture
    )
    score = round(max(0.0, min(100.0, weighted)), 2)
    evidence = build_evidence(signals)
    return ScoreResult(score, classify(score, settings), evidence)


def build_evidence(signals: dict) -> list[str]:
    evidence: list[str] = []
    lexical = signals["lexical"]
    brand = signals["brand"]
    safety = signals["security"]
    credential = signals["credential"]
    demo = signals["demo_fixture"]

    evidence.append(f"URL normalized to {lexical['normalized_url']}.")
    evidence.append(safety["reason"])

    if demo["is_demo_fixture"]:
        evidence.append(
            f"Local demo fixture type detected: {demo['fixture_type']}."
        )

    if lexical["suspicious_keywords"]:
        evidence.append(
            "Suspicious URL terms detected: "
            + ", ".join(lexical["suspicious_keywords"])
            + "."
        )
    else:
        evidence.append("No suspicious URL keywords detected.")

    if lexical["punycode_flag"]:
        evidence.append("Punycode indicator detected in hostname.")
    else:
        evidence.append("No punycode indicator detected.")

    if lexical["homoglyph_flag"]:
        evidence.append("Unicode or possible homoglyph indicator detected.")
    else:
        evidence.append("No Unicode homoglyph indicator detected.")

    if brand["target_brand"]:
        evidence.append(
            f"URL/domain tokens resemble {brand['target_brand']} "
            f"(brand score {brand['brand_similarity_score']})."
        )
    else:
        evidence.append("No likely impersonated brand detected from URL signals.")

    if brand["brand_domain_mismatch"]:
        evidence.append("Likely brand is not hosted on an authorized brand domain.")
    elif brand["target_brand"]:
        evidence.append("Hostname matches an authorized domain for the detected brand.")

    evidence.append(
        "Credential intention is URL-text heuristic only; page forms are not evaluated yet."
    )
    if credential["credential_terms"]:
        evidence.append(
            "Authentication-related URL terms detected: "
            + ", ".join(credential["credential_terms"])
            + "."
        )

    evidence.append("Metadata enrichment is not evaluated in this slice.")
    evidence.append("Visual similarity is not evaluated in this slice.")
    evidence.append("ML prediction is not evaluated because no trained artifact exists.")
    evidence.append("No local threat-intelligence match was evaluated for this URL.")
    return evidence
