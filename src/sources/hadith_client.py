"""Client for fetching verified Sahih Hadiths (Bukhari & Muslim) with local fallback."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Literal

import requests

from src.models import PostContent
from src.sources.quran_client import to_arabic_numerals

HADITH_CDN_BASE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions"

# Approximate verified hadith number ranges in Sahih al-Bukhari & Sahih Muslim
COLLECTION_RANGES: dict[str, tuple[int, int]] = {
    "bukhari": (1, 7563),
    "muslim": (1, 3033),
}

COLLECTION_META: dict[str, tuple[str, str]] = {
    "bukhari": ("صحيح البخاري", "Sahih al-Bukhari"),
    "muslim": ("صحيح مسلم", "Sahih Muslim"),
}


def fetch_random_hadith(
    collections: list[Literal["bukhari", "muslim"]] | None = None,
    exclude_ids: set[str] | None = None,
    max_chars_ar: int = 420,
    max_chars_en: int = 450,
    max_retries: int = 8,
    timeout: int = 15,
) -> PostContent | None:
    """Fetch a verified Sahih Hadith in Arabic and English from CDN-hosted editions."""
    active_collections = collections or ["bukhari", "muslim"]
    excluded = exclude_ids or set()

    for _ in range(max_retries):
        collection = random.choice(active_collections)
        low, high = COLLECTION_RANGES[collection]
        hadith_num = random.randint(low, high)
        content_id = f"hadith:{collection}:{hadith_num}"
        if content_id in excluded:
            continue

        ar_url = f"{HADITH_CDN_BASE}/ara-{collection}/{hadith_num}.json"
        en_url = f"{HADITH_CDN_BASE}/eng-{collection}/{hadith_num}.json"

        try:
            ar_resp = requests.get(ar_url, timeout=timeout)
            ar_resp.raise_for_status()
            en_resp = requests.get(en_url, timeout=timeout)
            en_resp.raise_for_status()

            ar_list = ar_resp.json().get("hadiths", [])
            en_list = en_resp.json().get("hadiths", [])
        except (requests.RequestException, ValueError):
            continue

        if not ar_list or not en_list:
            continue

        arabic_text = (ar_list[0].get("text") or "").strip()
        english_text = (en_list[0].get("text") or "").strip()
        if not arabic_text or not english_text:
            continue

        if len(arabic_text) > max_chars_ar or len(english_text) > max_chars_en:
            continue

        name_ar, name_en = COLLECTION_META[collection]
        return PostContent(
            id=content_id,
            content_type="hadith",
            arabic_text=arabic_text,
            english_text=english_text,
            reference_ar=f"{name_ar} - حديث رقم {to_arabic_numerals(hadith_num)}",
            reference_en=f"{name_en} {hadith_num}",
            source_url=f"https://sunnah.com/{collection}:{hadith_num}",
        )

    return None


def load_fallback_content(
    fallback_path: str | Path,
    content_type: Literal["quran", "hadith"],
    exclude_ids: set[str] | None = None,
) -> PostContent | None:
    """Load a verified fallback item from local JSON if upstream APIs are unavailable."""
    path = Path(fallback_path)
    if not path.exists():
        return None

    with open(path, "r", encoding="utf-8") as f:
        items = [PostContent(**item) for item in json.load(f)]

    excluded = exclude_ids or set()
    candidates = [
        item for item in items if item.content_type == content_type and item.id not in excluded
    ]
    if not candidates:
        # If all fallback items of this type were previously posted, allow cycling fallback
        candidates = [item for item in items if item.content_type == content_type]

    return random.choice(candidates) if candidates else None
