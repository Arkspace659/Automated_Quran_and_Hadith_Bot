"""Fail-open state reconciliation from live Facebook Page posts and captions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from src.facebook_client import (
    DEFAULT_GRAPH_API_VERSION,
    _CAPTION_META,
    _POST_FORMAT_RANK,
    _parse_iso_datetime,
    _safe_error_summary,
    fetch_recent_posts,
)
from src.sources.calendar_scheduler import _get_timezone
from src.state import ContentTypeLiteral, PostFormatLiteral, PublishState, record_publication

DEFAULT_DATA_DIR = Path("data")

_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_ZERO_WIDTH_RE = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]")
_ALEF_VARIANTS_RE = re.compile(r"[أإآٱ]")
_NON_WORD_AR_RE = re.compile(r"[^\w\u0621-\u064A]+")
_NON_WORD_EN_RE = re.compile(r"[^\w]+")

_QURAN_URL_RE = re.compile(r"https?://(?:www\.)?quran\.com/(\d+)/(\d+)", re.IGNORECASE)
_QURAN_REF_RE = re.compile(r"\((\d+)\s*:\s*(\d+)\)")
_SUNNAH_URL_RE = re.compile(
    r"https?://(?:www\.)?sunnah\.com/([a-z0-9_]+):([a-z0-9_]+)",
    re.IGNORECASE,
)
_ANY_URL_RE = re.compile(r"https?://\S+")
_GREGORIAN_DATE_RE = re.compile(r"\b(\d{1,2}\s+[A-Za-z]+\s+\d{4})\b")

_FOOTER_PREFIXES = (
    "📌",
    "📚",
    "🔗",
    "📜 التفسير",
    "📜 تفسير",
    "📖 Tafsir",
    "#",
)

_HEADER_ORDER: tuple[tuple[ContentTypeLiteral, str], ...] = tuple(
    (ctype, meta[0])  # type: ignore[misc]
    for ctype, meta in _CAPTION_META.items()
)


@dataclass(frozen=True)
class _LookupEntry:
    id: str
    content_type: ContentTypeLiteral
    norm_url: str
    norm_url_no_query: str
    norm_ar: str
    norm_en: str
    topic_tag: str


@dataclass(frozen=True)
class _LookupIndex:
    entries_by_type: dict[str, tuple[_LookupEntry, ...]]
    by_url: dict[tuple[str, str], tuple[_LookupEntry, ...]]
    by_url_no_query: dict[tuple[str, str], tuple[_LookupEntry, ...]]
    by_ar: dict[tuple[str, str], tuple[_LookupEntry, ...]]
    by_en: dict[tuple[str, str], tuple[_LookupEntry, ...]]


def normalize_arabic_text(text: str) -> str:
    """Normalize Arabic text for diacritic- and punctuation-insensitive exact matching."""
    cleaned = _ZERO_WIDTH_RE.sub("", text or "")
    cleaned = _ARABIC_DIACRITICS_RE.sub("", cleaned)
    cleaned = _ALEF_VARIANTS_RE.sub("ا", cleaned)
    cleaned = (
        cleaned.replace("ى", "ي")
        .replace("ؤ", "و")
        .replace("ئ", "ي")
        .replace("ة", "ه")
    )
    cleaned = _NON_WORD_AR_RE.sub(" ", cleaned).replace("_", " ")
    return " ".join(cleaned.split()).lower()


def normalize_english_text(text: str) -> str:
    """Normalize English text for punctuation- and whitespace-insensitive exact matching."""
    cleaned = _ZERO_WIDTH_RE.sub("", text or "")
    cleaned = _NON_WORD_EN_RE.sub(" ", cleaned).replace("_", " ")
    return " ".join(cleaned.split()).lower()


def _normalize_url(url: str, *, strip_query: bool = False) -> str:
    raw = (url or "").strip().rstrip(".,;)>]")
    if not raw:
        return ""
    parts = urlsplit(raw)
    if not parts.scheme or not parts.netloc:
        return raw.rstrip("/").lower()
    scheme = parts.scheme.lower()
    netloc = parts.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    path = parts.path.rstrip("/")
    query = "" if strip_query else parts.query
    return urlunsplit((scheme, netloc, path, query, ""))


def _extract_source_url(text: str) -> str:
    """Extract the citation URL from a caption, preferring the 🔗 line."""
    for line in (text or "").splitlines():
        if "🔗" in line:
            match = _ANY_URL_RE.search(line)
            if match:
                return match.group(0).rstrip(".,;)>]")
    match = _ANY_URL_RE.search(text or "")
    return match.group(0).rstrip(".,;)>]") if match else ""


def _read_json_list(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"[WARN] Failed to load reconciliation index '{path}': {exc}")
        return []
    if not isinstance(data, list):
        print(f"[WARN] Unexpected JSON structure in '{path}'; expected list.")
        return []
    return [item for item in data if isinstance(item, dict)]


def _build_entry(item: dict[str, Any], content_type: ContentTypeLiteral) -> _LookupEntry | None:
    entry_id = str(item.get("id") or "").strip()
    if not entry_id:
        return None
    raw_url = str(item.get("source_url") or "").strip()
    return _LookupEntry(
        id=entry_id,
        content_type=content_type,
        norm_url=_normalize_url(raw_url, strip_query=False),
        norm_url_no_query=_normalize_url(raw_url, strip_query=True),
        norm_ar=normalize_arabic_text(str(item.get("arabic_text") or "")),
        norm_en=normalize_english_text(str(item.get("english_text") or "")),
        topic_tag=str(item.get("topic_tag") or "").strip(),
    )


def _append_index(bucket: dict[tuple[str, str], list[_LookupEntry]], key: tuple[str, str], entry: _LookupEntry) -> None:
    if key[1]:
        bucket.setdefault(key, []).append(entry)


@lru_cache(maxsize=4)
def _load_lookup_index_cached(resolved_data_dir: str) -> _LookupIndex:
    data_dir = Path(resolved_data_dir)
    entries_by_type_mut: dict[str, list[_LookupEntry]] = {}
    by_url_mut: dict[tuple[str, str], list[_LookupEntry]] = {}
    by_url_nq_mut: dict[tuple[str, str], list[_LookupEntry]] = {}
    by_ar_mut: dict[tuple[str, str], list[_LookupEntry]] = {}
    by_en_mut: dict[tuple[str, str], list[_LookupEntry]] = {}

    sources: tuple[tuple[str, ContentTypeLiteral | None], ...] = (
        ("rabbana_duas.json", "rabbana_dua"),
        ("seerah_curated.json", "seerah"),
        ("misconceptions_curated.json", "misconception"),
        ("adhkar_curated.json", "dua"),
        ("fallback_content.json", None),
    )

    for filename, fixed_type in sources:
        for item in _read_json_list(data_dir / filename):
            raw_type = fixed_type or str(item.get("content_type") or "").strip()
            if raw_type not in ("rabbana_dua", "seerah", "misconception", "dua"):
                continue
            ctype: ContentTypeLiteral = raw_type  # type: ignore[assignment]
            entry = _build_entry(item, ctype)
            if entry is None:
                continue
            entries_by_type_mut.setdefault(ctype, []).append(entry)
            _append_index(by_url_mut, (ctype, entry.norm_url), entry)
            _append_index(by_url_nq_mut, (ctype, entry.norm_url_no_query), entry)
            _append_index(by_ar_mut, (ctype, entry.norm_ar), entry)
            _append_index(by_en_mut, (ctype, entry.norm_en), entry)

    return _LookupIndex(
        entries_by_type={k: tuple(v) for k, v in entries_by_type_mut.items()},
        by_url={k: tuple(v) for k, v in by_url_mut.items()},
        by_url_no_query={k: tuple(v) for k, v in by_url_nq_mut.items()},
        by_ar={k: tuple(v) for k, v in by_ar_mut.items()},
        by_en={k: tuple(v) for k, v in by_en_mut.items()},
    )


def _get_lookup_index(data_dir: Path | None = None) -> _LookupIndex:
    target = data_dir if data_dir is not None else DEFAULT_DATA_DIR
    return _load_lookup_index_cached(str(target.resolve()))


def _classify_content_type(text: str) -> tuple[ContentTypeLiteral, str] | None:
    """Classify caption content type using exact _CAPTION_META headers first."""
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    if lines:
        first_line = lines[0]
        for ctype, header in _HEADER_ORDER:
            if first_line == header or first_line.startswith(header):
                return ctype, header
    for ctype, header in _HEADER_ORDER:
        if header in (text or ""):
            return ctype, header
    return None


def _is_footer_line(stripped: str) -> bool:
    return any(stripped.startswith(prefix) for prefix in _FOOTER_PREFIXES)


def _extract_standard_blocks(text: str, header: str) -> tuple[str, str]:
    """Extract (arabic_body, english_body) from a standard format_caption() post."""
    idx = text.find(header)
    after = text[idx + len(header) :] if idx >= 0 else text

    ar_lines: list[str] = []
    en_lines: list[str] = []
    in_english = False

    for raw_line in after.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            if in_english and en_lines:
                en_lines.append("")
            elif ar_lines:
                ar_lines.append("")
            continue
        if _is_footer_line(stripped):
            break
        if not in_english and (stripped.startswith('"') or stripped.startswith("“")):
            in_english = True
        if in_english:
            en_lines.append(stripped)
        else:
            ar_lines.append(stripped)

    ar_text = "\n".join(ar_lines).strip()
    en_text = "\n".join(en_lines).strip().strip('"“”')
    return ar_text, en_text


def _extract_misconception_blocks(text: str) -> tuple[str, str]:
    """Extract (arabic_answer, english_answer) from a misconception Q&A caption."""
    ar_text = ""
    en_text = ""
    ar_marker = "✅ الجواب:"
    en_marker = "✅ Verified Answer:"

    ar_idx = text.find(ar_marker)
    en_idx = text.find(en_marker)

    if ar_idx >= 0:
        end_idx = en_idx if en_idx > ar_idx else len(text)
        chunk = text[ar_idx + len(ar_marker) : end_idx]
        lines = []
        for raw_line in chunk.splitlines():
            if _is_footer_line(raw_line.strip()):
                break
            lines.append(raw_line)
        ar_text = "\n".join(lines).strip()

    if en_idx >= 0:
        chunk = text[en_idx + len(en_marker) :]
        lines = []
        for raw_line in chunk.splitlines():
            if _is_footer_line(raw_line.strip()):
                break
            lines.append(raw_line)
        en_text = "\n".join(lines).strip()

    return ar_text, en_text


def _pick_candidate(candidates: tuple[_LookupEntry, ...], raw_url: str) -> _LookupEntry | None:
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    norm_url = _normalize_url(raw_url, strip_query=False)
    norm_url_nq = _normalize_url(raw_url, strip_query=True)
    if norm_url:
        exact_matches = [c for c in candidates if c.norm_url == norm_url]
        if exact_matches:
            return exact_matches[0]
    if norm_url_nq:
        nq_matches = [c for c in candidates if c.norm_url_no_query == norm_url_nq]
        if nq_matches:
            return nq_matches[0]
    return candidates[0]


def _match_by_url(index: _LookupIndex, content_type: ContentTypeLiteral, raw_url: str) -> _LookupEntry | None:
    norm_url = _normalize_url(raw_url, strip_query=False)
    if norm_url:
        matches = index.by_url.get((content_type, norm_url))
        if matches:
            return matches[0]
    norm_url_nq = _normalize_url(raw_url, strip_query=True)
    if norm_url_nq:
        matches = index.by_url_no_query.get((content_type, norm_url_nq))
        if matches:
            return matches[0]
    return None


def _match_calendar_date(text: str, created_time: str, calendar_timezone: str) -> str | None:
    for line in (text or "").splitlines():
        if "📆" in line:
            match = _GREGORIAN_DATE_RE.search(line)
            if match:
                try:
                    return datetime.strptime(match.group(1), "%d %B %Y").date().isoformat()
                except ValueError:
                    pass
    dt = _parse_iso_datetime(created_time)
    if dt is not None:
        return dt.astimezone(_get_timezone(calendar_timezone)).date().isoformat()
    return None


def _normalize_post_format(post_format: str) -> PostFormatLiteral:
    fmt = (post_format or "photo").strip().lower()
    if fmt in ("photo", "carousel", "video", "reel"):
        return fmt  # type: ignore[return-value]
    return "photo"


def parse_canonical_post_from_caption(
    text: str,
    created_time: str = "",
    post_format: str = "photo",
    *,
    calendar_timezone: str = "Africa/Casablanca",
    data_dir: Path | None = None,
) -> tuple[str, ContentTypeLiteral, bool, str | None] | None:
    """Resolve a Facebook post caption back to (content_id, content_type, was_video, topic_tag)."""
    if not text or not text.strip():
        return None

    classified = _classify_content_type(text)
    if classified is None:
        return None
    content_type, header = classified
    was_video = _normalize_post_format(post_format) in ("video", "reel")

    if content_type == "quran":
        match = _QURAN_URL_RE.search(text) or _QURAN_REF_RE.search(text)
        if not match:
            return None
        return (f"quran:{int(match.group(1))}:{int(match.group(2))}", "quran", was_video, None)

    if content_type == "hadith":
        match = _SUNNAH_URL_RE.search(text)
        if not match:
            return None
        return (
            f"hadith:{match.group(1).lower()}:{match.group(2).lower()}",
            "hadith",
            was_video,
            None,
        )

    if content_type == "calendar":
        date_iso = _match_calendar_date(text, created_time, calendar_timezone)
        if not date_iso:
            return None
        return (f"calendar:{date_iso}", "calendar", was_video, None)

    index = _get_lookup_index(data_dir)
    raw_url = _extract_source_url(text)

    if content_type == "misconception":
        ar_block, en_block = _extract_misconception_blocks(text)
        entry = _match_by_url(index, "misconception", raw_url)
        if entry is None and ar_block:
            entry = _pick_candidate(
                index.by_ar.get(("misconception", normalize_arabic_text(ar_block)), ()),
                raw_url,
            )
        if entry is None and en_block:
            entry = _pick_candidate(
                index.by_en.get(("misconception", normalize_english_text(en_block)), ()),
                raw_url,
            )
        return (entry.id, "misconception", was_video, entry.topic_tag or None) if entry else None

    ar_block, en_block = _extract_standard_blocks(text, header)

    if content_type == "seerah":
        entry = _match_by_url(index, "seerah", raw_url)
        if entry is None and ar_block:
            entry = _pick_candidate(
                index.by_ar.get(("seerah", normalize_arabic_text(ar_block)), ()),
                raw_url,
            )
        if entry is None and en_block:
            entry = _pick_candidate(
                index.by_en.get(("seerah", normalize_english_text(en_block)), ()),
                raw_url,
            )
        return (entry.id, "seerah", was_video, entry.topic_tag or None) if entry else None

    if content_type == "rabbana_dua":
        # Never rely on URL alone: rabbana:5, rabbana:6, and rabbana:7 share quran.com/2/286.
        entry = None
        if ar_block:
            entry = _pick_candidate(
                index.by_ar.get(("rabbana_dua", normalize_arabic_text(ar_block)), ()),
                raw_url,
            )
        if entry is None and en_block:
            entry = _pick_candidate(
                index.by_en.get(("rabbana_dua", normalize_english_text(en_block)), ()),
                raw_url,
            )
        return (entry.id, "rabbana_dua", was_video, entry.topic_tag or None) if entry else None

    # dua: match normalized arabic_text FIRST (URL/EN collide intra-file, e.g. muslim:1342a).
    entry = None
    if ar_block:
        entry = _pick_candidate(
            index.by_ar.get(("dua", normalize_arabic_text(ar_block)), ()),
            raw_url,
        )
    return (entry.id, "dua", was_video, entry.topic_tag or None) if entry else None


def reconcile_state_from_posts(
    state: PublishState,
    posts: list[dict[str, str]],
    *,
    calendar_timezone: str = "Africa/Casablanca",
    data_dir: Path | None = None,
) -> tuple[PublishState, list[str]]:
    """Replay unseen canonical Facebook posts chronologically into PublishState.

    Preserves state.last_theme_index and updates last_published_at monotonically.
    """
    existing_ids = set(state.published_ids)
    deduped: dict[str, tuple[datetime | None, PostFormatLiteral, ContentTypeLiteral, bool, str | None]] = {}

    for post in posts:
        if not isinstance(post, dict):
            continue
        post_format = _normalize_post_format(str(post.get("post_format") or "photo"))
        parsed = parse_canonical_post_from_caption(
            str(post.get("text") or ""),
            created_time=str(post.get("created_time") or ""),
            post_format=post_format,
            calendar_timezone=calendar_timezone,
            data_dir=data_dir,
        )
        if parsed is None:
            continue
        content_id, content_type, was_video, topic_tag = parsed
        if content_id in existing_ids:
            continue
        created_dt = _parse_iso_datetime(str(post.get("created_time") or ""))

        prev = deduped.get(content_id)
        if prev is None:
            deduped[content_id] = (created_dt, post_format, content_type, was_video, topic_tag)
            continue

        prev_dt, prev_format, prev_type, prev_video, prev_topic = prev
        if _POST_FORMAT_RANK.get(post_format, 0) > _POST_FORMAT_RANK.get(prev_format, 0):
            chosen_format = post_format
            chosen_video = was_video
        else:
            chosen_format = prev_format
            chosen_video = prev_video
        if prev_dt is None:
            chosen_dt = created_dt
        elif created_dt is None:
            chosen_dt = prev_dt
        else:
            chosen_dt = min(prev_dt, created_dt)
        deduped[content_id] = (
            chosen_dt,
            chosen_format,
            prev_type,
            chosen_video,
            prev_topic or topic_tag,
        )

    if not deduped:
        return state, []

    ordered = sorted(
        deduped.items(),
        key=lambda item: (
            0 if item[1][0] is not None else 1,
            item[1][0].timestamp() if item[1][0] is not None else 0.0,
            item[0],
        ),
    )

    current = state
    recovered_ids: list[str] = []
    best_last_published_at = state.last_published_at
    best_last_dt = _parse_iso_datetime(state.last_published_at)

    for content_id, (created_dt, post_format, content_type, was_video, topic_tag) in ordered:
        current = record_publication(
            state=current,
            content_id=content_id,
            content_type=content_type,
            theme_index=current.last_theme_index,
            is_video=was_video,
            topic_tag=topic_tag or "",
            post_format=post_format,
        )
        if created_dt is not None and (best_last_dt is None or created_dt > best_last_dt):
            best_last_dt = created_dt
            best_last_published_at = created_dt.astimezone(timezone.utc).isoformat()
        current = current.model_copy(update={"last_published_at": best_last_published_at})
        recovered_ids.append(content_id)

    return current, recovered_ids


def reconcile_state_from_facebook(
    state: PublishState,
    *,
    page_id: str,
    access_token: str,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
    calendar_timezone: str = "Africa/Casablanca",
    limit: int = 25,
) -> tuple[PublishState, list[str]]:
    """Fail-open wrapper fetching recent Facebook posts and reconciling PublishState."""
    if not page_id or not access_token:
        return state, []
    try:
        posts = fetch_recent_posts(
            page_id,
            access_token,
            since=state.last_published_at,
            limit=limit,
            api_version=api_version,
        )
        if not posts:
            return state, []
        return reconcile_state_from_posts(
            state,
            posts,
            calendar_timezone=calendar_timezone,
        )
    except Exception as exc:
        print(
            "[WARN] Facebook state reconciliation failed (continuing fail-open): "
            f"{_safe_error_summary(exc, access_token)}"
        )
        return state, []
