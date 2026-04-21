from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session, aliased

from backend.api.schemas import ComboOut, ProductOut
from backend.db import get_session
from backend.db.models import CoMention, ComboScore, Product

router = APIRouter(prefix="/combos", tags=["combos"])


@router.get("", response_model=list[ComboOut])
def list_combos(
    limit: int = Query(50, ge=1, le=200),
    chip: str | None = Query(None, description="filter by chip slug"),
    dip: str | None = Query(None, description="filter by dip slug"),
    min_count: int = Query(1, ge=1),
    db: Session = Depends(get_session),
) -> list[ComboOut]:
    Chip = aliased(Product)
    Dip = aliased(Product)
    q = (
        db.query(ComboScore, Chip, Dip)
        .join(Chip, Chip.id == ComboScore.chip_id)
        .join(Dip, Dip.id == ComboScore.dip_id)
        .filter(ComboScore.count >= min_count)
    )
    if chip:
        q = q.filter(Chip.slug == chip)
    if dip:
        q = q.filter(Dip.slug == dip)
    rows = q.order_by(desc(ComboScore.score)).limit(limit).all()

    out: list[ComboOut] = []
    for i, (cs, c, d) in enumerate(rows, start=1):
        # Find a representative snippet (highest sentiment co-mention)
        sample = (
            db.query(CoMention)
            .filter(CoMention.chip_id == cs.chip_id, CoMention.dip_id == cs.dip_id)
            .order_by(desc(CoMention.sentiment))
            .first()
        )
        out.append(
            ComboOut(
                rank=i,
                chip=ProductOut(
                    id=c.id, slug=c.slug, name=c.name, type=c.type,
                    image_url=c.image_url, tj_url=c.tj_url, description=c.description,
                ),
                dip=ProductOut(
                    id=d.id, slug=d.slug, name=d.name, type=d.type,
                    image_url=d.image_url, tj_url=d.tj_url, description=d.description,
                ),
                score=cs.score,
                count=cs.count,
                avg_sentiment=cs.avg_sentiment,
                sample_snippet=sample.snippet if sample else None,
                sample_url=sample.source_url if sample else None,
            )
        )
    return out
