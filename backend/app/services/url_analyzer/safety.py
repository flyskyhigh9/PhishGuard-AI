from __future__ import annotations

import ipaddress
from dataclasses import dataclass

from app.core.config import Settings
from app.services.url_analyzer.lexical import NormalizedURL

BLOCKED_HOSTNAMES = {"localhost"}
BLOCKED_METADATA_IPS = {
    ipaddress.ip_address("169.254.169.254"),
    ipaddress.ip_address("100.100.100.200"),
}
DEMO_FIXTURE_PORTS = {8081}
DEMO_FIXTURE_SEGMENTS = {
    "benign",
    "phishing_like",
    "brand_impersonation",
}


@dataclass(frozen=True)
class URLSafetyResult:
    allowed: bool
    reason: str
    is_demo_fixture: bool = False
    demo_fixture_type: str | None = None
    ip_host: str | None = None


def _literal_ip(hostname: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(hostname.strip("[]"))
    except ValueError:
        return None


def _is_blocked_ip(ip_value: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip_value.is_loopback
        or ip_value.is_private
        or ip_value.is_link_local
        or ip_value.is_multicast
        or ip_value.is_reserved
        or ip_value.is_unspecified
        or ip_value in BLOCKED_METADATA_IPS
    )


def _demo_fixture_type(normalized: NormalizedURL, settings: Settings) -> str | None:
    if not settings.demo_mode:
        return None
    if normalized.port not in DEMO_FIXTURE_PORTS:
        return None
    if normalized.hostname not in {"127.0.0.1", "localhost"}:
        return None

    parts = [part for part in normalized.parsed.path.split("/") if part]
    if not parts or parts[0] not in DEMO_FIXTURE_SEGMENTS:
        return None
    return parts[0]


def validate_url_safety(
    normalized: NormalizedURL,
    settings: Settings,
) -> URLSafetyResult:
    fixture_type = _demo_fixture_type(normalized, settings)
    if fixture_type:
        return URLSafetyResult(
            allowed=True,
            reason="Allowed local demo fixture in DEMO_MODE.",
            is_demo_fixture=True,
            demo_fixture_type=fixture_type,
            ip_host=normalized.hostname,
        )

    hostname = normalized.hostname.lower()
    if hostname in BLOCKED_HOSTNAMES or hostname.endswith(".localhost"):
        return URLSafetyResult(False, "Localhost hostnames are blocked.")

    ip_value = _literal_ip(hostname)
    if ip_value and _is_blocked_ip(ip_value):
        return URLSafetyResult(
            allowed=False,
            reason=f"Blocked unsafe IP address range: {ip_value}.",
            ip_host=str(ip_value),
        )

    return URLSafetyResult(
        allowed=True,
        reason="URL passed static SSRF checks.",
        ip_host=str(ip_value) if ip_value else None,
    )
