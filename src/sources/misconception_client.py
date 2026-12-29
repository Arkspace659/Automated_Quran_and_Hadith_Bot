"""Client for selecting curated bilingual Q&A entries clarifying misconceptions about Islam."""

from __future__ import annotations

import json
import random
from pathlib import Path

from src.models import PostContent

DEFAULT_MISCONCEPTIONS_PATH = Path("data/misconceptions_curated.json")


def fetch_curated_misconception(
    exclude_ids: set[str] | None = None,
    path: str | Path = DEFAULT_MISCONCEPTIONS_PATH,
) -> PostContent | None:
    """Select a curated misconception Q&A entry, avoiding recently posted IDs.

    Filters out entries whose ``id`` is in ``exclude_ids``; if all entries have
    been excluded, wraps around and selects from the full curated list.
    """
    file_path = Path(path)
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

    chosen = random.choice(candidates)
    return PostContent(
        id=chosen["id"],
        content_type="misconception",
        question_ar=chosen.get("question_ar", ""),
        question_en=chosen.get("question_en", ""),
        arabic_text=chosen["arabic_text"],
        english_text=chosen["english_text"],
        reference_ar=chosen["reference_ar"],
        reference_en=chosen["reference_en"],
        source_url=chosen.get("source_url", ""),
        tafsir_ar=chosen.get("tafsir_ar", ""),
        tafsir_en=chosen.get("tafsir_en", ""),
        tafsir_source_ar=chosen.get("tafsir_source_ar", ""),
        tafsir_source_en=chosen.get("tafsir_source_en", ""),
    )
