"""Facebook Graph API publisher for photos, videos, Reels, Stories, Carousels, and captions."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import re
import time
from pathlib import Path
from typing import Any, Iterable

import requests

from src.models import PostContent

DEFAULT_GRAPH_API_VERSION = "v25.0"
GRAPH_API_BASE = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}"
GRAPH_VIDEO_API_BASE = f"https://graph-video.facebook.com/{DEFAULT_GRAPH_API_VERSION}"


class FacebookGraphError(RuntimeError):
    """Structured error raised when the Facebook Graph API returns an error response."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        error_code: int | None = None,
        error_subcode: int | None = None,
        fbtrace_id: str | None = None,
        is_token_error: bool = False,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.error_subcode = error_subcode
        self.fbtrace_id = fbtrace_id
        self.is_token_error = is_token_error


_CAPTION_META: dict[str, tuple[str, str]] = {
    "quran": (
        "📖 القرآن الكريم | The Noble Quran",
        "#Quran #القرآن_الكريم #Islam #DailyReminder #آية",
    ),
    "hadith": (
        "🌙 حديث شريف | Sahih Hadith",
        "#Hadith #حديث_شريف #Sunnah #Islam #DailyReminder",
    ),
    "dua": (
        "🤲 أذكار وأدعية | Adhkar & Duas",
        "#Dua #Adhkar #أذكار #Islam #DailyReminder",
    ),
    "rabbana_dua": (
        "🤲 أدعية قرآنية ونبوية | Quranic & Prophetic Duas",
        "#Dua #Rabbana #أدعية #Quran #Islam #DailyReminder",
    ),
    "seerah": (
        "🕌 من السيرة النبوية | Seerah & Companions",
        "#Seerah #ProphetMuhammad #السيرة_النبوية #Islam #DailyReminder",
    ),
    "calendar": (
        "📅 التقويم الهجري ومواقيت الصلاة | Islamic Calendar",
        "#IslamicCalendar #Hijri #Morocco #PrayerTimes #التقويم_الهجري",
    ),
    "misconception": (
        "💡 تصحيح المفاهيم | Islamic Q&A & Clarification",
        "#Islam #IslamicQA #Quran #Sunnah #تصحيح_مفاهيم #إسلام",
    ),
}


def _tag_to_hashtag(raw_tag: str) -> str:
    """Convert a topic or occasion tag into a clean hashtag."""
    cleaned = raw_tag.strip()
    if not cleaned:
        return ""
    if cleaned.startswith("#"):
        body = re.sub(r"[^\w\u0600-\u06FF]+", "", cleaned[1:])
        return f"#{body}" if body else ""
    parts = [p for p in re.split(r"[\s_\-]+", cleaned) if p]
    if not parts:
        return ""
    formatted = "".join(
        part[:1].upper() + part[1:] if part.isascii() else part for part in parts
    )
    formatted = re.sub(r"[^\w\u0600-\u06FF]+", "", formatted)
    return f"#{formatted}" if formatted else ""


def _build_hashtags(base_hashtags: str, *extra_tags: str) -> str:
    """Merge base hashtags with dynamic occasion/topic hashtags without duplicates."""
    tokens = base_hashtags.split()
    seen = {t.lower() for t in tokens}
    for raw in extra_tags:
        hashtag = _tag_to_hashtag(raw)
        if hashtag and hashtag.lower() not in seen:
            tokens.append(hashtag)
            seen.add(hashtag.lower())
    return " ".join(tokens)


