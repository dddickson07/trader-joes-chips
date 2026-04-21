"""Extract chip + dip co-mentions from text.

For each sentence that mentions both at least one chip and one dip product,
emit a CoMention candidate (chip_id, dip_id, sentence sentiment, snippet).

We use a tiny regex-based sentence splitter to keep spaCy optional.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from backend.pipeline.normalize import Match, _Index, find_matches
from backend.pipeline.sentiment import score_text

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


@dataclass
class ComboHit:
    chip_id: int
    dip_id: int
    snippet: str
    sentiment: float


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT_SPLIT.split(text or "") if s.strip()]


def extract_combos(text: str, index: _Index) -> list[ComboHit]:
    """For each sentence with at least 1 chip + 1 dip, yield ComboHits.

    Cartesian product within a sentence is acceptable here (typically 1x1).
    """
    hits: list[ComboHit] = []
    for sent in split_sentences(text):
        matches: list[Match] = find_matches(sent, index)
        chips = [m for m in matches if m.product_type == "chip"]
        dips = [m for m in matches if m.product_type == "dip"]
        if not chips or not dips:
            continue
        sent_sentiment = score_text(sent)
        snippet = sent if len(sent) <= 280 else sent[:277] + "..."
        for c in chips:
            for d in dips:
                hits.append(
                    ComboHit(
                        chip_id=c.product_id,
                        dip_id=d.product_id,
                        snippet=snippet,
                        sentiment=sent_sentiment,
                    )
                )
    return hits
