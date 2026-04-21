"""Stubbed scraper that loads realistic fixture data from data/stub_mentions.json.

Use this to preview the full site (rankings + combos) without setting up Reddit
credentials or hitting any external services.

Usage:
    tj scrape stub
"""
from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

from backend.config import DATA_DIR
from backend.scrapers.base import RawDoc

log = logging.getLogger(__name__)

DEFAULT_FIXTURE = DATA_DIR / "stub_mentions.json"


def _parse_dt(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def fetch(fixture_path: Path | None = None) -> list[RawDoc]:
    """Load stub mentions from a JSON fixture and return RawDocs."""
    path = fixture_path or DEFAULT_FIXTURE
    if not path.exists():
        log.warning("Stub fixture not found at %s", path)
        return []

    with path.open() as f:
        items = json.load(f)

    docs: list[RawDoc] = []
    for it in items:
        docs.append(
            RawDoc(
                source=it.get("source", "reddit"),
                source_id=it["source_id"],
                source_url=it.get("source_url"),
                author=it.get("author"),
                posted_at=_parse_dt(it.get("posted_at")),
                text=it.get("text", ""),
                upvotes=int(it.get("upvotes", 0) or 0),
                extra={"stub": True},
            )
        )
    log.info("Stub: loaded %d docs from %s", len(docs), path)
    return docs
