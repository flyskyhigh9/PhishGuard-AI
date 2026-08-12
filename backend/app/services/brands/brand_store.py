from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from app.core.config import Settings
from app.services.url_analyzer.lexical import levenshtein_distance


@dataclass(frozen=True)
class BrandProfile:
    brand_id: str
    display_name: str
    legitimate_domains: list[str]
    reference_urls: list[str]
    keywords: list[str]
    aliases: list[str]


@dataclass(frozen=True)
class BrandMatch:
    brand: BrandProfile | None
    score: float
    closest_domain: str | None
    levenshtein_distance: int | None
    normalized_edit_similarity: float | None
    token_similarity: float
    authorized_domain: bool
    domain_mismatch: bool


def _tokens(value: str) -> set[str]:
    return {token for token in re.split(r"[^a-zA-Z0-9]+", value.lower()) if token}


def load_brand_profiles(settings: Settings) -> list[BrandProfile]:
    brand_dir = Path(settings.brand_data_dir)
    if not brand_dir.exists():
        package_relative = Path(__file__).resolve().parent / "data"
        if package_relative.exists():
            brand_dir = package_relative
        else:
            repo_relative = Path(__file__).resolve().parents[4] / "data" / "brands"
            if repo_relative.exists():
                brand_dir = repo_relative
    profiles: list[BrandProfile] = []
    if not brand_dir.exists():
        return profiles

    for path in sorted(brand_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        profiles.append(
            BrandProfile(
                brand_id=data["brand_id"],
                display_name=data["display_name"],
                legitimate_domains=list(data.get("legitimate_domains", [])),
                reference_urls=list(data.get("reference_urls", [])),
                keywords=list(data.get("keywords", [])),
                aliases=list(data.get("aliases", [])),
            )
        )
    return profiles


def is_authorized_domain(hostname: str, legitimate_domains: list[str]) -> bool:
    host = hostname.lower()
    for domain in legitimate_domains:
        normalized_domain = domain.lower()
        if host == normalized_domain or host.endswith(f".{normalized_domain}"):
            return True
    return False


def match_brand(
    hostname: str,
    registered_domain: str,
    url_tokens: list[str],
    profiles: list[BrandProfile],
) -> BrandMatch:
    input_tokens = set(url_tokens)
    best: BrandMatch | None = None

    # Step 1: Check for exact match against legitimate domains FIRST
    for brand in profiles:
        if is_authorized_domain(hostname, brand.legitimate_domains):
            return BrandMatch(
                brand=brand,
                score=100.0,
                closest_domain=registered_domain,
                levenshtein_distance=0,
                normalized_edit_similarity=1.0,
                token_similarity=1.0,
                authorized_domain=True,
                domain_mismatch=False,
            )

    # Step 2: Search for potential brand impersonation mismatch
    for brand in profiles:
        closest_domain = None
        closest_distance = None
        best_domain_similarity = 0.0
        for domain in brand.legitimate_domains:
            distance = levenshtein_distance(registered_domain, domain)
            similarity = 1.0 - (distance / max(len(registered_domain), len(domain), 1))
            if similarity > best_domain_similarity:
                best_domain_similarity = similarity
                closest_domain = domain
                closest_distance = distance

        brand_tokens = _tokens(" ".join([brand.display_name, *brand.keywords, *brand.aliases]))
        matched_tokens = input_tokens.intersection(brand_tokens)
        token_similarity = len(matched_tokens) / max(len(brand_tokens), 1)

        # Only use domain similarity if distance is small (<= 2) or similarity is high (>= 0.82)
        # OR if there is a direct keyword token match
        effective_domain_sim = (
            best_domain_similarity
            if (
                best_domain_similarity >= 0.82
                or (closest_distance is not None and closest_distance <= 2)
            )
            else 0.0
        )

        score = max(effective_domain_sim * 100.0, min(100.0, token_similarity * 140.0))
        authorized = is_authorized_domain(hostname, brand.legitimate_domains)

        # Domain mismatch requires effective score >= 30.0 or active brand token match
        has_token_match = len(matched_tokens) > 0
        domain_mismatch = bool((score >= 30.0 or has_token_match) and not authorized)

        match = BrandMatch(
            brand=brand,
            score=round(score, 2),
            closest_domain=closest_domain,
            levenshtein_distance=closest_distance,
            normalized_edit_similarity=round(best_domain_similarity, 4),
            token_similarity=round(token_similarity, 4),
            authorized_domain=authorized,
            domain_mismatch=domain_mismatch,
        )
        if best is None or match.score > best.score:
            best = match

    if best and best.score >= 30.0:
        return best

    return BrandMatch(
        brand=None,
        score=0.0,
        closest_domain=None,
        levenshtein_distance=None,
        normalized_edit_similarity=None,
        token_similarity=0.0,
        authorized_domain=False,
        domain_mismatch=False,
    )

