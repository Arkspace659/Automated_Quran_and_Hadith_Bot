"""Facebook Graph API v21.0 publisher for photo + bilingual caption posts."""

from __future__ import annotations

from pathlib import Path

import requests

from src.models import PostContent

GRAPH_API_BASE = "https://graph.facebook.com/v21.0"
GRAPH_VIDEO_API_BASE = "https://graph-video.facebook.com/v21.0"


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
    "calendar": (
        "📅 التقويم الهجري ومواقيت الصلاة | Islamic Calendar",
        "#IslamicCalendar #Hijri #Morocco #PrayerTimes #التقويم_الهجري",
    ),
    "misconception": (
        "💡 تصحيح المفاهيم | Islamic Q&A & Clarification",
        "#Islam #IslamicQA #Quran #Sunnah #تصحيح_مفاهيم #إسلام",
    ),
}


def _format_calendar_caption(post: PostContent) -> str:
    """Build a structured bilingual caption for Moroccan Islamic Calendar posts."""
    header, hashtags = _CAPTION_META["calendar"]
    data = post.calendar_data or {}

    hijri_ar = data.get("hijri_ar") or post.arabic_text
    hijri_en = data.get("hijri_en") or post.english_text
    gregorian_ar = data.get("gregorian_ar", "")
    gregorian_en = data.get("gregorian_en", "")
    city = data.get("city", "Casablanca")
    country = data.get("country", "Morocco")
    morocco_time = data.get("morocco_time", "")

    parts = [header, "", f"🌙 {hijri_ar} | {hijri_en}"]
    if gregorian_ar or gregorian_en:
        greg_line = " • ".join(p for p in (gregorian_ar, gregorian_en) if p)
        parts.append(f"📆 {greg_line}")
    if morocco_time:
        parts.append(f"📍 {city}, {country} ({morocco_time} GMT+1)")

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
        parts.append(f"🔗 {post.source_url}")
    parts.extend(["", hashtags])
    return "\n".join(parts)


def _format_misconception_caption(post: PostContent) -> str:
    """Build a clean bilingual Q&A caption for Islamic misconception clarifications."""
    header, hashtags = _CAPTION_META["misconception"]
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

    header, hashtags = _CAPTION_META.get(post.content_type, _CAPTION_META["hadith"])

    parts = [
        header,
        "",
        post.arabic_text,
        "",
        f"\"{post.english_text}\"",
    ]
    if post.content_type == "quran":
        if post.tafsir_ar:
            parts.extend(["", f"📜 التفسير الميسر:\n{post.tafsir_ar}"])
        if post.tafsir_en:
            parts.extend(["", f"📖 Tafsir Ibn Kathir:\n{post.tafsir_en}"])

    parts.extend([
        "",
        f"📌 {post.reference_ar}",
        f"📚 {post.reference_en}",
    ])
    if post.source_url:
        parts.append(f"🔗 {post.source_url}")
    parts.extend(["", hashtags])
    return "\n".join(parts)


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
    if caption_output_path:
        cap_file = Path(caption_output_path)
        cap_file.parent.mkdir(parents=True, exist_ok=True)
        cap_file.write_text(caption, encoding="utf-8")

    if dry_run:
        return {
            "dry_run": True,
            dry_run_key: str(media_path),
            "caption_preview": caption,
        }

    if not page_id or not access_token:
        raise ValueError("FB_PAGE_ID and FB_ACCESS_TOKEN must be set when dry_run=False.")

    with open(media_path, "rb") as media_file:
        response = requests.post(
            url,
            data={caption_field: caption, "access_token": access_token},
            files={"source": (upload_filename, media_file, mime_type)},
            timeout=timeout,
        )

    if not response.ok:
        raise RuntimeError(
            f"Facebook Graph API error ({response.status_code}): {response.text}"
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
) -> dict:
    """Upload an image + caption to a Facebook Page, or save locally in dry-run mode."""
    return _publish_media_post(
        url=f"{GRAPH_API_BASE}/{page_id}/photos",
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
) -> dict:
    """Upload a video + caption to a Facebook Page, or save locally in dry-run mode."""
    return _publish_media_post(
        url=f"{GRAPH_VIDEO_API_BASE}/{page_id}/videos",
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
