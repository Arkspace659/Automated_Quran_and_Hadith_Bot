"""Client for fetching verified Quranic verses from AlQuran Cloud API."""

from __future__ import annotations

import html
import random
import re
import requests

from src.models import PostContent

TOTAL_QURAN_AYAHS = 6236
ALQURAN_API_URL = "https://api.alquran.cloud/v1/ayah/{ayah_ref}/editions/{editions}"
QURAN_COM_TAFSIR_URL = "https://api.quran.com/api/v4/tafsirs/169/by_ayah/{surah}:{ayah}"
MAX_TAFSIR_EN_CHARS = 550

_HTTP_SESSION = requests.Session()
_ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def to_arabic_numerals(number: int) -> str:
    """Convert Western digits to Eastern Arabic-Indic numerals."""
    return str(number).translate(_ARABIC_DIGITS)


def _build_editions_param(
    translation_edition: str,
    include_audio: bool,
    reciter: str = "ar.minshawi",
    include_tafsir: bool = True,
) -> str:
    """Build the AlQuran Cloud editions path segment."""
    editions = ["quran-uthmani", translation_edition]
    if include_audio:
        editions.append(reciter)
    if include_tafsir:
        editions.append("ar.muyassar")
    return ",".join(editions)


def _clean_tafsir_html(raw_html: str, max_chars: int = MAX_TAFSIR_EN_CHARS) -> str:
    """Strip HTML tags, normalize whitespace, and truncate cleanly at word boundary."""
    text = re.sub(r"<[^>]+>", " ", raw_html)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars].rsplit(" ", 1)[0].rstrip(" ,;:")
    return f"{truncated or text[:max_chars]}..."


def fetch_tafsir_en(surah: int, ayah: int, timeout: int = 10) -> str:
    """Fetch English Tafsir Ibn Kathir from Quran.com v4 API; return '' on any error."""
    url = QURAN_COM_TAFSIR_URL.format(surah=surah, ayah=ayah)
    try:
        resp = _HTTP_SESSION.get(url, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
        raw_text = (payload.get("tafsir") or {}).get("text") or ""
        return _clean_tafsir_html(raw_text) if raw_text else ""
    except Exception:
        return ""


def _parse_ayah_payload(
    payload: dict,
    excluded: set[str] | None = None,
    max_chars_ar: int | None = None,
    max_chars_en: int | None = None,
    reciter: str = "ar.minshawi",
) -> PostContent | None:
    """Validate and convert an AlQuran Cloud multi-edition payload into PostContent."""
    editions = payload.get("data")
    if not isinstance(editions, list) or len(editions) < 2:
        return None

    ar_data, en_data = editions[0], editions[1]
    ar_surah = ar_data.get("surah", {})
    en_surah = en_data.get("surah", {})
    surah_num = ar_surah.get("number")
    ayah_in_surah = ar_data.get("numberInSurah")
    if not surah_num or not ayah_in_surah:
        return None

    if (
        en_surah.get("number") != surah_num
        or en_data.get("numberInSurah") != ayah_in_surah
    ):
        return None

    content_id = f"quran:{surah_num}:{ayah_in_surah}"
    if excluded and content_id in excluded:
        return None

    arabic_text = (ar_data.get("text") or "").strip()
    english_text = (en_data.get("text") or "").strip()
    if not arabic_text or not english_text:
        return None

    if max_chars_ar is not None and len(arabic_text) > max_chars_ar:
        return None
    if max_chars_en is not None and len(english_text) > max_chars_en:
        return None

    audio_url = ""
    tafsir_ar = ""
    for ed in editions[2:]:
        if not isinstance(ed, dict):
            continue
        edition_id = (ed.get("edition") or {}).get("identifier", "")
        if edition_id == "ar.muyassar":
            tafsir_ar = (ed.get("text") or "").strip()
        elif ed.get("audio"):
            audio_url = (ed.get("audio") or "").strip()
        elif not edition_id and not ed.get("audio") and ed.get("text"):
            tafsir_ar = (ed.get("text") or "").strip()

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
        audio_url=audio_url,
        tafsir_ar=tafsir_ar,
    )


def fetch_random_ayah(
    exclude_ids: set[str] | None = None,
    max_chars_ar: int = 420,
    max_chars_en: int = 450,
    max_retries: int = 15,
    timeout: int = 15,
    translation_edition: str = "en.sahih",
    include_audio: bool = True,
    reciter: str = "ar.minshawi",
    include_tafsir: bool = True,
) -> PostContent | None:
    """Fetch a verified unposted Ayah (Uthmani Arabic + translation + optional audio/tafsir)."""
    excluded = exclude_ids or set()
    editions_param = _build_editions_param(
        translation_edition, include_audio, reciter=reciter, include_tafsir=include_tafsir
    )

    for _ in range(max_retries):
        ayah_num = random.randint(1, TOTAL_QURAN_AYAHS)
        url = ALQURAN_API_URL.format(ayah_ref=ayah_num, editions=editions_param)
        try:
            resp = _HTTP_SESSION.get(url, timeout=timeout)
            resp.raise_for_status()
            payload = resp.json()
        except requests.RequestException:
            continue

        post = _parse_ayah_payload(
            payload,
            excluded=excluded,
            max_chars_ar=max_chars_ar,
            max_chars_en=max_chars_en,
            reciter=reciter,
        )
        if post is not None:
            if include_tafsir:
                _, surah_str, ayah_str = post.id.split(":")
                post.tafsir_en = fetch_tafsir_en(int(surah_str), int(ayah_str), timeout=timeout)
            return post

    return None


def fetch_specific_ayah(
    surah: int,
    ayah: int,
    translation_edition: str = "en.sahih",
    include_audio: bool = True,
    timeout: int = 15,
    reciter: str = "ar.minshawi",
    include_tafsir: bool = True,
) -> PostContent | None:
    """Fetch a specific Ayah by (surah, ayah) for calendar-scheduled verses."""
    editions_param = _build_editions_param(
        translation_edition, include_audio, reciter=reciter, include_tafsir=include_tafsir
    )
    url = ALQURAN_API_URL.format(ayah_ref=f"{surah}:{ayah}", editions=editions_param)
    try:
        resp = _HTTP_SESSION.get(url, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
    except requests.RequestException:
        return None

    post = _parse_ayah_payload(payload, reciter=reciter)
    if post is not None and include_tafsir:
        post.tafsir_en = fetch_tafsir_en(surah, ayah, timeout=timeout)
    return post
