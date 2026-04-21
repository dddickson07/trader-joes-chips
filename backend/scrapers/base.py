"""Shared types + persistence helper for all scrapers.

A scraper produces `RawDoc` objects (text + metadata). The shared `persist_docs`
helper runs them through normalization + sentiment and inserts Mentions and
CoMentions in the DB, deduping on (source, source_id).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from backend.db.models import CoMention, Mention
from backend.pipeline.cooccurrence import extract_combos
from backend.pipeline.normalize import find_matches, get_index
from backend.pipeline.sentiment import score_text


@dataclass
class RawDoc:
    source: str                       # "reddit" | "blog" | "youtube" | "cca"
    source_id: str                    # stable per-source ID for dedupe
    source_url: str | None = None
    author: str | None = None
    posted_at: datetime | None = None
    text: str = ""
    upvotes: int = 0
    extra: dict = field(default_factory=dict)


def _snippet(text: str, span: tuple[int, int], radius: int = 120) -> str:
    if not text:
        return ""
    s = max(0, span[0] - radius)
    e = min(len(text), span[1] + radius)
    snippet = text[s:e].strip()
    if s > 0:
        snippet = "..." + snippet
    if e < len(text):
        snippet = snippet + "..."
    return snippet[:400]


def persist_docs(db: Session, docs: list[RawDoc]) -> tuple[int, int]:
    """Persist mentions + combos. Returns (mentions_added, combos_added)."""
    index = get_index(db, refresh=True)
    n_mentions = 0
    n_combos = 0

    for doc in docs:
        if not doc.text:
            continue
        matches = find_matches(doc.text, index)
        text_sentiment = score_text(doc.text) if matches else 0.0

        for m in matches:
            snippet = _snippet(doc.text, m.span)
            stmt = sqlite_insert(Mention).values(
                product_id=m.product_id,
                source=doc.source,
                source_url=doc.source_url,
                source_id=doc.source_id,
                author=doc.author,
                posted_at=doc.posted_at,
                snippet=snippet or doc.text[:400],
                raw_text=doc.text[:2000],
                sentiment=text_sentiment,
                upvotes=doc.upvotes,
                weight=1.0,
            ).on_conflict_do_nothing(index_elements=["product_id", "source", "source_id"])
            res = db.execute(stmt)
            if res.rowcount:
                n_mentions += 1

        for hit in extract_combos(doc.text, index):
            db.add(
                CoMention(
                    chip_id=hit.chip_id,
                    dip_id=hit.dip_id,
                    source=doc.source,
                    source_url=doc.source_url,
                    snippet=hit.snippet,
                    sentiment=hit.sentiment,
                    posted_at=doc.posted_at,
                    weight=1.0,
                )
            )
            n_combos += 1

    db.commit()
    return n_mentions, n_combos
