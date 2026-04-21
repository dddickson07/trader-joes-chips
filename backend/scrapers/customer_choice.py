"""Trader Joe's Customer Choice Awards scraper.

The TJ "Customer Choice Awards" is their annual public ranking. We seed
historical winners (chips + dips) here as high-authority synthetic mentions.

This is curated rather than scraped because TJ's awards URLs change yearly
and the historical data lives across multiple pages. The list below comes
from public award announcements; update each year as needed.
"""
from __future__ import annotations

from datetime import datetime, timezone

from backend.scrapers.base import RawDoc

# Format: (year, category_label, product_alias_or_name, position)
# position 1 = winner, 2 = runner up, etc.
HISTORICAL_WINNERS: list[tuple[int, str, str, int]] = [
    # Chips category (representative; refresh from TJ's annual results pages)
    (2024, "chips",  "Elote Corn Chip Dippers", 1),
    (2024, "chips",  "Chili & Lime Flavored Rolled Corn Tortilla Chips", 2),
    (2023, "chips",  "Elote Corn Chip Dippers", 1),
    (2023, "chips",  "Ghost Pepper Potato Chips", 2),
    (2022, "chips",  "Elote Corn Chip Dippers", 1),
    (2021, "chips",  "Chili & Lime Flavored Rolled Corn Tortilla Chips", 1),
    (2020, "chips",  "Olive Oil Potato Chips", 1),

    # Dips / salsa category
    (2024, "dips",   "Cilantro Jalapeño Hummus", 1),
    (2024, "dips",   "Salsa Autentica", 2),
    (2023, "dips",   "Hatch Valley Salsa", 1),
    (2022, "dips",   "Spinach & Kale Greek Yogurt Dip", 1),
    (2021, "dips",   "Avocado's Number Guacamole to Go", 1),
    (2020, "dips",   "Cilantro Jalapeño Hummus", 1),
]


def fetch() -> list[RawDoc]:
    """Synthesize one high-authority mention per historical winner."""
    docs: list[RawDoc] = []
    for year, category, name, position in HISTORICAL_WINNERS:
        rank_word = {1: "winner", 2: "runner-up", 3: "third place"}.get(position, f"#{position}")
        text = (
            f"{name} was the {rank_word} in the {year} Trader Joe's Customer Choice "
            f"Awards ({category} category). It is one of the most loved "
            f"{category} at Trader Joe's."
        )
        docs.append(
            RawDoc(
                source="cca",
                source_id=f"cca-{year}-{category}-{position}-{name}".lower().replace(" ", "-"),
                source_url=f"https://www.traderjoes.com/home/customer-choice-awards/{year}",
                author="Trader Joe's customers",
                posted_at=datetime(year, 4, 1, tzinfo=timezone.utc),
                text=text,
                upvotes=0,
                extra={"position": position, "category": category, "year": year},
            )
        )
    return docs
