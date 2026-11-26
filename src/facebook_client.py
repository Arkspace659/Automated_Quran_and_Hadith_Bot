"""Facebook Graph API v21.0 publisher for photo + bilingual caption posts."""

from __future__ import annotations

from pathlib import Path

import requests

from src.models import PostContent

GRAPH_API_BASE = "https://graph.facebook.com/v21.0"


def format_caption(post: PostContent) -> str:
    """Build a clean bilingual Facebook post caption with source citation and hashtags."""
    if post.content_type == "quran":
        header = "📖 القرآن الكريم | The Noble Quran"
        hashtags = "#Quran #القرآن_الكريم #Islam #DailyReminder #آية"
    else:
        header = "🌙 حديث شريف | Sahih Hadith"
        hashtags = "#Hadith #حديث_شريف #Sunnah #Islam #DailyReminder"

    parts = [
        header,
        "",
        post.arabic_text,
        "",
        f"\"{post.english_text}\"",
        "",
        f"📌 {post.reference_ar}",
        f"📚 {post.reference_en}",
    ]
    if post.source_url:
        parts.append(f"🔗 {post.source_url}")
    parts.extend(["", hashtags])
    return "\n".join(parts)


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
    if caption_output_path:
        cap_file = Path(caption_output_path)
        cap_file.parent.mkdir(parents=True, exist_ok=True)
        cap_file.write_text(caption, encoding="utf-8")

    if dry_run:
        return {
            "dry_run": True,
            "image_path": str(image_path),
            "caption_preview": caption,
        }

    if not page_id or not access_token:
        raise ValueError("FB_PAGE_ID and FB_ACCESS_TOKEN must be set when dry_run=False.")

    url = f"{GRAPH_API_BASE}/{page_id}/photos"
    with open(image_path, "rb") as img_file:
        response = requests.post(
            url,
            data={"message": caption, "access_token": access_token},
            files={"source": ("post.png", img_file, "image/png")},
            timeout=timeout,
        )

    if not response.ok:
        raise RuntimeError(
            f"Facebook Graph API error ({response.status_code}): {response.text}"
        )

    return response.json()
