"""Client for selecting curated bilingual Seerah & Companions stories."""

from __future__ import annotations

import json
import random
from pathlib import Path

from src.models import PostContent

DEFAULT_SEERAH_PATH = Path("data/seerah_curated.json")

_OCCASION_TOPIC_BOOSTS: dict[str, set[str]] = {
    "jumuah": {"mercy", "brotherhood", "charity", "sincerity", "trustworthiness", "forgiveness"},
    "ramadan": {"charity", "sincerity", "forgiveness", "patience", "steadfastness"},
    "laylatul_qadr": {"sincerity", "forgiveness", "revelation", "patience"},
    "arafah": {"forgiveness", "mercy", "brotherhood", "equality"},
    "eid_fitr": {"charity", "mercy", "brotherhood", "gratitude"},
    "eid_adha": {"sacrifice", "trust", "patience", "obedience"},
}


def _score_seerah_candidate(item: dict, occasion_tag: str = "") -> float:
    """Compute a sampling weight favoring strong hooks, verified Sunnah.com refs, and occasion fit."""
    weight = 1.0
    if (item.get("hook_ar") or "").strip() and (item.get("hook_en") or "").strip():
        weight += 2.0
    elif (item.get("hook_ar") or "").strip() or (item.get("hook_en") or "").strip():
        weight += 1.0

    source_url = (item.get("source_url") or "").lower()
    if "sunnah.com" in source_url:
        weight += 1.5

    topic = (item.get("topic_tag") or "").strip().lower()
    if occasion_tag and topic:
        occ = occasion_tag.strip().lower()
        if topic == occ or topic in _OCCASION_TOPIC_BOOSTS.get(occ, set()):
            weight += 2.5

    return weight


def fetch_curated_seerah(
    exclude_ids: set[str] | None = None,
    data_path: str | Path = DEFAULT_SEERAH_PATH,
    recent_topics: list[str] | None = None,
    occasion_tag: str = "",
) -> PostContent | None:
    """Select a curated Seerah & Companions entry with topic cooldown and weighted sampling."""
    file_path = Path(data_path)
    if not file_path.exists():
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as f:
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

    if recent_topics:
        cooldown = {t for t in recent_topics[-3:] if t}
        if cooldown:
            cooled = [item for item in candidates if item.get("topic_tag", "") not in cooldown]
            if cooled:
                candidates = cooled

    weights = [_score_seerah_candidate(item, occasion_tag=occasion_tag) for item in candidates]
    chosen = random.choices(candidates, weights=weights, k=1)[0]
    return PostContent(
        id=chosen["id"],
        content_type="seerah",
        question_ar=chosen.get("title_ar", ""),
        question_en=chosen.get("title_en", ""),
        hook_ar=chosen.get("hook_ar", ""),
        hook_en=chosen.get("hook_en", ""),
        arabic_text=chosen["arabic_text"],
        english_text=chosen["english_text"],
        reference_ar=chosen["reference_ar"],
        reference_en=chosen["reference_en"],
        source_url=chosen.get("source_url", ""),
        tafsir_ar=chosen.get("lesson_ar", ""),
        tafsir_en=chosen.get("lesson_en", ""),
        topic_tag=chosen.get("topic_tag", ""),
        series_label=chosen.get("series_label", ""),
    )
