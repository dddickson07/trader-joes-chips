"""Free-text -> canonical Product ID via fuzzy matching against aliases.

We index every alias + canonical name -> product_id once and then score each
incoming text against the alias list using rapidfuzz partial-token-set ratio.

Returns a list of `(product_id, span, score)` matches per text.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

from rapidfuzz import fuzz, process
from sqlalchemy.orm import Session

from backend.db.models import Product

MIN_FUZZY_SCORE = 96      # very strict; fuzzy is fallback for typos only
MIN_FUZZY_ALIAS_LEN = 10  # avoid short aliases producing fuzzy false positives


@dataclass
class Match:
    product_id: int
    product_slug: str
    product_type: str  # "chip" | "dip"
    alias_matched: str
    score: float
    span: tuple[int, int]


@dataclass
class _Index:
    aliases: list[str]
    by_alias: dict[str, tuple[int, str, str]]  # alias_lower -> (id, slug, type)


def _norm(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s&]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def build_index(db: Session) -> _Index:
    rows: list[Product] = db.query(Product).all()
    by_alias: dict[str, tuple[int, str, str]] = {}
    for p in rows:
        candidates = {p.name, *(p.aliases or [])}
        for c in candidates:
            key = _norm(c)
            if key and key not in by_alias:
                by_alias[key] = (p.id, p.slug, p.type)
    return _Index(aliases=list(by_alias.keys()), by_alias=by_alias)


@lru_cache(maxsize=1)
def _cached_index_holder() -> dict:
    return {}


def get_index(db: Session, refresh: bool = False) -> _Index:
    holder = _cached_index_holder()
    if refresh or "idx" not in holder:
        holder["idx"] = build_index(db)
    return holder["idx"]


def find_matches(text: str, index: _Index, *, limit: int = 10) -> list[Match]:
    """Find product mentions in `text`.

    1. Exact substring match on aliases (high precision).
    2. Fuzzy fallback only for typo-style misses, with a strict threshold AND
       a minimum alias length to prevent shared-token cross-matches between
       similar products (e.g. "blue corn" matching when "white corn" is present).
    """
    if not text:
        return []
    norm = _norm(text)
    seen: dict[int, Match] = {}

    for alias, (pid, slug, ptype) in index.by_alias.items():
        if len(alias) < 4:
            continue
        idx = norm.find(alias)
        if idx != -1:
            m = Match(
                product_id=pid,
                product_slug=slug,
                product_type=ptype,
                alias_matched=alias,
                score=100.0,
                span=(idx, idx + len(alias)),
            )
            existing = seen.get(pid)
            if existing is None or m.score > existing.score:
                seen[pid] = m

    long_aliases = [a for a in index.aliases if len(a) >= MIN_FUZZY_ALIAS_LEN]
    if long_aliases:
        fuzzy_hits = process.extract(
            norm,
            long_aliases,
            scorer=fuzz.partial_ratio,
            limit=limit,
            score_cutoff=MIN_FUZZY_SCORE,
        )
        for alias, score, _ in fuzzy_hits:
            pid, slug, ptype = index.by_alias[alias]
            if pid in seen:
                continue
            idx = norm.find(alias)
            span = (idx, idx + len(alias)) if idx != -1 else (0, 0)
            seen[pid] = Match(
                product_id=pid,
                product_slug=slug,
                product_type=ptype,
                alias_matched=alias,
                score=float(score),
                span=span,
            )

    return list(seen.values())
