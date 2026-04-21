"""Seed the products table from data/products_seed.json."""
from __future__ import annotations

import json

from sqlalchemy.orm import Session

from backend.config import settings
from backend.db.models import Product
from backend.db.session import Base, SessionLocal, engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def seed_products(db: Session | None = None) -> int:
    """Insert/update products from the seed file. Returns count touched."""
    own_session = db is None
    if own_session:
        db = SessionLocal()

    seed_path = settings.products_seed_path
    if not seed_path.exists():
        raise FileNotFoundError(f"Missing seed file: {seed_path}")

    with seed_path.open() as f:
        items = json.load(f)

    touched = 0
    for item in items:
        slug = item["slug"]
        existing = db.query(Product).filter(Product.slug == slug).one_or_none()
        if existing is None:
            db.add(
                Product(
                    slug=slug,
                    name=item["name"],
                    type=item["type"],
                    aliases=item.get("aliases", []),
                    image_url=item.get("image_url"),
                    tj_url=item.get("tj_url"),
                    description=item.get("description"),
                )
            )
        else:
            existing.name = item["name"]
            existing.type = item["type"]
            existing.aliases = item.get("aliases", existing.aliases)
            existing.image_url = item.get("image_url", existing.image_url)
            existing.tj_url = item.get("tj_url", existing.tj_url)
            existing.description = item.get("description", existing.description)
        touched += 1

    db.commit()
    if own_session:
        db.close()
    return touched