def _format_calendar_caption(post: PostContent) -> str:
    """Build a structured bilingual caption for Islamic Calendar posts."""
    header, base_hashtags = _CAPTION_META["calendar"]
    hashtags = _build_hashtags(
        base_hashtags,
        getattr(post, "occasion_tag", ""),
        getattr(post, "topic_tag", ""),
    )
    data = post.calendar_data or {}

    hijri_ar = data.get("hijri_ar") or post.arabic_text
    hijri_en = data.get("hijri_en") or post.english_text
    gregorian_ar = data.get("gregorian_ar", "")
    gregorian_en = data.get("gregorian_en", "")
    city = data.get("city", "Casablanca")
    country = data.get("country", "Morocco")
    local_time = data.get("morocco_time") or data.get("local_time", "")
    tz_label = data.get("timezone_label") or data.get("tz_label") or data.get("timezone", "")

    parts = [header, "", f"🌙 {hijri_ar} | {hijri_en}"]
    if gregorian_ar or gregorian_en:
        greg_line = " • ".join(p for p in (gregorian_ar, gregorian_en) if p)
        parts.append(f"📆 {greg_line}")
    if local_time:
        time_display = f"{local_time} {tz_label}".strip() if tz_label else local_time
        parts.append(f"📍 {city}, {country} ({time_display})")

    occasion_ar = data.get("occasion_ar")
    occasion_en = data.get("occasion_en")
    if occasion_ar or occasion_en:
        parts.append(f"✨ {' • '.join(p for p in (occasion_ar, occasion_en) if p)}")

    fasting_ar = data.get("fasting_ar")
    fasting_en = data.get("fasting_en")
    if fasting_ar or fasting_en:
        parts.append(f"🤲 {' • '.join(p for p in (fasting_ar, fasting_en) if p)}")

    moon_ar = data.get("moon_phase_ar")
    moon_en = data.get("moon_phase_en")
    if moon_ar or moon_en:
        parts.append(f"🌒 {' • '.join(p for p in (moon_ar, moon_en) if p)}")

    prayer_times = data.get("prayer_times") or {}
    if prayer_times:
        labels = (
            ("Fajr", "الفجر"),
            ("Sunrise", "الشروق"),
            ("Dhuhr", "الظهر"),
            ("Asr", "العصر"),
            ("Maghrib", "المغرب"),
            ("Isha", "العشاء"),
        )
        summary = " | ".join(
            f"{en} ({ar}): {prayer_times[en]}"
            for en, ar in labels
            if prayer_times.get(en)
        )
        if summary:
            parts.extend(["", f"🕌 مواقيت الصلاة | Prayer Times ({city}):", summary])

    upcoming_ar = data.get("upcoming_ar")
    upcoming_en = data.get("upcoming_en")
    if upcoming_ar or upcoming_en:
        parts.extend(["", f"⏳ القادم | Next: {' • '.join(p for p in (upcoming_ar, upcoming_en) if p)}"])

    parts.extend(["", f"📌 {post.reference_ar}", f"📚 {post.reference_en}"])
    if post.source_url:
        parts.append(f"🔗 المصدر الرسمي | Official Source: {post.source_url}")
    parts.extend(["", hashtags])
    return "\n".join(parts)


def _format_misconception_caption(post: PostContent) -> str:
    """Build a clean bilingual Q&A caption for Islamic misconception clarifications."""
    header, base_hashtags = _CAPTION_META["misconception"]
    hashtags = _build_hashtags(
        base_hashtags,
        getattr(post, "occasion_tag", ""),
        getattr(post, "topic_tag", ""),
    )
    parts = [header]

    if post.question_ar:
        parts.extend(["", f"❓ السؤال: {post.question_ar}"])
    if post.question_en:
        if not post.question_ar:
            parts.append("")
        parts.append(f"❓ Question: {post.question_en}")

    parts.extend([
        "",
        f"✅ الجواب:\n{post.arabic_text}",
        "",
        f"✅ Verified Answer:\n{post.english_text}",
        "",
        f"📌 {post.reference_ar}",
        f"📚 {post.reference_en}",
    ])
    if post.source_url:
        parts.append(f"🔗 {post.source_url}")
    parts.extend(["", hashtags])
    return "\n".join(parts)


