"""Reddit scraper using PRAW.

Pulls submissions + top-level comments from r/traderjoes for a set of queries.
Requires REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT in .env.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from backend.config import settings
from backend.scrapers.base import RawDoc

log = logging.getLogger(__name__)

DEFAULT_SUBS = ["traderjoes"]
DEFAULT_QUERIES = [
    "chip", "chips", "tortilla chip", "potato chip",
    "dip", "salsa", "guac", "guacamole", "hummus",
    "elote", "ghost pepper",
]
DEFAULT_LIMIT_PER_QUERY = 75
DEFAULT_COMMENT_LIMIT = 50


def _ensure_credentials() -> None:
    if not (settings.reddit_client_id and settings.reddit_client_secret):
        raise RuntimeError(
            "Missing Reddit credentials. Set REDDIT_CLIENT_ID and "
            "REDDIT_CLIENT_SECRET in .env (https://www.reddit.com/prefs/apps)."
        )


def fetch(
    *,
    subs: list[str] | None = None,
    queries: list[str] | None = None,
    limit_per_query: int = DEFAULT_LIMIT_PER_QUERY,
    comment_limit: int = DEFAULT_COMMENT_LIMIT,
) -> list[RawDoc]:
    """Fetch submissions and top comments matching queries. Returns RawDocs."""
    _ensure_credentials()
    import praw  # local import so the rest of the app works without praw installed

    reddit = praw.Reddit(
        client_id=settings.reddit_client_id,
        client_secret=settings.reddit_client_secret,
        user_agent=settings.reddit_user_agent,
        check_for_async=False,
    )
    reddit.read_only = True

    subs = subs or DEFAULT_SUBS
    queries = queries or DEFAULT_QUERIES
    docs: list[RawDoc] = []
    seen: set[str] = set()

    for sub_name in subs:
        sub = reddit.subreddit(sub_name)
        for q in queries:
            log.info("Reddit search: r/%s '%s'", sub_name, q)
            try:
                results = sub.search(q, sort="relevance", time_filter="all", limit=limit_per_query)
            except Exception as exc:
                log.warning("Reddit search failed for '%s': %s", q, exc)
                continue

            for sub_post in results:
                sid = f"t3_{sub_post.id}"
                if sid in seen:
                    continue
                seen.add(sid)
                title = sub_post.title or ""
                body = getattr(sub_post, "selftext", "") or ""
                text = (title + "\n\n" + body).strip()
                docs.append(
                    RawDoc(
                        source="reddit",
                        source_id=sid,
                        source_url=f"https://reddit.com{sub_post.permalink}",
                        author=str(sub_post.author) if sub_post.author else None,
                        posted_at=datetime.fromtimestamp(sub_post.created_utc, tz=timezone.utc),
                        text=text,
                        upvotes=int(getattr(sub_post, "score", 0) or 0),
                    )
                )

                # top-level comments
                try:
                    sub_post.comment_sort = "top"
                    sub_post.comments.replace_more(limit=0)
                    for c in sub_post.comments[:comment_limit]:
                        cid = f"t1_{c.id}"
                        if cid in seen:
                            continue
                        seen.add(cid)
                        ctext = (c.body or "").strip()
                        if not ctext or ctext == "[deleted]":
                            continue
                        docs.append(
                            RawDoc(
                                source="reddit",
                                source_id=cid,
                                source_url=f"https://reddit.com{c.permalink}",
                                author=str(c.author) if c.author else None,
                                posted_at=datetime.fromtimestamp(c.created_utc, tz=timezone.utc),
                                text=ctext,
                                upvotes=int(getattr(c, "score", 0) or 0),
                            )
                        )
                except Exception as exc:
                    log.debug("Comment fetch failed for %s: %s", sid, exc)

    log.info("Reddit fetched %d docs (%d unique items)", len(docs), len(seen))
    return docs
