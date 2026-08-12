"""
Live threat intelligence feed lookups.

Checks each submitted URL against:
 - PhishTank (no API key required, free POST endpoint)
 - URLhaus (requires Auth-Key in settings.urlhaus_auth_key, skipped if empty)
 - Local Kaggle blocklist via SQLite (fast in-process lookup)

All external calls have a per-feed timeout and fail silently — the heuristic
scoring continues if feeds are unavailable.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

import httpx
from sqlalchemy.orm import Session

from app.core.config import Settings

logger = logging.getLogger(__name__)

PHISHTANK_ENDPOINT = "https://checkurl.phishtank.com/checkurl/"
URLHAUS_URL_ENDPOINT = "https://urlhaus-api.abuse.ch/v1/url/"
URLHAUS_HOST_ENDPOINT = "https://urlhaus-api.abuse.ch/v1/host/"


@dataclass
class ThreatFeedMatch:
    source: str
    threat_type: str
    url_status: str
    reference: str = ""
    tags: list[str] = field(default_factory=list)
    raw: dict = field(default_factory=dict)


@dataclass
class ThreatIntelResult:
    threat_feed_match: bool
    matches: list[ThreatFeedMatch] = field(default_factory=list)
    checked_feeds: list[str] = field(default_factory=list)
    local_blocklist_match: bool = False
    errors: list[str] = field(default_factory=list)


def _check_phishtank(url: str, timeout: float) -> ThreatFeedMatch | None:
    """Query PhishTank for a URL. No API key required."""
    try:
        resp = httpx.post(
            PHISHTANK_ENDPOINT,
            data={"url": url, "format": "json"},
            headers={"User-Agent": "phishtank/phishguard-ai"},
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", {})
        if results.get("in_database") and results.get("valid"):
            return ThreatFeedMatch(
                source="phishtank",
                threat_type="phishing",
                url_status="confirmed_phish",
                reference=results.get("phish_detail_page", ""),
                tags=[],
                raw=results,
            )
    except Exception as exc:
        logger.debug("PhishTank lookup failed: %s", exc)
    return None


def _check_urlhaus_url(url: str, auth_key: str, timeout: float) -> ThreatFeedMatch | None:
    """Query URLhaus for a specific URL. Requires Auth-Key."""
    if not auth_key:
        return None
    try:
        resp = httpx.post(
            URLHAUS_URL_ENDPOINT,
            data={"url": url},
            headers={"Auth-Key": auth_key},
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("query_status") == "is_available":
            url_status = data.get("url_status", "unknown")
            if url_status in ("online", "offline"):
                return ThreatFeedMatch(
                    source="urlhaus",
                    threat_type=data.get("threat", "malware_download"),
                    url_status=url_status,
                    reference=data.get("urlhaus_reference", ""),
                    tags=[t.get("tag", "") for t in (data.get("tags") or [])],
                    raw=data,
                )
    except Exception as exc:
        logger.debug("URLhaus URL lookup failed: %s", exc)
    return None


def _check_urlhaus_host(hostname: str, auth_key: str, timeout: float) -> ThreatFeedMatch | None:
    """Query URLhaus for a hostname. Requires Auth-Key."""
    if not auth_key:
        return None
    try:
        resp = httpx.post(
            URLHAUS_HOST_ENDPOINT,
            data={"host": hostname},
            headers={"Auth-Key": auth_key},
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("query_status") == "is_host":
            urls_online = [u for u in (data.get("urls") or []) if u.get("url_status") == "online"]
            if urls_online:
                return ThreatFeedMatch(
                    source="urlhaus_host",
                    threat_type="malware_host",
                    url_status="online",
                    reference=data.get("urlhaus_reference", ""),
                    tags=[],
                    raw={"online_url_count": len(urls_online)},
                )
    except Exception as exc:
        logger.debug("URLhaus host lookup failed: %s", exc)
    return None


def check_all_feeds(
    url: str,
    hostname: str,
    settings: Settings,
    db: Session | None = None,
) -> ThreatIntelResult:
    """Run all configured threat feeds and return aggregated results.

    All external calls are best-effort with timeouts; failures are logged and
    treated as "no match" so analysis always completes.
    """
    result = ThreatIntelResult(threat_feed_match=False)
    timeout = settings.threat_feed_timeout_s

    # 1. Local blocklist (SQLite — fast, no network)
    if settings.enable_local_blocklist and db is not None:
        from app.services.threat_intel.blocklist_loader import is_url_blocked  # noqa: PLC0415
        local_match = is_url_blocked(url, hostname, db)
        if local_match:
            result.local_blocklist_match = True
            result.threat_feed_match = True
            result.matches.append(ThreatFeedMatch(
                source="local_blocklist_kaggle",
                threat_type=local_match.get("threat_type", "malicious"),
                url_status="listed",
                reference="",
                tags=["local"],
                raw=local_match,
            ))
        result.checked_feeds.append("local_blocklist")

    # 2. PhishTank (no key required)
    if settings.enable_external_threat_feeds:
        pt_match = _check_phishtank(url, timeout)
        if pt_match:
            result.threat_feed_match = True
            result.matches.append(pt_match)
        result.checked_feeds.append("phishtank")

        # 3. URLhaus (requires Auth-Key)
        if settings.urlhaus_auth_key:
            uh_match = _check_urlhaus_url(url, settings.urlhaus_auth_key, timeout)
            if uh_match:
                result.threat_feed_match = True
                result.matches.append(uh_match)
            uh_host = _check_urlhaus_host(hostname, settings.urlhaus_auth_key, timeout)
            if uh_host:
                result.threat_feed_match = True
                result.matches.append(uh_host)
            result.checked_feeds.append("urlhaus")

    return result
