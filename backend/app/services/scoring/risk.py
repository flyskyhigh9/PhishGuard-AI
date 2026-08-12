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
    ai_web = signals.get("ai_web_search", {})

    lexical_score = float(lexical["lexical_score"])
    brand_score = 100.0 if brand["brand_domain_mismatch"] else 0.0
    credential_score = float(credential["credential_intention_score"])
    threat_score = 100.0 if threat["threat_feed_match"] else 0.0
    demo_score = 100.0 if demo["fixture_type"] in {"phishing_like", "brand_impersonation"} else 0.0
    ai_web_score = float(ai_web.get("score") or 0.0)

    # Authorized-domain suppression:
    # If the URL is confirmed on a known brand's legitimate domain (e.g. paypal.com → PayPal),
    # legitimate sites routinely use words like "login", "account", "secure" in their paths.
    # These are NOT phishing signals when the domain ownership is verified. Suppress them so
    # that genuine brand pages score very low (≤ 10) and don't trigger false alarms.
    if brand.get("authorized_domain"):
        # Dampen lexical score heavily — keep only structural/entropy anomalies
        lexical_score = lexical_score * 0.25
        # Zero out credential score — legit login pages are expected
        credential_score = 0.0
        # No brand mismatch possible on an authorized domain
        brand_score = 0.0
        # Dampen AI web score for authorized domains
        ai_web_score = ai_web_score * 0.2

    weighted = (
        lexical_score * settings.heuristic_weight_lexical
        + brand_score * settings.heuristic_weight_brand_mismatch
        + credential_score * settings.heuristic_weight_credential
        + threat_score * settings.heuristic_weight_threat_intel
        + demo_score * settings.heuristic_weight_demo_fixture
        + ai_web_score * settings.heuristic_weight_ai_web
    )

    # Local blocklist match: strong additive signal regardless of other scores.
    # Not as strong as a live feed match, but meaningful. Exclude authorized brand domains.
    if threat.get("local_blocklist_match") and not brand.get("authorized_domain"):
        weighted = max(weighted, 65.0)  # ensure at least SUSPICIOUS

    # Hard cap: authorized brand domains should never exceed 10 (informational only).
    # Threat feed match overrides this cap — if a confirmed brand domain appears in a
    # threat feed it may have been compromised.
    if brand.get("authorized_domain") and not threat["threat_feed_match"]:
        weighted = min(weighted, 10.0)

    # Confirmed live threat feed hit → hard override to HIGH_RISK.
    if threat["threat_feed_match"] and not threat.get("local_blocklist_match"):
        weighted = max(weighted, 95.0)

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
        if brand.get("authorized_domain"):
            evidence.append(
                "Authorized-domain suppression applied: credential and keyword signals "
                "are suppressed because the domain is a confirmed legitimate brand domain. "
                "Words like 'login', 'account', 'secure' are normal on genuine brand sites."
            )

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

    # Threat intelligence evidence
    threat = signals["threat_intelligence"]
    if threat.get("threat_feed_match"):
        matches = threat.get("matches", [])
        sources = list({m["source"] for m in matches})
        evidence.append(
            f"CONFIRMED THREAT FEED MATCH: URL or hostname found in {', '.join(sources)}. "
            "Risk score has been hard-elevated to HIGH_RISK."
        )
        for m in matches[:3]:
            ref = f" (ref: {m['reference']})" if m.get("reference") else ""
            evidence.append(
                f"  Feed: {m['source']} | Threat: {m['threat_type']} "
                f"| Status: {m['url_status']}{ref}"
            )
    elif threat.get("local_blocklist_match"):
        evidence.append(
            "LOCAL BLOCKLIST MATCH: URL/hostname found in the Kaggle malicious-URL dataset. "
            "Risk score elevated to SUSPICIOUS minimum."
        )
    else:
        feeds = threat.get("checked_feeds", [])
        if feeds:
            evidence.append(f"No threat matches found in: {', '.join(feeds)}.")
        else:
            evidence.append("No threat intelligence feeds were checked.")

    # AI web search evidence
    ai_web = signals.get("ai_web_search", {})
    if ai_web.get("status") == "evaluated":
        ai_score = ai_web.get("score", 0)
        ai_class = ai_web.get("classification", "BENIGN")
        evidence.append(
            f"AI web reputation search: score {ai_score}/100 ({ai_class}). "
            f"Search snippets found: {ai_web.get('osint_snippets_found', False)}."
        )
        reasoning = ai_web.get("reasoning", "")
        if reasoning:
            # Extract just the REASONING: line from the AI response
            for line in reasoning.splitlines():
                if line.strip().startswith("REASONING:"):
                    evidence.append(f"  AI reasoning: {line.strip()[len('REASONING:'):].strip()}")
                    break
    elif ai_web.get("status") == "disabled":
        evidence.append("AI web search is disabled (set ENABLE_AI_WEB_SEARCH=true to enable).")

    return evidence
