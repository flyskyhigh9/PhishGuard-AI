"""
AI-powered web reputation search.

Performs a DuckDuckGo HTML search for the submitted domain, scrapes the first
page of results (title + snippet text), and passes the context to the NVIDIA AI
model with a structured prompt asking it to assess web reputation.

The AI returns a 0-100 reputation score and a short reasoning summary.
This runs only when ENABLE_AI_WEB_SEARCH=true in settings.

No external API keys required beyond the existing NVIDIA key.
"""
from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup

from app.core.config import Settings

logger = logging.getLogger(__name__)

DUCKDUCKGO_SEARCH_URL = "https://html.duckduckgo.com/html/"
SEARCH_QUERY_TEMPLATE = (
    "{domain} phishing scam malware site:virustotal.com OR site:reddit.com "
    "OR site:trustpilot.com OR site:safeweb.norton.com OR site:urlvoid.com"
)
# Fallback simple query if the main one yields nothing
SIMPLE_QUERY_TEMPLATE = "{domain} phishing scam"

# How many snippet chars to pass to the AI
MAX_OSINT_CHARS = 1500


def _scrape_ddg(query: str, timeout: float) -> str:
    """Fetch DuckDuckGo HTML results and extract snippet text."""
    try:
        resp = httpx.post(
            DUCKDUCKGO_SEARCH_URL,
            data={"q": query, "b": "", "kl": "us-en"},
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
                "Accept": "text/html,application/xhtml+xml",
            },
            timeout=timeout,
            follow_redirects=True,
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        snippets: list[str] = []
        # DuckDuckGo HTML result elements
        for result in soup.select(".result__body")[:8]:
            title_el = result.select_one(".result__a")
            snippet_el = result.select_one(".result__snippet")
            title = title_el.get_text(strip=True) if title_el else ""
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            if title or snippet:
                snippets.append(f"[{title}] {snippet}")
        return "\n".join(snippets)[:MAX_OSINT_CHARS]
    except Exception as exc:
        logger.debug("DuckDuckGo scrape failed: %s", exc)
        return ""


@dataclass
class AIWebReputationResult:
    score: float              # 0–100, higher = more suspicious
    classification: str       # BENIGN / SUSPICIOUS / HIGH_RISK
    reasoning: str
    osint_text: str           # raw search snippets used
    duration_ms: int
    error: str | None = None


_SCORE_RE = re.compile(r"\b(?:SCORE|score)[:\s]*(\d{1,3})", re.IGNORECASE)
_PLAIN_SCORE_RE = re.compile(r"(?<!\w)(\d{1,3})(?:\s*/\s*100)?(?!\w)")


def _parse_score(text: str) -> float:
    m = _SCORE_RE.search(text)
    if m:
        return min(100.0, max(0.0, float(m.group(1))))
    m = _PLAIN_SCORE_RE.search(text)
    if m:
        val = float(m.group(1))
        if 0 <= val <= 100:
            return val
    return 50.0  # neutral default if AI does not output a number


def _classify(score: float) -> str:
    if score >= 75:
        return "HIGH_RISK"
    if score >= 35:
        return "SUSPICIOUS"
    return "BENIGN"


def get_ai_web_reputation(
    url: str,
    hostname: str,
    registered_domain: str,
    signals: dict,
    settings: Settings,
) -> AIWebReputationResult:
    """
    Gather DuckDuckGo OSINT for the domain and pass it to NVIDIA AI for reputation scoring.

    Returns AIWebReputationResult.  On any failure returns a neutral score (50)
    so it does not block analysis.
    """
    start = time.perf_counter()

    if not settings.enable_ai_web_search:
        return AIWebReputationResult(
            score=0.0,
            classification="BENIGN",
            reasoning="AI web search is disabled.",
            osint_text="",
            duration_ms=0,
        )

    # Step 1: Scrape search results
    query = SEARCH_QUERY_TEMPLATE.format(domain=registered_domain)
    osint_text = _scrape_ddg(query, settings.ai_web_search_timeout_s / 2)
    if not osint_text:
        query = SIMPLE_QUERY_TEMPLATE.format(domain=registered_domain)
        osint_text = _scrape_ddg(query, settings.ai_web_search_timeout_s / 2)

    # Step 2: Build the AI prompt
    brand_info = signals.get("brand", {})
    target_brand = brand_info.get("target_brand") or "unknown"
    brand_mismatch = brand_info.get("brand_domain_mismatch", False)
    lexical_score = signals.get("lexical", {}).get("lexical_score", 0)

    prompt = f"""You are a cybersecurity analyst for PhishGuard AI.
Assess the web reputation of this domain for phishing/malware risk.

URL submitted: {url}
Hostname: {hostname}
Registered domain: {registered_domain}
Possible brand impersonation target: {target_brand}
Brand domain mismatch detected: {brand_mismatch}
URL lexical suspicion score: {lexical_score}/100

Search engine snippets about this domain (from DuckDuckGo):
---
{osint_text if osint_text else "(no search results found)"}
---

Instructions:
1. Analyse the search snippets for any reports of phishing, scams, malware, or abuse.
2. Consider whether the domain impersonates a known brand on an unauthorized domain.
3. Return your assessment in this EXACT format (no other text):

SCORE: <integer 0-100>
REASONING: <1-3 sentences explaining your assessment>

Where SCORE 0 = completely safe, 100 = confirmed malicious.
Score 0-34 = BENIGN, 35-74 = SUSPICIOUS, 75-100 = HIGH_RISK.
"""

    # Step 3: Call AI
    try:
        from app.services.ai.provider import AI_PROVIDER_EXCEPTIONS, NvidiaAIProvider  # noqa: PLC0415
        ai_result = NvidiaAIProvider(settings).completion(prompt, max_tokens=256)
        content = ai_result.content or ""
        score = _parse_score(content)
        duration_ms = round((time.perf_counter() - start) * 1000)
        return AIWebReputationResult(
            score=score,
            classification=_classify(score),
            reasoning=content,
            osint_text=osint_text,
            duration_ms=duration_ms,
        )
    except Exception as exc:
        duration_ms = round((time.perf_counter() - start) * 1000)
        logger.warning("AI web reputation failed: %s", exc)
        return AIWebReputationResult(
            score=0.0,
            classification="BENIGN",
            reasoning="AI web search failed.",
            osint_text=osint_text,
            duration_ms=duration_ms,
            error=str(exc),
        )
