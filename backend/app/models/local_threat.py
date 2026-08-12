from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class LocalThreatURL(Base):
    """URL/hostname entries loaded from the Kaggle malicious-URL dataset and other local feeds."""

    __tablename__ = "local_threat_urls"

    # Use URL (truncated) as PK to allow fast exact-match dedup on INSERT.
    url: Mapped[str] = mapped_column(Text, primary_key=True)
    hostname: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    threat_type: Mapped[str] = mapped_column(String(64), default="malicious")
    source: Mapped[str] = mapped_column(String(128), default="kaggle_malicious_urls")
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_local_threat_hostname", "hostname"),
    )
