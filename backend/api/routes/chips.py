from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.api.routes._helpers import ranked_products_by_type
from backend.api.schemas import RankedProduct
from backend.db import get_session
from backend.db.models import ProductType

router = APIRouter(prefix="/chips", tags=["chips"])


@router.get("", response_model=list[RankedProduct])
def list_chips(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_session),
) -> list[RankedProduct]:
    return ranked_products_by_type(db, ProductType.CHIP, limit)
