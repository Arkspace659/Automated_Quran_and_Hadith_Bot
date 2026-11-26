"""Client for fetching verified Sahih Hadiths (Bukhari & Muslim) with local fallback."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Literal

import requests

from src.models import PostContent
from src.sources.quran_client import to_arabic_numerals

HADITH_CDN_BASE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions"

# Verified sequential `hadithnumber` ranges in fawazahmed0/hadith-api.
# Note: Sahih Muslim entries 1..344 belong to Book 0 (Introduction / Muqaddimah)
# and have no canonical `arabicnumber` on Sunnah.com, so sampling starts at 345.
COLLECTION_RANGES: dict[str, tuple[int, int]] = {
    "bukhari": (1, 7563),
    "muslim": (345, 7563),
}

COLLECTION_META: dict[str, tuple[str, str]] = {
    "bukhari": ("صحيح البخاري", "Sahih al-Bukhari"),
    "muslim": ("صحيح مسلم", "Sahih Muslim"),
}

# Patterns matching chain-only / cross-reference stubs (e.g. "This hadith has been
# narrated by Shu'ba with the same chain of transmitters") that lack standalone Matn.
_STUB_EN_RE = re.compile(
    r"(same chain of (?:transmitters|narrators|narration)"
    r"|another chain of (?:transmitters|narrators|narration)"
    r"|with the same chain"
    r"|on the same authorit"
    r"|a hadith like (?:this|one)"
    r"|like this has been narrated"
    r"|heard like this from"
    r"|above-mentioned"
    r"|narration like this"
    r"|same hadith has been"
    r"|narrated the same hadith"
    r"|narrating this\s*[.)]*$"
    r"|has been narrated by .* with the same)",
    re.IGNORECASE,
)
_STUB_AR_END_RE = re.compile(
    r"(بِهَذَا الإِسْنَادِ|بِإِسْنَادِهِ|نَحْوَهُ|بِنَحْوِهِ|مِثْلَهُ|بِمِثْلِهِ)\s*[\u200f.\s]*$"
)


def parse_sunnah_reference(arabicnumber: object) -> tuple[int, str] | None:
    """Convert hadith-api's `arabicnumber` (e.g. '1162.03' or '4523') to (base_num, sunnah_slug).

    In fawazahmed0/hadith-api, Sahih Muslim sub-narrations are encoded with a 2-digit
    decimal suffix ('.01' -> 'a', '.02' -> 'b', ..., '.26' -> 'z') matching Sunnah.com URLs
    such as https://sunnah.com/muslim:1162c.
    """
    if arabicnumber is None or isinstance(arabicnumber, bool):
        return None

    raw = str(arabicnumber).strip()
    if not raw:
        return None

    if re.fullmatch(r"\d+", raw):
        base = int(raw)
        return (base, str(base)) if base > 0 else None

    match = re.fullmatch(r"(\d+)\.(\d+)", raw)
    if not match:
        return None

    base = int(match.group(1))
    suffix_num = int(match.group(2))
    if base <= 0 or not (1 <= suffix_num <= 26):
        return None

    letter = chr(ord("a") + suffix_num - 1)
    return base, f"{base}{letter}"


def _is_chain_stub(arabic_text: str, english_text: str) -> bool:
    """Return True if the entry is an isnad-only cross-reference without standalone text."""
    return bool(_STUB_EN_RE.search(english_text) or _STUB_AR_END_RE.search(arabic_text))


def _format_references(
    collection: str,
    base_num: int,
    sunnah_slug: str,
    reference: dict | None,
) -> tuple[str, str]:
    """Build matched Arabic and English citations from the canonical Sunnah.com number."""
    name_ar, name_en = COLLECTION_META[collection]
    ref_en = f"{name_en} {sunnah_slug}"

    if sunnah_slug == str(base_num):
        ref_ar = f"{name_ar} - حديث رقم {to_arabic_numerals(base_num)}"
    elif isinstance(reference, dict) and reference.get("book") and reference.get("hadith"):
        book_num = int(reference["book"])
        book_hadith = int(reference["hadith"])
        ref_ar = (
            f"{name_ar} - حديث رقم {to_arabic_numerals(base_num)} "
            f"(كتاب {to_arabic_numerals(book_num)}، حديث {to_arabic_numerals(book_hadith)})"
        )
    else:
        ref_ar = f"{name_ar} - حديث رقم {to_arabic_numerals(base_num)}"

    return ref_ar, ref_en


def fetch_random_hadith(
    collections: list[Literal["bukhari", "muslim"]] | None = None,
    exclude_ids: set[str] | None = None,
    max_chars_ar: int = 420,
    max_chars_en: int = 450,
    max_retries: int = 15,
    timeout: int = 15,
) -> PostContent | None:
    """Fetch a verified Sahih Hadith in Arabic and English with exact Sunnah.com alignment."""
    active_collections = collections or ["bukhari", "muslim"]
    excluded = exclude_ids or set()

    for _ in range(max_retries):
        collection = random.choice(active_collections)
        low, high = COLLECTION_RANGES[collection]
        hadith_num = random.randint(low, high)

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

        ar_entry = ar_list[0]
        en_entry = en_list[0]

        # Cross-check Arabic & English entries match the exact same hadith
        if ar_entry.get("hadithnumber") != hadith_num or en_entry.get("hadithnumber") != hadith_num:
            continue

        ar_arabic_num = ar_entry.get("arabicnumber")
        en_arabic_num = en_entry.get("arabicnumber")
        if ar_arabic_num is None or str(ar_arabic_num) != str(en_arabic_num):
            continue

        ar_ref = ar_entry.get("reference")
        en_ref = en_entry.get("reference")
        if ar_ref != en_ref:
            continue

        parsed = parse_sunnah_reference(ar_arabic_num)
        if parsed is None:
            continue
        base_num, sunnah_slug = parsed

        content_id = f"hadith:{collection}:{sunnah_slug}"
        if content_id in excluded or f"hadith:{collection}:{hadith_num}" in excluded:
            continue

        arabic_text = (ar_entry.get("text") or "").strip()
        english_text = (en_entry.get("text") or "").strip()
        if not arabic_text or not english_text:
            continue

        if _is_chain_stub(arabic_text, english_text):
            continue

        if len(arabic_text) > max_chars_ar or len(english_text) > max_chars_en:
            continue

        ref_ar, ref_en = _format_references(collection, base_num, sunnah_slug, ar_ref)
        return PostContent(
            id=content_id,
            content_type="hadith",
            arabic_text=arabic_text,
            english_text=english_text,
            reference_ar=ref_ar,
            reference_en=ref_en,
            source_url=f"https://sunnah.com/{collection}:{sunnah_slug}",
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
