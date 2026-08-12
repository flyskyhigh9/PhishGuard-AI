from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from urllib.parse import SplitResult, quote, unquote, urlsplit, urlunsplit

import idna
import tldextract

SUSPICIOUS_KEYWORDS = {
    "account",
    "authenticate",
    "bank",
    "confirm",
    "login",
    "password",
    "payment",
    "secure",
    "signin",
    "support",
    "update",
    "verification",
    "verify",
    "wallet",
}

_extractor = tldextract.TLDExtract(suffix_list_urls=())


class URLAnalysisError(ValueError):
    pass


@dataclass(frozen=True)
class NormalizedURL:
    raw_url: str
    normalized_url: str
    parsed: SplitResult
    hostname: str
    port: int | None
    unicode_hostname: bool


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def levenshtein_distance(left: str, right: str) -> int:
    if left == right:
        return 0
    if not left:
        return len(right)
    if not right:
        return len(left)

    previous = list(range(len(right) + 1))
    for i, left_char in enumerate(left, start=1):
        current = [i]
        for j, right_char in enumerate(right, start=1):
            insert = current[j - 1] + 1
            delete = previous[j] + 1
            replace = previous[j - 1] + (left_char != right_char)
            current.append(min(insert, delete, replace))
        previous = current
    return previous[-1]


def normalize_url(raw_url: str) -> NormalizedURL:
    value = raw_url.strip()
    if not value:
        raise URLAnalysisError("URL is required.")

    parsed = urlsplit(value)
    if not parsed.scheme:
        value = f"https://{value}"
        parsed = urlsplit(value)

    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"}:
        raise URLAnalysisError(f"Unsupported URL scheme: {scheme or 'missing'}.")

    if not parsed.netloc or not parsed.hostname:
        raise URLAnalysisError("URL must include a hostname.")

    raw_hostname = parsed.hostname.rstrip(".")
    if not raw_hostname:
        raise URLAnalysisError("URL must include a hostname.")

    unicode_hostname = any(ord(char) > 127 for char in raw_hostname)
    hostname = raw_hostname.lower()
    try:
        hostname = idna.encode(hostname).decode("ascii")
    except idna.IDNAError as exc:
        raise URLAnalysisError("Hostname is not a valid IDN/domain.") from exc

    netloc = hostname
    if parsed.port:
        default_port = (scheme == "http" and parsed.port == 80) or (
            scheme == "https" and parsed.port == 443
        )
        if not default_port:
            netloc = f"{hostname}:{parsed.port}"

    path = quote(unquote(parsed.path or "/"), safe="/:%@")
    normalized = urlunsplit(
        (scheme, netloc, path, parsed.query, "")
    )
    normalized_parsed = urlsplit(normalized)

    return NormalizedURL(
        raw_url=raw_url,
        normalized_url=normalized,
        parsed=normalized_parsed,
        hostname=hostname,
        port=parsed.port,
        unicode_hostname=unicode_hostname,
    )


def _special_character_count(value: str) -> int:
    return sum(1 for char in value if not char.isalnum() and char not in {".", "/"})


def _url_tokens(value: str) -> list[str]:
    return [token for token in re.split(r"[^a-zA-Z0-9]+", value.lower()) if token]


def extract_lexical_features(normalized: NormalizedURL) -> dict:
    parsed = normalized.parsed
    extracted = _extractor(normalized.hostname)
    registered_domain = (
        f"{extracted.domain}.{extracted.suffix}" if extracted.suffix else extracted.domain
    )
    subdomain = extracted.subdomain or ""
    tokens = _url_tokens(normalized.normalized_url)
    suspicious_terms = sorted(set(tokens).intersection(SUSPICIOUS_KEYWORDS))
    hostname_digits = sum(char.isdigit() for char in normalized.hostname)
    url_digits = sum(char.isdigit() for char in normalized.normalized_url)
    hyphens = normalized.hostname.count("-")
    path_depth = len([part for part in parsed.path.split("/") if part])
    has_url_encoding = "%" in parsed.path or "%" in parsed.query
    punycode_flag = "xn--" in normalized.hostname
    normalized_host = unicodedata.normalize("NFKD", normalized.hostname)
    homoglyph_flag = normalized.unicode_hostname or normalized_host != normalized.hostname

    # Each suspicious keyword hit adds 12 points (was 18) to reduce FP on legit sites.
    # A real phishing URL typically stacks 3+ terms (e.g. secure-verify-account-login).
    keyword_score = min(100.0, len(suspicious_terms) * 12.0)
    subdomain_score = len(subdomain.split(".")) * 7.0 if subdomain else 0.0
    complexity_score = min(
        100.0,
        # Entropy multiplier reduced 11→8: common short domains like paypal.com score ~23
        # instead of ~32, reducing false contribution on benign short-word domains.
        shannon_entropy(normalized.hostname) * 8.0
        + subdomain_score
        + _special_character_count(normalized.normalized_url) * 0.8
        + url_digits * 0.6
        + hyphens * 3.0
        + max(0, path_depth - 3) * 5.0,
    )
    flag_score = sum(
        [
            18.0 if "@" in normalized.raw_url else 0.0,
            24.0 if punycode_flag else 0.0,
            18.0 if homoglyph_flag else 0.0,
            12.0 if has_url_encoding else 0.0,
            10.0 if path_depth > 5 else 0.0,
        ]
    )
    lexical_score = min(
        100.0,
        keyword_score * 0.40 + complexity_score * 0.30 + flag_score,
    )

    return {
        "status": "evaluated",
        "source": "HEURISTIC",
        "normalized_url": normalized.normalized_url,
        "scheme": parsed.scheme,
        "hostname": normalized.hostname,
        "registered_domain": registered_domain,
        "subdomain": subdomain,
        "tld": extracted.suffix,
        "path": parsed.path,
        "query_length": len(parsed.query),
        "url_length": len(normalized.normalized_url),
        "hostname_length": len(normalized.hostname),
        "subdomain_count": len(subdomain.split(".")) if subdomain else 0,
        "special_character_count": _special_character_count(normalized.normalized_url),
        "digit_count": url_digits,
        "hostname_digit_count": hostname_digits,
        "hyphen_count": hyphens,
        "path_depth": path_depth,
        "suspicious_keywords": suspicious_terms,
        "suspicious_keyword_score": keyword_score,
        "has_at_symbol": "@" in normalized.raw_url,
        "has_ip_host": False,
        "has_url_encoding": has_url_encoding,
        "punycode_flag": punycode_flag,
        "homoglyph_flag": homoglyph_flag,
        "unicode_hostname": normalized.unicode_hostname,
        "entropy": round(shannon_entropy(normalized.hostname), 4),
        "domain_complexity_score": round(complexity_score, 2),
        "lexical_score": round(lexical_score, 2),
        "tokens": tokens[:40],
    }
