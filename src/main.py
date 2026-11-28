"""CLI orchestrator for automated Quran & Sahih Hadith Facebook publishing."""

from __future__ import annotations

import argparse
from datetime import datetime
import os
import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

from src.facebook_client import format_caption, publish_photo_post, publish_video_post
from src.image_generator import generate_post_image, select_theme
from src.models import AppConfig, PostContent
from src.sources.calendar_scheduler import (
    _get_timezone,
    build_calendar_post,
    get_islamic_occasion,
    get_preferred_hadith,
    get_preferred_quran_ayah,
    is_calendar_alert_day,
)
from src.sources.dua_client import fetch_curated_dua
from src.sources.hadith_client import fetch_random_hadith, fetch_specific_hadith, load_fallback_content
from src.sources.misconception_client import fetch_curated_misconception
from src.sources.quran_client import fetch_random_ayah, fetch_specific_ayah
from src.state import (
    choose_next_content_type,
    load_state,
    record_publication,
    save_state,
    should_use_video,
)
from src.video_generator import generate_content_video


def fetch_next_content(
    content_type: Literal["quran", "hadith", "dua", "calendar", "misconception"],
    config: AppConfig,
    exclude_ids: set[str],
) -> PostContent:
    """Fetch verified content from primary APIs, falling back to local curated cache."""
    post: PostContent | None = None
    occasion = get_islamic_occasion() if config.content.enable_calendar_awareness else None

    if content_type == "quran":
        if occasion is not None:
            preferred = get_preferred_quran_ayah(occasion)
            if preferred is not None:
                surah, ayah = preferred
                if f"quran:{surah}:{ayah}" not in exclude_ids:
                    post = fetch_specific_ayah(
                        surah=surah,
                        ayah=ayah,
                        translation_edition=config.content.quran_translation,
                        reciter=config.content.quran_reciter,
                        include_tafsir=config.content.enable_tafsir,
                    )
        if post is None:
            post = fetch_random_ayah(
                exclude_ids=exclude_ids,
                max_chars_ar=config.content.max_card_chars_ar,
                max_chars_en=config.content.max_card_chars_en,
                max_retries=config.content.max_fetch_retries,
                translation_edition=config.content.quran_translation,
                reciter=config.content.quran_reciter,
                include_tafsir=config.content.enable_tafsir,
            )
    elif content_type == "dua":
        post = fetch_curated_dua(exclude_ids=exclude_ids, category=occasion)
    elif content_type == "misconception":
        post = fetch_curated_misconception(exclude_ids=exclude_ids)
    elif content_type == "calendar":
        post = build_calendar_post(
            city=config.content.calendar_city,
            country=config.content.calendar_country,
            tz_name=config.content.calendar_timezone,
        )
    else:
        if occasion is not None:
            preferred_hadith = get_preferred_hadith(occasion, exclude_ids)
            if preferred_hadith is not None:
                collection, hadith_num = preferred_hadith
                post = fetch_specific_hadith(
                    collection=collection,  # type: ignore[arg-type]
                    hadith_num=hadith_num,
                    max_chars_ar=config.content.max_card_chars_ar,
                    max_chars_en=config.content.max_card_chars_en,
                )
        if post is None:
            post = fetch_random_hadith(
                collections=config.content.hadith_collections,
                exclude_ids=exclude_ids,
                max_chars_ar=config.content.max_card_chars_ar,
                max_chars_en=config.content.max_card_chars_en,
                max_retries=config.content.max_fetch_retries,
            )

    if post is None:
        print(f"[WARN] Primary API unavailable for '{content_type}'. Using local fallback cache.")
        post = load_fallback_content(
            fallback_path=config.paths.fallback_file,
            content_type=content_type,
            exclude_ids=exclude_ids,
        )

    if post is None:
        raise RuntimeError(f"Unable to fetch any verified content for type '{content_type}'.")

    return post


