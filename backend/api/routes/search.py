from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from rapidfuzz import fuzz
from sqlalchemy.orm import Session

from backend.api.schemas import ProductOut, SearchHit
from backend.db import get_session
from backend.db.models import Product, Score

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=list[SearchHit])
def search(
    q: str = Query(..., min_length=1),
    type: str | None = Query(None, pattern="^(chip|dip)$"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
) -> list[SearchHit]:
    query = db.query(Product, Score).outerjoin(Score, Score.product_id == Product.id)
    if type:
        query = query.filter(Product.type == type)
    rows = query.all()

    qn = q.lower().strip()

    def best_score(p: Product) -> int:
        candidates = [p.name.lower(), *(a.lower() for a in (p.aliases or []))]
        return max(fuzz.partial_ratio(qn, c) for c in candidates)

    scored = [(best_score(p), p, s) for (p, s) in rows]
    scored.sort(key=lambda x: (-x[0], -(x[2].score if x[2] else 0)))
    top = [t for t in scored if t[0] >= 60][:limit]

    return [
        SearchHit(
            product=ProductOut(
                id=p.id, slug=p.slug, name=p.name, type=p.type,
                image_url=p.image_url, tj_url=p.tj_url, description=p.description,
            ),
            score=s.score if s else None,
            mention_count=s.mention_count if s else 0,
        )
        for _, p, s in top
    ]
