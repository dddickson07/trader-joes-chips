"""Score products and combos from accumulated mentions.

Reads weights from `backend/weights.toml`. Writes Score and ComboScore rows.
"""
from __future__ import annotations

import math
import tomllib
from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.config import settings
from backend.db.models import ComboScore, CoMention, Mention, Product, Score, SourceType


def _load_weights() -> dict:
    with settings.weights_path.open("rb") as f:
        return tomllib.load(f)


def _recency(posted_at: datetime | None, half_life_days: float, now: datetime) -> float:
    if posted_at is None:
        return 0.5
    if posted_at.tzinfo is None:
        posted_at = posted_at.replace(tzinfo=timezone.utc)
    days = max(0.0, (now - posted_at).total_seconds() / 86400.0)
    return 0.5 ** (days / half_life_days)


def _authority_for(source: str, upvotes: int, w: dict) -> float:
    base = float(w["authority_weights"].get(source, 0.2))
    if source == SourceType.REDDIT.value:
        # logistic-ish bump for upvotes
        base += min(0.4, math.log1p(max(0, upvotes)) / 12.0)
    return min(1.0, base)


def score_all(db: Session) -> tuple[int, int]:
    """Recompute Score and ComboScore. Returns (n_products_scored, n_combos)."""
    weights = _load_weights()
    now = datetime.now(timezone.utc)
    half_life = float(weights["recency"]["half_life_days"])
    pw = weights["product"]
    cw = weights["combo"]

    # ---------- product scores ----------
    products = db.query(Product).all()
    mentions = db.query(Mention).all()
    by_pid: dict[int, list[Mention]] = defaultdict(list)
    for m in mentions:
        by_pid[m.product_id].append(m)

    max_count = max((len(v) for v in by_pid.values()), default=1)
    log_max = math.log(max_count + 1) or 1.0

    db.execute(delete(Score))
    n_scored = 0
    for p in products:
        ms = by_pid.get(p.id, [])
        n = len(ms)
        if n == 0:
            continue
        avg_sent = sum(m.sentiment * m.weight for m in ms) / sum(max(m.weight, 1e-6) for m in ms)
        rec = sum(_recency(m.posted_at, half_life, now) for m in ms) / n
        auth = sum(_authority_for(m.source, m.upvotes, weights) for m in ms) / n
        mention_norm = math.log(n + 1) / log_max
        sent_norm = (avg_sent + 1) / 2  # rescale -1..1 -> 0..1

        score = (
            pw["mentions"] * mention_norm
            + pw["sentiment"] * sent_norm
            + pw["recency"] * rec
            + pw["authority"] * auth
        ) * 100.0

        db.add(
            Score(
                product_id=p.id,
                score=round(score, 3),
                mention_count=n,
                avg_sentiment=round(avg_sent, 4),
                recency_score=round(rec, 4),
                authority_score=round(auth, 4),
                computed_at=now,
            )
        )
        n_scored += 1

    # ---------- combo scores ----------
    combos = db.query(CoMention).all()
    by_pair: dict[tuple[int, int], list[CoMention]] = defaultdict(list)
    for c in combos:
        by_pair[(c.chip_id, c.dip_id)].append(c)

    max_pair = max((len(v) for v in by_pair.values()), default=1)
    log_max_pair = math.log(max_pair + 1) or 1.0

    db.execute(delete(ComboScore))
    n_combos = 0
    for (chip_id, dip_id), cs in by_pair.items():
        n = len(cs)
        avg_sent = sum(c.sentiment for c in cs) / n
        rec = sum(_recency(c.posted_at, half_life, now) for c in cs) / n
        mention_norm = math.log(n + 1) / log_max_pair
        sent_norm = (avg_sent + 1) / 2
        score = (
            cw["mentions"] * mention_norm
            + cw["sentiment"] * sent_norm
            + cw["recency"] * rec
        ) * 100.0
        db.add(
            ComboScore(
                chip_id=chip_id,
                dip_id=dip_id,
                score=round(score, 3),
                count=n,
                avg_sentiment=round(avg_sent, 4),
                computed_at=now,
            )
        )
        n_combos += 1

    db.commit()
    return n_scored, n_combos
