"""
Kaggle malicious-URL dataset loader.

Downloads the dataset CSV on first startup, normalises hostnames, and bulk-inserts
into the `local_threat_urls` table.  Subsequent calls skip the download if the table
already contains rows.

Dataset: "Using Machine Learning To Detect Malicious URLs"
Source:  https://github.com/faizann24/Using-Machine-Learning-To-Detect-Malicious-URLs
Licence: The dataset is publicly shared for academic/research use.

Falls back to an empty blocklist on any network or parse failure — the heuristic
scoring continues working normally without the blocklist.
"""
from __future__ import annotations

import csv
import io
import logging
import threading
from pathlib import Path

import httpx
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.core.config import Settings

logger = logging.getLogger(__name__)

# Singleton guard: only one load attempt per process.
_load_lock = threading.Lock()
_loaded = False


def _count_entries(db: Session) -> int:
    try:
        return db.execute(text("SELECT COUNT(*) FROM local_threat_urls")).scalar_one()
    except Exception:
        return 0


def load_kaggle_blocklist(db: Session, settings: Settings) -> None:
    """Download and insert the Kaggle malicious-URL CSV into SQLite.

    Safe to call multiple times — skips if table already populated.
    """
    global _loaded
    with _load_lock:
        if _loaded:
            return
        if _count_entries(db) > 0:
            _loaded = True
            logger.info("Local blocklist already populated, skipping download.")
            return

        logger.info("Downloading Kaggle malicious-URL blocklist …")
        try:
            resp = httpx.get(
                settings.kaggle_blocklist_url,
                timeout=30,
                follow_redirects=True,
            )
            resp.raise_for_status()
            content = resp.text
        except Exception as exc:
            logger.warning("Blocklist download failed: %s — running without local blocklist.", exc)
            _loaded = True
            return

        _parse_and_insert(content, db)
        _loaded = True


def _parse_and_insert(csv_text: str, db: Session) -> None:
    """Parse the CSV and bulk-insert malicious/phishing/defacement rows."""
    from app.models.local_threat import LocalThreatURL  # noqa: PLC0415

    reader = csv.DictReader(io.StringIO(csv_text))

    # The Kaggle dataset columns are typically: 'url', 'type'
    # where type is one of: benign, defacement, phishing, malware
    batch: list[dict] = []
    seen: set[str] = set()
    malicious_types = {"phishing", "malware", "defacement"}

    for row in reader:
        url = (row.get("url") or row.get("URL") or "").strip()
        threat_type = (row.get("type") or row.get("Type") or "malicious").strip().lower()
        if not url or threat_type == "benign":
            continue
        if url in seen:
            continue
        seen.add(url)

        # Extract hostname from URL string.
        try:
            from urllib.parse import urlsplit  # noqa: PLC0415
            parsed = urlsplit(url if "://" in url else f"http://{url}")
            hostname = (parsed.hostname or "").lower().strip(".")
        except Exception:
            hostname = url.split("/")[0].lower()

        if not hostname:
            continue

        batch.append({
            "url": url[:2048],  # cap length
            "hostname": hostname[:255],
            "threat_type": threat_type if threat_type in malicious_types else "malicious",
            "source": "kaggle_malicious_urls",
        })

        if len(batch) >= 5000:
            _bulk_insert(batch, db)
            batch.clear()

    if batch:
        _bulk_insert(batch, db)

    db.commit()
    total = _count_entries(db)
    logger.info("Local blocklist loaded: %d entries.", total)


def _bulk_insert(batch: list[dict], db: Session) -> None:
    from app.models.local_threat import LocalThreatURL  # noqa: PLC0415

    for item in batch:
        existing = db.get(LocalThreatURL, item["url"])
        if existing is None:
            db.add(LocalThreatURL(**item))
    # flush without commit — caller commits when done.
    try:
        db.flush()
    except Exception:
        db.rollback()


def is_url_blocked(url: str, hostname: str, db: Session) -> dict | None:
    """Check if a URL or hostname is in the local blocklist.

    Returns a match dict or None.
    """
    from app.models.local_threat import LocalThreatURL  # noqa: PLC0415
    from sqlalchemy import or_, select  # noqa: PLC0415

    try:
        stmt = select(LocalThreatURL).where(
            or_(
                LocalThreatURL.url == url,
                LocalThreatURL.url == url.rstrip("/"),
                LocalThreatURL.hostname == hostname,
            )
        ).limit(1)
        row = db.scalars(stmt).first()
        if row:
            return {
                "matched": True,
                "matched_url": row.url,
                "matched_hostname": row.hostname,
                "threat_type": row.threat_type,
                "source": row.source,
            }
    except Exception as exc:
        logger.debug("Local blocklist lookup failed: %s", exc)
    return None