def format_caption(post: PostContent) -> str:
    """Build a clean bilingual Facebook post caption with source citation and hashtags."""
    if post.content_type == "calendar":
        return _format_calendar_caption(post)
    if post.content_type == "misconception":
        return _format_misconception_caption(post)

    header, base_hashtags = _CAPTION_META.get(post.content_type, _CAPTION_META["hadith"])
    hashtags = _build_hashtags(
        base_hashtags,
        getattr(post, "occasion_tag", ""),
        getattr(post, "topic_tag", ""),
    )

    parts = [
        header,
        "",
        post.arabic_text,
        "",
        f"\"{post.english_text}\"",
    ]
    if post.content_type == "quran":
        if post.tafsir_ar:
            src_ar = post.tafsir_source_ar or "تفسير ابن كثير"
            parts.extend(["", f"📜 {src_ar}:\n{post.tafsir_ar}"])
        if post.tafsir_en:
            src_en = post.tafsir_source_en or "Tafsir Ibn Kathir"
            parts.extend(["", f"📖 {src_en}:\n{post.tafsir_en}"])

    parts.extend([
        "",
        f"📌 {post.reference_ar}",
        f"📚 {post.reference_en}",
    ])
    if post.source_url:
        parts.append(f"🔗 {post.source_url}")
    parts.extend(["", hashtags])
    return "\n".join(parts)


