"""Client for selecting curated bilingual Adhkar and Prophetic Duas."""

from __future__ import annotations

import json
import random
from datetime import datetime
from pathlib import Path

from src.models import PostContent

DEFAULT_ADHKAR_PATH = Path("data/adhkar_curated.json")
DEFAULT_RABBANA_PATH = Path("data/rabbana_duas.json")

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
    if 11 <= hour < 16:
        return "istighfar"
    if 16 <= hour < 21:
        return "evening_adhkar"
    return "sleep_waking"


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
    (``"morning_adhkar"`` 05:00-11:00, ``"istighfar"`` 11:00-16:00,
    ``"evening_adhkar"`` 16:00-21:00, ``"sleep_waking"`` 21:00-05:00), and
    finally any unposted entry. Wraps around to the full curated list if all
    IDs have been excluded.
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

    valid_entries = [
        item for item in entries
        if isinstance(item, dict) and item.get("id")
    ]
    if not valid_entries:
        return None

    excluded = exclude_ids or set()
    unposted = [item for item in valid_entries if item["id"] not in excluded]
    if not unposted:
        unposted = valid_entries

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
        topic_tag=chosen.get("topic_tag", ""),
        series_label=chosen.get("series_label", ""),
    )


def fetch_rabbana_dua(
    exclude_ids: set[str] | None = None,
    data_path: str | Path = DEFAULT_RABBANA_PATH,
) -> PostContent | None:
    """Select a curated Quranic Rabbana or Prophetic Dua, wrapping around when exhausted."""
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

    valid_entries = [
        item for item in entries
        if isinstance(item, dict) and item.get("id")
    ]
    if not valid_entries:
        return None

    excluded = exclude_ids or set()
    unposted = [item for item in valid_entries if item["id"] not in excluded]
    candidates = unposted if unposted else valid_entries

    chosen = random.choice(candidates)
    return PostContent(
        id=chosen["id"],
        content_type="rabbana_dua",
        arabic_text=chosen["arabic_text"],
        english_text=chosen["english_text"],
        reference_ar=chosen["reference_ar"],
        reference_en=chosen["reference_en"],
        source_url=chosen.get("source_url", ""),
        tafsir_ar=chosen.get("context_ar", "") or chosen.get("tafsir_ar", ""),
        tafsir_en=chosen.get("context_en", "") or chosen.get("tafsir_en", ""),
        topic_tag=chosen.get("topic_tag", ""),
        series_label=chosen.get("series_label", ""),
    )