def run_pipeline(
    config_path: str | Path = "config.yaml",
    dry_run: bool | None = None,
    force_type: Literal["quran", "hadith", "dua", "calendar", "misconception"] | None = None,
) -> dict:
    """Execute one full fetch -> render -> publish -> persist cycle."""
    load_dotenv(override=True)
    config = AppConfig.from_yaml(config_path)
    state = load_state(config.paths.state_file)

    is_dry_run = (
        dry_run
        if dry_run is not None
        else os.getenv("DRY_RUN", "false").strip().lower() in {"1", "true", "yes"}
    )

    exclude_ids = set(state.published_ids)
    calendar_due = False
    if config.content.enable_calendar_awareness:
        alert_active, _ = is_calendar_alert_day(
            tz_name=config.content.calendar_timezone,
            lead_days=config.content.calendar_alert_lead_days,
        )
        morocco_today_iso = datetime.now(
            _get_timezone(config.content.calendar_timezone)
        ).date().isoformat()
        calendar_due = alert_active and (f"calendar:{morocco_today_iso}" not in exclude_ids)

    content_type = force_type or choose_next_content_type(
        config.content.mode, state, calendar_due=calendar_due
    )

    post = fetch_next_content(content_type=content_type, config=config, exclude_ids=exclude_ids)
    theme, theme_idx = select_theme(config.design.theme, state.last_theme_index)
    caption = format_caption(post)

    use_video = should_use_video(config.content, state, post)
    image_path: Path | None = None
    video_path: Path | None = None
    if use_video:
        try:
            video_path = generate_content_video(
                post=post,
                output_path=config.paths.output_video,
                branding=config.design.page_branding,
                width=config.design.width,
                height=config.design.height,
                fps=config.content.video_fps,
                theme=theme,
                tts_voice=config.content.tts_voice,
                tts_model=config.content.tts_model,
                tts_style=config.content.tts_style,
            )
        except Exception as exc:
            print(f"[WARN] Video generation failed ({exc}); falling back to static photo.")
            use_video = False

    if not use_video:
        image_path = generate_post_image(
            post=post,
            output_path=config.paths.output_image,
            theme=theme,
            branding=config.design.page_branding,
            width=config.design.width,
            height=config.design.height,
        )

    if use_video and video_path is not None:
        result = publish_video_post(
            page_id=os.getenv("FB_PAGE_ID", ""),
            access_token=os.getenv("FB_ACCESS_TOKEN", ""),
            video_path=video_path,
            caption=caption,
            dry_run=is_dry_run,
            caption_output_path=config.paths.output_caption,
        )
    else:
        assert image_path is not None
        result = publish_photo_post(
            page_id=os.getenv("FB_PAGE_ID", ""),
            access_token=os.getenv("FB_ACCESS_TOKEN", ""),
            image_path=image_path,
            caption=caption,
            dry_run=is_dry_run,
            caption_output_path=config.paths.output_caption,
        )

    if not is_dry_run:
        updated_state = record_publication(
            state=state,
            content_id=post.id,
            content_type=post.content_type,
            theme_index=theme_idx,
            is_video=use_video,
        )
        save_state(config.paths.state_file, updated_state)

    return {
        "post_id": post.id,
        "content_type": post.content_type,
        "media_type": "video" if use_video else "photo",
        "theme": theme,
        "image_path": str(image_path) if image_path is not None else None,
        "video_path": str(video_path) if video_path is not None else None,
        "dry_run": is_dry_run,
        "facebook_response": result,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Publish a verified bilingual Quran verse or Sahih Hadith to Facebook."
    )
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=None,
        help="Generate image and caption locally without posting to Facebook",
    )
    parser.add_argument(
        "--type",
        choices=["quran", "hadith", "dua", "calendar", "misconception"],
        default=None,
        help="Force content type instead of following config.content.mode",
    )
    args = parser.parse_args(argv)

    summary = run_pipeline(
        config_path=args.config,
        dry_run=args.dry_run,
        force_type=args.type,
    )
    print(
        f"[OK] Published={not summary['dry_run']} | ID={summary['post_id']} "
        f"| Media={summary['media_type']} | Theme={summary['theme']}"
    )
    if summary.get("image_path"):
        print(f"[OK] Image saved to: {summary['image_path']}")
    if summary.get("video_path"):
        print(f"[OK] Video saved to: {summary['video_path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
