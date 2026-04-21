"""SQLAlchemy ORM models."""
from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.session import Base


class ProductType(str, Enum):
    CHIP = "chip"
    DIP = "dip"


class SourceType(str, Enum):
    REDDIT = "reddit"
    BLOG = "blog"
    YOUTUBE = "youtube"
    CCA = "cca"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(256))
    type: Mapped[str] = mapped_column(String(16), index=True)
    aliases: Mapped[list[str]] = mapped_column(JSON, default=list)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    tj_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    mentions: Mapped[list["Mention"]] = relationship(back_populates="product", cascade="all, delete-orphan")
    score: Mapped["Score | None"] = relationship(back_populates="product", uselist=False, cascade="all, delete-orphan")


class Mention(Base):
    __tablename__ = "mentions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    source: Mapped[str] = mapped_column(String(16), index=True)
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    source_id: Mapped[str | None] = mapped_column(String(128), index=True, nullable=True)
    author: Mapped[str | None] = mapped_column(String(128), nullable=True)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    snippet: Mapped[str] = mapped_column(Text)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    sentiment: Mapped[float] = mapped_column(Float, default=0.0)
    upvotes: Mapped[int] = mapped_column(Integer, default=0)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    product: Mapped[Product] = relationship(back_populates="mentions")

    __table_args__ = (
        UniqueConstraint("product_id", "source", "source_id", name="uq_mention_source"),
    )


class CoMention(Base):
    __tablename__ = "co_mentions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chip_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    dip_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    source: Mapped[str] = mapped_column(String(16))
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    snippet: Mapped[str] = mapped_column(Text)
    sentiment: Mapped[float] = mapped_column(Float, default=0.0)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0)


class Score(Base):
    __tablename__ = "scores"

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    mention_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_sentiment: Mapped[float] = mapped_column(Float, default=0.0)
    recency_score: Mapped[float] = mapped_column(Float, default=0.0)
    authority_score: Mapped[float] = mapped_column(Float, default=0.0)
    computed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    product: Mapped[Product] = relationship(back_populates="score")


class ComboScore(Base):
    __tablename__ = "combo_scores"

    chip_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    dip_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    count: Mapped[int] = mapped_column(Integer, default=0)
    avg_sentiment: Mapped[float] = mapped_column(Float, default=0.0)
    computed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
