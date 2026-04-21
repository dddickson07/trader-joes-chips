"""Pydantic response schemas for the API."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ProductOut(BaseModel):
    id: int
    slug: str
    name: str
    type: str
    image_url: str | None = None
    tj_url: str | None = None
    description: str | None = None


class ScoreOut(BaseModel):
    score: float
    mention_count: int
    avg_sentiment: float
    recency_score: float
    authority_score: float


class RankedProduct(BaseModel):
    rank: int
    product: ProductOut
    score: ScoreOut


class MentionOut(BaseModel):
    id: int
    source: str
    source_url: str | None
    author: str | None
    posted_at: datetime | None
    snippet: str
    sentiment: float
    upvotes: int


class ProductDetail(BaseModel):
    product: ProductOut
    score: ScoreOut | None
    rank: int | None
    sample_mentions: list[MentionOut]


class ComboOut(BaseModel):
    rank: int
    chip: ProductOut
    dip: ProductOut
    score: float
    count: int
    avg_sentiment: float
    sample_snippet: str | None
    sample_url: str | None


class SearchHit(BaseModel):
    product: ProductOut
    score: float | None
    mention_count: int
