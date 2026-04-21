"""Sentiment analysis. VADER backend; swappable interface for future upgrades."""
from __future__ import annotations

from functools import lru_cache
from typing import Protocol


class SentimentAnalyzer(Protocol):
    def score(self, text: str) -> float:
        """Return sentiment in [-1, 1]."""


class VaderAnalyzer:
    def __init__(self) -> None:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

        self._sia = SentimentIntensityAnalyzer()

    def score(self, text: str) -> float:
        if not text:
            return 0.0
        return float(self._sia.polarity_scores(text)["compound"])


@lru_cache(maxsize=1)
def get_analyzer() -> SentimentAnalyzer:
    return VaderAnalyzer()


def score_text(text: str) -> float:
    return get_analyzer().score(text)