def _auth_headers(access_token: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    """Build Authorization Bearer headers for Facebook Graph API requests."""
    headers = {"Authorization": f"Bearer {access_token}"}
    if extra:
        headers.update(extra)
    return headers


def _graph_url(path: str, *, api_version: str = DEFAULT_GRAPH_API_VERSION, video: bool = False) -> str:
    """Build a versioned Facebook Graph API URL."""
    base = f"https://graph-video.facebook.com/{api_version}" if video else f"https://graph.facebook.com/{api_version}"
    return f"{base}/{path.lstrip('/')}"


def _parse_graph_error(response: requests.Response) -> FacebookGraphError:
    """Parse a failed Graph API response into a structured FacebookGraphError."""
    error_code: int | None = None
    error_subcode: int | None = None
    fbtrace_id: str | None = None
    api_message = response.text

    try:
        payload = response.json()
    except (ValueError, json.JSONDecodeError):
        payload = None

    if isinstance(payload, dict) and isinstance(payload.get("error"), dict):
        err = payload["error"]
        error_code = err.get("code")
        error_subcode = err.get("error_subcode")
        fbtrace_id = err.get("fbtrace_id")
        api_message = err.get("message") or response.text

    is_token_error = error_code == 190
    if is_token_error:
        sub_info = f", subcode={error_subcode}" if error_subcode is not None else ""
        msg = (
            f"Facebook Graph API error ({response.status_code}) "
            f"[code=190{sub_info}]: Invalid or expired FB_ACCESS_TOKEN. {api_message}"
        )
    else:
        msg = f"Facebook Graph API error ({response.status_code}): {response.text}"

    return FacebookGraphError(
        msg,
        status_code=response.status_code,
        error_code=error_code,
        error_subcode=error_subcode,
        fbtrace_id=fbtrace_id,
        is_token_error=is_token_error,
    )


def _reset_file_streams(files: dict[str, Any] | None) -> None:
    """Seek file-like objects back to byte 0 before retrying a multipart upload."""
    if not files:
        return
    for item in files.values():
        file_obj = item[1] if isinstance(item, tuple) and len(item) >= 2 else item
        if hasattr(file_obj, "seek"):
            file_obj.seek(0)


def _request_with_retry(
    method: str,
    url: str,
    *,
    max_retries: int = 3,
    backoff_base: float = 1.0,
    **kwargs: Any,
) -> requests.Response:
    """Execute an HTTP request with exponential backoff for transient 5xx/timeouts."""
    last_exc: Exception | None = None
    files = kwargs.get("files")

    for attempt in range(max_retries):
        if attempt > 0:
            _reset_file_streams(files)
        try:
            response = requests.request(method, url, **kwargs)
        except (requests.Timeout, requests.ConnectionError) as exc:
            last_exc = exc
            if attempt < max_retries - 1:
                time.sleep(backoff_base * (2 ** attempt))
                continue
            raise FacebookGraphError(
                f"Facebook Graph API request failed after {max_retries} attempts: {exc}"
            ) from exc

        if 500 <= response.status_code < 600 and attempt < max_retries - 1:
            time.sleep(backoff_base * (2 ** attempt))
            continue

        if not response.ok:
            raise _parse_graph_error(response)

        return response

    raise FacebookGraphError(
        f"Facebook Graph API request failed after {max_retries} attempts: {last_exc}"
    )


def _write_caption_preview(caption: str, caption_output_path: str | Path | None) -> None:
    """Persist caption preview locally when requested."""
    if caption_output_path:
        cap_file = Path(caption_output_path)
        cap_file.parent.mkdir(parents=True, exist_ok=True)
        cap_file.write_text(caption, encoding="utf-8")


def _require_credentials(page_id: str, access_token: str) -> None:
    """Ensure live publishing credentials are present."""
    if not page_id or not access_token:
        raise ValueError("FB_PAGE_ID and FB_ACCESS_TOKEN must be set when dry_run=False.")


def _upload_unpublished_photo(
    *,
    page_id: str,
    access_token: str,
    image_path: str | Path,
    api_version: str,
    timeout: int,
) -> str:
    """Upload a photo with published=false and return its Graph media ID."""
    url = _graph_url(f"{page_id}/photos", api_version=api_version)
    with open(image_path, "rb") as media_file:
        response = _request_with_retry(
            "POST",
            url,
            headers=_auth_headers(access_token),
            data={"published": "false"},
            files={"source": ("post.png", media_file, "image/png")},
            timeout=timeout,
        )
    return response.json()["id"]


def _upload_rupload_video_flow(
    *,
    endpoint: str,
    page_id: str,
    access_token: str,
    video_path: str | Path,
    api_version: str,
    timeout: int,
    finish_data: dict[str, Any] | None = None,
) -> dict:
    """Execute the 3-phase Graph API video upload flow (start -> rupload -> finish)."""
    start_url = _graph_url(f"{page_id}/{endpoint}", api_version=api_version)
    start_resp = _request_with_retry(
        "POST",
        start_url,
        headers=_auth_headers(access_token),
        data={"upload_phase": "start"},
        timeout=timeout,
    ).json()

    video_id = start_resp["video_id"]
    upload_url = start_resp.get(
        "upload_url",
        f"https://rupload.facebook.com/video-upload/{api_version}/{video_id}",
    )

    video_bytes = Path(video_path).read_bytes()
    _request_with_retry(
        "POST",
        upload_url,
        headers=_auth_headers(
            access_token,
            {
                "offset": "0",
                "file_size": str(len(video_bytes)),
            },
        ),
        data=video_bytes,
        timeout=timeout,
    )

    finish_payload: dict[str, Any] = {
        "upload_phase": "finish",
        "video_id": video_id,
    }
    if finish_data:
        finish_payload.update(finish_data)

    finish_resp = _request_with_retry(
        "POST",
        start_url,
        headers=_auth_headers(access_token),
        data=finish_payload,
        timeout=timeout,
    ).json()
    if "video_id" not in finish_resp:
        finish_resp["video_id"] = video_id
    return finish_resp


def _publish_media_post(
    *,
    url: str,
    page_id: str,
    access_token: str,
    media_path: str | Path,
    dry_run_key: str,
    caption: str,
    caption_field: str,
    upload_filename: str,
    mime_type: str,
    dry_run: bool,
    caption_output_path: str | Path | None,
    timeout: int,
) -> dict:
    """Shared media upload helper for Facebook Graph photo and video endpoints."""
    _write_caption_preview(caption, caption_output_path)

    if dry_run:
        return {
            "dry_run": True,
            dry_run_key: str(media_path),
            "caption_preview": caption,
        }

    _require_credentials(page_id, access_token)

    with open(media_path, "rb") as media_file:
        response = _request_with_retry(
            "POST",
            url,
            headers=_auth_headers(access_token),
            data={caption_field: caption},
            files={"source": (upload_filename, media_file, mime_type)},
            timeout=timeout,
        )

    return response.json()


def publish_photo_post(
    page_id: str,
    access_token: str,
    image_path: str | Path,
    caption: str,
    dry_run: bool = False,
    caption_output_path: str | Path | None = None,
    timeout: int = 30,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
) -> dict:
    """Upload an image + caption to a Facebook Page, or save locally in dry-run mode."""
    return _publish_media_post(
        url=_graph_url(f"{page_id}/photos", api_version=api_version),
        page_id=page_id,
        access_token=access_token,
        media_path=image_path,
        dry_run_key="image_path",
        caption=caption,
        caption_field="message",
        upload_filename="post.png",
        mime_type="image/png",
        dry_run=dry_run,
        caption_output_path=caption_output_path,
        timeout=timeout,
    )


def publish_video_post(
    page_id: str,
    access_token: str,
    video_path: str | Path,
    caption: str,
    dry_run: bool = False,
    caption_output_path: str | Path | None = None,
    timeout: int = 120,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
) -> dict:
    """Upload a video + caption to a Facebook Page, or save locally in dry-run mode."""
    return _publish_media_post(
        url=_graph_url(f"{page_id}/videos", api_version=api_version, video=True),
        page_id=page_id,
        access_token=access_token,
        media_path=video_path,
        dry_run_key="video_path",
        caption=caption,
        caption_field="description",
        upload_filename="post.mp4",
        mime_type="video/mp4",
        dry_run=dry_run,
        caption_output_path=caption_output_path,
        timeout=timeout,
    )


def publish_reel_post(
    page_id: str,
    video_path: str | Path,
    caption: str,
    access_token: str,
    dry_run: bool = False,
    caption_output_path: str | Path | None = None,
    timeout: int = 120,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
) -> dict:
    """Publish a Facebook Reel via the 3-phase /{page_id}/video_reels upload flow."""
    _write_caption_preview(caption, caption_output_path)

    if dry_run:
        return {
            "dry_run": True,
            "video_path": str(video_path),
            "caption_preview": caption,
            "post_format": "reel",
        }

    _require_credentials(page_id, access_token)
    return _upload_rupload_video_flow(
        endpoint="video_reels",
        page_id=page_id,
        access_token=access_token,
        video_path=video_path,
        api_version=api_version,
        timeout=timeout,
        finish_data={"video_state": "PUBLISHED", "description": caption},
    )


def publish_photo_story(
    page_id: str,
    image_path: str | Path,
    access_token: str,
    dry_run: bool = False,
    timeout: int = 30,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
) -> dict:
    """Publish a Facebook Page Photo Story via unpublished photo -> /{page_id}/photo_stories."""
    if dry_run:
        return {
            "dry_run": True,
            "image_path": str(image_path),
            "post_format": "photo_story",
        }

    _require_credentials(page_id, access_token)
    photo_id = _upload_unpublished_photo(
        page_id=page_id,
        access_token=access_token,
        image_path=image_path,
        api_version=api_version,
        timeout=timeout,
    )
    story_url = _graph_url(f"{page_id}/photo_stories", api_version=api_version)
    return _request_with_retry(
        "POST",
        story_url,
        headers=_auth_headers(access_token),
        data={"photo_id": photo_id},
        timeout=timeout,
    ).json()


def publish_video_story(
    page_id: str,
    video_path: str | Path,
    access_token: str,
    dry_run: bool = False,
    timeout: int = 120,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
) -> dict:
    """Publish a Facebook Page Video Story via the 3-phase /{page_id}/video_stories flow."""
    if dry_run:
        return {
            "dry_run": True,
            "video_path": str(video_path),
            "post_format": "video_story",
        }

    _require_credentials(page_id, access_token)
    return _upload_rupload_video_flow(
        endpoint="video_stories",
        page_id=page_id,
        access_token=access_token,
        video_path=video_path,
        api_version=api_version,
        timeout=timeout,
    )


def publish_carousel_post(
    page_id: str,
    image_paths: Iterable[str | Path],
    caption: str,
    access_token: str,
    dry_run: bool = False,
    caption_output_path: str | Path | None = None,
    timeout: int = 30,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
) -> dict:
    """Publish a multi-photo carousel post via unpublished photos -> /{page_id}/feed."""
    paths = [Path(p) for p in image_paths]
    if not paths:
        raise ValueError("image_paths must contain at least one image path.")

    _write_caption_preview(caption, caption_output_path)

    if dry_run:
        return {
            "dry_run": True,
            "image_paths": [str(p) for p in paths],
            "caption_preview": caption,
            "post_format": "carousel",
        }

    _require_credentials(page_id, access_token)
    media_ids = [
        _upload_unpublished_photo(
            page_id=page_id,
            access_token=access_token,
            image_path=path,
            api_version=api_version,
            timeout=timeout,
        )
        for path in paths
    ]

    feed_url = _graph_url(f"{page_id}/feed", api_version=api_version)
    return _request_with_retry(
        "POST",
        feed_url,
        headers=_auth_headers(access_token),
        json={
            "message": caption,
            "attached_media": [{"media_fbid": mid} for mid in media_ids],
        },
        timeout=timeout,
    ).json()


def delete_post(
    post_id: str,
    access_token: str,
    *,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
    timeout: int = 30,
) -> dict[str, Any]:
    """Delete a published Facebook Page post by Graph API post_id."""
    if not post_id.strip() or not access_token.strip():
        raise ValueError("post_id and access_token are required to delete a Facebook post.")
    url = _graph_url(post_id.strip(), api_version=api_version)
    return _request_with_retry(
        "DELETE",
        url,
        headers=_auth_headers(access_token),
        timeout=timeout,
    ).json()


_POST_FORMAT_RANK: dict[str, int] = {
    "photo": 0,
    "carousel": 1,
    "video": 2,
    "reel": 3,
}


def _parse_iso_datetime(value: str | None) -> datetime | None:
    """Parse an ISO-8601 timestamp (including Graph API +0000 / Z forms) into UTC datetime."""
    if not value:
        return None
    raw = value.strip()
    if not raw:
        return None
    if raw.endswith("Z"):
        raw = f"{raw[:-1]}+00:00"
    raw = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", raw)
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _parse_since_timestamp(since: datetime | int | str | None, *, skew_seconds: int = 60) -> int | None:
    """Convert a since boundary to a Unix timestamp with a clock-skew safety buffer."""
    if since is None or isinstance(since, bool):
        return None
    raw_ts: float | None = None
    if isinstance(since, int):
        raw_ts = float(since)
    elif isinstance(since, datetime):
        dt = since.replace(tzinfo=timezone.utc) if since.tzinfo is None else since.astimezone(timezone.utc)
        raw_ts = dt.timestamp()
    elif isinstance(since, str):
        dt = _parse_iso_datetime(since)
        raw_ts = dt.timestamp() if dt is not None else None
    if raw_ts is None:
        return None
    return max(0, int(raw_ts) - max(0, skew_seconds))


def _safe_error_summary(exc: Exception, access_token: str) -> str:
    """Format an exception message without ever leaking the access token."""
    msg = str(exc)
    if access_token and access_token in msg:
        msg = msg.replace(access_token, "[REDACTED]")
    return msg


def _extract_published_post_text(item: dict[str, Any]) -> str:
    """Extract caption text from a published_posts item, falling back to first attachment description."""
    message = str(item.get("message") or "").strip()
    if message:
        return message
    attachments = item.get("attachments")
    if isinstance(attachments, dict):
        data = attachments.get("data")
        if isinstance(data, list) and data and isinstance(data[0], dict):
            return str(data[0].get("description") or "").strip()
    return ""


def _infer_published_post_format(item: dict[str, Any]) -> str:
    """Infer normalized post_format from a published_posts Graph item."""
    attachments = item.get("attachments")
    if isinstance(attachments, dict):
        data = attachments.get("data")
        if isinstance(data, list) and data and isinstance(data[0], dict):
            att_type = str(data[0].get("type") or "").strip().lower()
            if "album" in att_type or "carousel" in att_type or "multi_photo" in att_type:
                return "carousel"
            if "reel" in att_type:
                return "reel"
            if "video" in att_type:
                return "video"
    return "photo"


def _merge_recent_post(
    existing: dict[str, str],
    candidate: dict[str, str],
) -> dict[str, str]:
    """Merge duplicate Graph items with the same id, keeping richer format and non-empty text."""
    existing_rank = _POST_FORMAT_RANK.get(existing["post_format"], 0)
    candidate_rank = _POST_FORMAT_RANK.get(candidate["post_format"], 0)
    post_format = candidate["post_format"] if candidate_rank > existing_rank else existing["post_format"]
    text = existing["text"] or candidate["text"]
    created_time = existing["created_time"] or candidate["created_time"]
    return {
        "id": existing["id"],
        "text": text,
        "created_time": created_time,
        "post_format": post_format,
    }


def fetch_recent_posts(
    page_id: str,
    access_token: str,
    *,
    since: datetime | int | str | None = None,
    limit: int = 25,
    api_version: str = DEFAULT_GRAPH_API_VERSION,
    timeout: int = 15,
) -> list[dict[str, str]]:
    """Fetch recent published posts, Reels, and videos from the Page Graph API.

    Fail-open per edge: permission errors or transient failures log a warning
    (never exposing the access token) and allow remaining edges to proceed.
    """
    if not page_id or not access_token:
        return []

    since_ts = _parse_since_timestamp(since, skew_seconds=60)
    headers = _auth_headers(access_token)
    merged: dict[str, dict[str, str]] = {}

    def _record(item: dict[str, str]) -> None:
        post_id = item["id"]
        if post_id in merged:
            merged[post_id] = _merge_recent_post(merged[post_id], item)
        else:
            merged[post_id] = item

    edges: tuple[tuple[str, dict[str, Any], bool], ...] = (
        (
            "published_posts",
            {
                "fields": "id,message,created_time,attachments{type,description}",
                "limit": limit,
                **({"since": since_ts} if since_ts is not None else {}),
            },
            False,
        ),
        (
            "video_reels",
            {"fields": "id,description,created_time", "limit": limit},
            True,
        ),
        (
            "videos",
            {"fields": "id,description,created_time", "limit": limit},
            True,
        ),
    )

    for edge_name, params, filter_since_client_side in edges:
        url = _graph_url(f"{page_id}/{edge_name}", api_version=api_version)
        try:
            response = _request_with_retry(
                "GET",
                url,
                headers=headers,
                params=params,
                max_retries=2,
                timeout=timeout,
            )
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError(f"Unexpected JSON payload type: {type(payload).__name__}")
            items = payload.get("data", [])
            if not isinstance(items, list):
                raise ValueError("Graph API response field 'data' is not a list.")
        except (FacebookGraphError, requests.RequestException, ValueError, KeyError) as exc:
            print(
                f"[WARN] Failed to fetch Facebook edge '{edge_name}': "
                f"{_safe_error_summary(exc, access_token)}"
            )
            continue

        for raw_item in items:
            if not isinstance(raw_item, dict):
                continue
            post_id = str(raw_item.get("id") or "").strip()
            if not post_id:
                continue
            created_time = str(raw_item.get("created_time") or "").strip()
            if since_ts is not None and (filter_since_client_side or created_time):
                dt = _parse_iso_datetime(created_time)
                if dt is not None and dt.timestamp() < since_ts:
                    continue

            if edge_name == "published_posts":
                text = _extract_published_post_text(raw_item)
                post_format = _infer_published_post_format(raw_item)
            elif edge_name == "video_reels":
                text = str(raw_item.get("description") or "").strip()
                post_format = "reel"
            else:
                text = str(raw_item.get("description") or "").strip()
                post_format = "video"

            _record(
                {
                    "id": post_id,
                    "text": text,
                    "created_time": created_time,
                    "post_format": post_format,
                }
            )

    def _sort_key(post: dict[str, str]) -> tuple[int, float, int, str]:
        dt = _parse_iso_datetime(post["created_time"])
        rank = _POST_FORMAT_RANK.get(post["post_format"], 0)
        return (0 if dt is not None else 1, dt.timestamp() if dt is not None else 0.0, -rank, post["id"])

    return sorted(merged.values(), key=_sort_key)
