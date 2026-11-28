"""Client for selecting curated bilingual Adhkar and Prophetic Duas."""

from __future__ import annotations

import json
import random
from datetime import datetime
from pathlib import Path

from src.models import PostContent

DEFAULT_ADHKAR_PATH = Path("data/adhkar_curated.json")

_CATEGORY_ALIASES: dict[str, str | tuple[str, ...]] = {
    "eid_fitr": "eid",
    "eid_adha": "eid",
    "eid_al_fitr": "eid",
    "eid_al_adha": "eid",
    "fasting_day": ("white_days", "prophetic_dua"),
}


def _preferred_category_for_time(now: datetime) -> str:
    """Return the preferred Adhkar category for the given local time."""
    hour = now.hour
    if 5 <= hour < 11:
        return "morning_adhkar"
    if 16 <= hour < 21:
        return "evening_adhkar"
    return "prophetic_dua"


def fetch_curated_dua(
    exclude_ids: set[str] | None = None,
    category: str | None = None,
    now: datetime | None = None,
    data_path: str | Path = DEFAULT_ADHKAR_PATH,
) -> PostContent | None:
    """Select an unposted curated Dua/Dhikr with occasion and time-of-day awareness.

    When ``category`` is provided, prefers unposted items matching that category
    (mapping ``"eid_fitr"``/``"eid_adha"`` -> ``"eid"`` and ``"fasting_day"``
    -> ``"white_days"``/``"prophetic_dua"``) before falling back to time-of-day
    (``"morning_adhkar"`` 05:00-11:00, ``"evening_adhkar"`` 16:00-21:00, or
    ``"prophetic_dua"`` otherwise), and finally any unposted entry.
    """
    path = Path(data_path)
    if not path.exists():
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            entries = json.load(f)
    except (OSError, json.JSONDecodeError):
        return None

    if not isinstance(entries, list):
        return None

    excluded = exclude_ids or set()
    unposted = [
        item for item in entries
        if isinstance(item, dict) and item.get("id") and item["id"] not in excluded
    ]
    if not unposted:
        return None

    candidates: list[dict] = []
    if category is not None:
        mapped = _CATEGORY_ALIASES.get(category, category)
        target_categories = mapped if isinstance(mapped, tuple) else (mapped,)
        candidates = [item for item in unposted if item.get("category") in target_categories]

    if not candidates:
        current_time = now if now is not None else datetime.now()
        preferred = _preferred_category_for_time(current_time)
        candidates = [item for item in unposted if item.get("category") == preferred]
        if not candidates:
            candidates = unposted

    chosen = random.choice(candidates)
    return PostContent(
        id=chosen["id"],
        content_type="dua",
        arabic_text=chosen["arabic_text"],
        english_text=chosen["english_text"],
        reference_ar=chosen["reference_ar"],
        reference_en=chosen["reference_en"],
        source_url=chosen.get("source_url", ""),
        occasion_tag=chosen.get("occasion_tag", ""),
    )
