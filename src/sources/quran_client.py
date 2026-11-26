"""Client for fetching verified Quranic verses from AlQuran Cloud API."""

from __future__ import annotations

import random
import requests

from src.models import PostContent

TOTAL_QURAN_AYAHS = 6236
ALQURAN_API_URL = "https://api.alquran.cloud/v1/ayah/{ayah_num}/editions/quran-uthmani,en.sahih"

_ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def to_arabic_numerals(number: int) -> str:
    """Convert Western digits to Eastern Arabic-Indic numerals."""
    return str(number).translate(_ARABIC_DIGITS)


def fetch_random_ayah(
    exclude_ids: set[str] | None = None,
    max_chars_ar: int = 420,
    max_chars_en: int = 450,
    max_retries: int = 15,
    timeout: int = 15,
) -> PostContent | None:
    """Fetch a verified unposted Ayah (Uthmani Arabic + Sahih International English)."""
    excluded = exclude_ids or set()

    for _ in range(max_retries):
        ayah_num = random.randint(1, TOTAL_QURAN_AYAHS)
        url = ALQURAN_API_URL.format(ayah_num=ayah_num)
        try:
            resp = requests.get(url, timeout=timeout)
            resp.raise_for_status()
            payload = resp.json()
        except requests.RequestException:
            continue

        editions = payload.get("data")
        if not isinstance(editions, list) or len(editions) < 2:
            continue

        ar_data, en_data = editions[0], editions[1]
        ar_surah = ar_data.get("surah", {})
        en_surah = en_data.get("surah", {})
        surah_num = ar_surah.get("number")
        ayah_in_surah = ar_data.get("numberInSurah")
        if not surah_num or not ayah_in_surah:
            continue

        if (
            en_surah.get("number") != surah_num
            or en_data.get("numberInSurah") != ayah_in_surah
        ):
            continue

        content_id = f"quran:{surah_num}:{ayah_in_surah}"
        if content_id in excluded:
            continue

        arabic_text = (ar_data.get("text") or "").strip()
        english_text = (en_data.get("text") or "").strip()
        if not arabic_text or not english_text:
            continue

        if len(arabic_text) > max_chars_ar or len(english_text) > max_chars_en:
            continue

        surah_name_ar = ar_surah.get("name", f"سورة {surah_num}")
        surah_name_en = ar_surah.get("englishName", f"Surah {surah_num}")

        return PostContent(
            id=content_id,
            content_type="quran",
            arabic_text=arabic_text,
            english_text=english_text,
            reference_ar=f"{surah_name_ar} - آية {to_arabic_numerals(ayah_in_surah)}",
            reference_en=f"Surah {surah_name_en} ({surah_num}:{ayah_in_surah})",
            source_url=f"https://quran.com/{surah_num}/{ayah_in_surah}?translations=20",
        )

    return None
