"""YouTube transcript scraper for TJ-focused channels.

Strategy: a curated list of video IDs (or playlists) that we know to be
chip/dip relevant. For each video we fetch the transcript via
`youtube-transcript-api` and emit it as a single RawDoc. We deliberately do
not auto-discover videos here because YouTube Data API requires keys; users
can append video IDs to `CURATED_VIDEO_IDS` over time.
"""
from __future__ import annotations

import logging

from backend.scrapers.base import RawDoc

log = logging.getLogger(__name__)

# Public videos focused on TJ chip + dip reviews. Add more freely.
CURATED_VIDEO_IDS: list[str] = [
    # Examples - replace with real IDs you find on YouTube. Format: 11-char video ID.
    # "abcdefghijk",
]


def _fetch_transcript(video_id: str) -> str | None:
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        chunks = YouTubeTranscriptApi.get_transcript(video_id, languages=["en", "en-US"])
        return " ".join(c["text"] for c in chunks if c.get("text"))
    except Exception as exc:
        log.warning("Transcript fetch failed for %s: %s", video_id, exc)
        return None


def fetch(video_ids: list[str] | None = None) -> list[RawDoc]:
    ids = video_ids if video_ids is not None else CURATED_VIDEO_IDS
    if not ids:
        log.info("YouTube: no curated video IDs configured; skipping. "
                 "Add IDs to backend/scrapers/youtube.py CURATED_VIDEO_IDS.")
        return []

    docs: list[RawDoc] = []
    for vid in ids:
        text = _fetch_transcript(vid)
        if not text:
            continue
        docs.append(
            RawDoc(
                source="youtube",
                source_id=f"yt-{vid}",
                source_url=f"https://www.youtube.com/watch?v={vid}",
                author=None,
                posted_at=None,
                text=text,
                upvotes=0,
                extra={"video_id": vid},
            )
        )
    log.info("YouTube: fetched %d transcripts", len(docs))
    return docs
