"""Blog scrapers for Trader Joe's review sites.

Each blog gets a small subclass of `BlogScraper`. We start with two:
- Club Trader Joe's (clubtraderjoes.com)
- Trader Joe's Reviews aggregator pattern via Google site search (fallback)

These are designed to be small (~50 lines) and easy to fix when HTML changes.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from backend.scrapers.base import RawDoc

log = logging.getLogger(__name__)
USER_AGENT = "Mozilla/5.0 (compatible; tj-ranker/0.1; +https://example.com)"
TIMEOUT = 15.0


class BlogScraper:
    name: str = ""
    base_url: str = ""
    listing_paths: list[str] = []

    def fetch(self) -> list[RawDoc]:  # pragma: no cover - subclass overrides
        raise NotImplementedError

    def _get(self, url: str) -> str | None:
        try:
            with httpx.Client(timeout=TIMEOUT, headers={"User-Agent": USER_AGENT}, follow_redirects=True) as c:
                r = c.get(url)
                r.raise_for_status()
                return r.text
        except Exception as exc:
            log.warning("[%s] GET failed %s: %s", self.name, url, exc)
            return None


class ClubTraderJoes(BlogScraper):
    """Scrape clubtraderjoes.com category pages for chip + dip reviews.

    Strategy: walk a couple of category listing pages, collect post links,
    fetch each post, extract title + body text + publish date.
    """

    name = "clubtraderjoes"
    base_url = "https://clubtraderjoes.com"
    listing_paths = [
        "/category/chips/",
        "/category/dips/",
        "/category/salsa/",
        "/category/hummus/",
    ]

    def _post_links(self, listing_html: str) -> list[str]:
        soup = BeautifulSoup(listing_html, "lxml")
        links: list[str] = []
        for h in soup.select("h2 a, h3 a, .entry-title a, article a[rel='bookmark']"):
            href = h.get("href")
            if href and "/20" in href:
                links.append(urljoin(self.base_url, href))
        seen: set[str] = set()
        out = []
        for l in links:
            if l in seen:
                continue
            seen.add(l)
            out.append(l)
        return out

    def _parse_post(self, url: str, html: str) -> RawDoc | None:
        soup = BeautifulSoup(html, "lxml")
        title_el = soup.select_one("h1.entry-title, h1, title")
        body_el = soup.select_one("div.entry-content, article, main")
        if not title_el or not body_el:
            return None
        title = title_el.get_text(" ", strip=True)
        body = body_el.get_text("\n", strip=True)
        text = f"{title}\n\n{body}".strip()

        dt: datetime | None = None
        time_el = soup.select_one("time[datetime]")
        if time_el and time_el.get("datetime"):
            try:
                dt = datetime.fromisoformat(time_el["datetime"].replace("Z", "+00:00"))
            except Exception:
                dt = None

        return RawDoc(
            source="blog",
            source_id=url,
            source_url=url,
            author="clubtraderjoes",
            posted_at=dt,
            text=text,
            upvotes=0,
            extra={"blog": self.name},
        )

    def fetch(self) -> list[RawDoc]:
        docs: list[RawDoc] = []
        for path in self.listing_paths:
            url = urljoin(self.base_url, path)
            html = self._get(url)
            if not html:
                continue
            for post_url in self._post_links(html):
                post_html = self._get(post_url)
                if not post_html:
                    continue
                doc = self._parse_post(post_url, post_html)
                if doc:
                    docs.append(doc)
        log.info("[%s] %d posts", self.name, len(docs))
        return docs


class GenericRssBlog(BlogScraper):
    """Generic RSS-based fallback scraper for any TJ-focused blog with a feed."""

    def __init__(self, name: str, feed_url: str) -> None:
        self.name = name
        self.feed_url = feed_url

    def fetch(self) -> list[RawDoc]:
        html = self._get(self.feed_url)
        if not html:
            return []
        soup = BeautifulSoup(html, "xml")
        docs: list[RawDoc] = []
        for item in soup.find_all(["item", "entry"]):
            link_el = item.find("link")
            link = (link_el.get("href") if link_el and link_el.get("href") else (link_el.text if link_el else None))
            title = (item.find("title").text if item.find("title") else "") or ""
            desc = (item.find("description") or item.find("summary") or item.find("content"))
            body = desc.text if desc else ""
            text = f"{title}\n\n{BeautifulSoup(body, 'lxml').get_text(' ', strip=True)}"

            pub = item.find("pubDate") or item.find("published") or item.find("updated")
            dt: datetime | None = None
            if pub and pub.text:
                for fmt in ("%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ"):
                    try:
                        dt = datetime.strptime(pub.text.strip(), fmt)
                        if dt.tzinfo is None:
                            dt = dt.replace(tzinfo=timezone.utc)
                        break
                    except Exception:
                        continue

            if not link:
                continue
            docs.append(
                RawDoc(
                    source="blog",
                    source_id=link,
                    source_url=link,
                    author=self.name,
                    posted_at=dt,
                    text=text,
                    extra={"blog": self.name},
                )
            )
        log.info("[%s] %d items from RSS", self.name, len(docs))
        return docs


def all_scrapers() -> list[BlogScraper]:
    return [
        ClubTraderJoes(),
        # Add more here as you find good RSS feeds, e.g.:
        # GenericRssBlog("becomingbetty", "https://becomingbetty.com/feed/"),
    ]


def fetch() -> list[RawDoc]:
    docs: list[RawDoc] = []
    for s in all_scrapers():
        try:
            docs.extend(s.fetch())
        except Exception as exc:
            log.warning("Scraper %s failed: %s", s.name, exc)
    return docs
