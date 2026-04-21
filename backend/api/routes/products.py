from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.api.schemas import MentionOut, ProductDetail, ProductOut, ScoreOut
from backend.db import get_session
from backend.db.models import Mention, Product, Score

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/{slug}", response_model=ProductDetail)
def product_detail(
    slug: str,
    sample_limit: int = Query(8, ge=1, le=50),
    db: Session = Depends(get_session),
) -> ProductDetail:
    p: Product | None = db.query(Product).filter(Product.slug == slug).one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")

    s: Score | None = db.query(Score).filter(Score.product_id == p.id).one_or_none()

    rank: int | None = None
    if s is not None:
        # Rank within this product's type
        better = (
            db.query(Score)
            .join(Product, Product.id == Score.product_id)
            .filter(Product.type == p.type, Score.score > s.score)
            .count()
        )
        rank = better + 1

    sample_mentions = (
        db.query(Mention)
        .filter(Mention.product_id == p.id)
        .order_by(desc(Mention.sentiment), desc(Mention.upvotes))
        .limit(sample_limit)
        .all()
    )

    return ProductDetail(
        product=ProductOut(
            id=p.id, slug=p.slug, name=p.name, type=p.type,
            image_url=p.image_url, tj_url=p.tj_url, description=p.description,
        ),
        score=ScoreOut(
            score=s.score,
            mention_count=s.mention_count,
            avg_sentiment=s.avg_sentiment,
            recency_score=s.recency_score,
            authority_score=s.authority_score,
        ) if s else None,
        rank=rank,
        sample_mentions=[
            MentionOut(
                id=m.id,
                source=m.source,
                source_url=m.source_url,
                author=m.author,
                posted_at=m.posted_at,
                snippet=m.snippet,
                sentiment=m.sentiment,
                upvotes=m.upvotes,
            )
            for m in sample_mentions
        ],
    )
