"""Shared helpers for API routes."""
from __future__ import annotations

from sqlalchemy.orm import Session

from backend.api.schemas import ProductOut, RankedProduct, ScoreOut
from backend.db.models import Product, ProductType, Score


def ranked_products_by_type(db: Session, product_type: ProductType, limit: int) -> list[RankedProduct]:
    rows = (
        db.query(Product, Score)
        .join(Score, Score.product_id == Product.id)
        .filter(Product.type == product_type.value)
        .order_by(Score.score.desc())
        .limit(limit)
        .all()
    )
    out: list[RankedProduct] = []
    for i, (p, s) in enumerate(rows, start=1):
        out.append(
            RankedProduct(
                rank=i,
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
                ),
            )
        )
    return out
