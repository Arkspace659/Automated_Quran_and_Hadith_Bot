"""CLI orchestrator for automated Quran & Sahih Hadith Facebook publishing."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import os
import sys
from pathlib import Path
from typing import Callable, Literal

from dotenv import load_dotenv

from src.facebook_client import (
    format_caption,
    publish_carousel_post,
    publish_photo_post,
    publish_photo_story,
    publish_reel_post,
    publish_video_post,
)
from src.image_generator import (
    generate_carousel_images,
    generate_post_image,
    generate_story_image,
    select_theme,
)
from src.models import AppConfig, ContentType, PostContent, PreparedPost
from src.reel_generator import generate_hyperframes_reel, is_hyperframes_available
from src.sources.calendar_scheduler import (
    _get_timezone,
    build_calendar_post,
    get_islamic_occasion,
    get_preferred_hadith,
    get_preferred_quran_ayah,
    is_calendar_alert_day,
)
from src.sources.dua_client import fetch_curated_dua, fetch_rabbana_dua
from src.sources.hadith_client import fetch_random_hadith, fetch_specific_hadith, load_fallback_content
from src.sources.misconception_client import fetch_curated_misconception
from src.sources.quran_client import fetch_random_ayah, fetch_specific_ayah
from src.sources.seerah_client import fetch_curated_seerah
from src.state import (
    PublishState,
    choose_next_content_type,
    clear_prepared_post,
    is_prepared_post_valid,
    load_prepared_post,
    load_state,
    record_publication,
    save_prepared_post,
    save_state,
    should_use_video,
)
from src.state_reconciler import reconcile_state_from_facebook
from src.video_generator import generate_content_video

REEL_ELIGIBLE_TYPES: tuple[ContentType, ...] = (
    "quran",
    "hadith",
    "dua",
    "rabbana_dua",
    "seerah",
)


def fetch_next_content(
    content_type: ContentType,
    config: AppConfig,
    exclude_ids: set[str],
    recent_topics: list[str] | None = None,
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
    elif content_type == "rabbana_dua":
        post = fetch_rabbana_dua(exclude_ids=exclude_ids)
    elif content_type == "seerah":
        try:
            post = fetch_curated_seerah(
                exclude_ids=exclude_ids,
                recent_topics=recent_topics,
                occasion_tag=occasion or "",
            )
        except TypeError:
            post = fetch_curated_seerah(exclude_ids=exclude_ids)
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


def _render_post_assets(
    *,
    post: PostContent,
    config: AppConfig,
    theme: str,
    use_video: bool,
    output_image: str | Path,
    output_video: str | Path,
) -> tuple[
    Literal["photo", "carousel", "video", "reel"],
    Path | None,
    Path | None,
    list[Path] | None,
    Path | None,
]:
    """Render primary media (HyperFrames Reel / Video / Carousel / Photo) and optional Story."""
    post_format: Literal["photo", "carousel", "video", "reel"] = "photo"
    image_path: Path | None = None
    video_path: Path | None = None
    carousel_paths: list[Path] | None = None

    if use_video:
        wants_reel = post.content_type in REEL_ELIGIBLE_TYPES
        if wants_reel and is_hyperframes_available():
            try:
                reel_output_path = Path(output_video).with_name(
                    f"{Path(output_video).stem}_reel.mp4"
                )
                video_path = generate_hyperframes_reel(
                    post=post,
                    output_path=reel_output_path,
                    branding=config.design.page_branding,
                    fps=config.content.reel_fps,
                    tts_model=config.content.tts_model,
                    tts_voice=config.content.tts_voice,
                    tts_style=config.content.tts_style,
                    run_check=config.content.reel_run_check,
                    quality=config.content.reel_quality,
                    style=config.content.reel_style,
                    min_duration=config.content.reel_min_duration,
                    max_duration=config.content.reel_max_duration,
                    pace=config.content.reel_pace,
                )
                post_format = "reel"
            except Exception as exc:
                print(f"[WARN] HyperFrames reel generation failed ({exc}); falling back to standard video.")
                video_path = None
        elif wants_reel:
            print("[WARN] HyperFrames CLI unavailable; falling back to standard video.")

        if video_path is None:
            try:
                video_path = generate_content_video(
                    post=post,
                    output_path=output_video,
                    branding=config.design.page_branding,
                    width=config.design.width,
                    height=config.design.height,
                    fps=config.content.video_fps,
                    theme=theme,
                    tts_voice=config.content.tts_voice,
                    tts_model=config.content.tts_model,
                    tts_style=config.content.tts_style,
                )
                post_format = "video"
            except Exception as exc:
                print(f"[WARN] Video generation failed ({exc}); falling back to static photo.")
                use_video = False

    if not use_video:
        should_use_carousel = config.content.enable_carousels and (
            post.content_type in ("seerah", "misconception")
            or (post.content_type == "quran" and bool(post.tafsir_ar or post.tafsir_en))
        )
        if should_use_carousel:
            carousel_dir = Path(output_image).parent / "carousel"
            carousel_paths = generate_carousel_images(
                post=post,
                output_dir=carousel_dir,
                theme=theme,
                branding=config.design.page_branding,
                width=config.design.width,
                height=config.design.height,
            )
            post_format = "carousel"
        else:
            image_path = generate_post_image(
                post=post,
                output_path=output_image,
                theme=theme,
                branding=config.design.page_branding,
                width=config.design.width,
                height=config.design.height,
            )
            post_format = "photo"

    story_path: Path | None = None
    if config.content.enable_stories:
        try:
            story_output = Path(output_image).with_name(
                f"{Path(output_image).stem}_story.png"
            )
            story_path = generate_story_image(
                post=post,
                output_path=story_output,
                theme=theme,
                branding=config.design.page_branding,
            )
        except Exception as exc:
            print(f"[WARN] Story generation failed ({exc}); continuing without story.")
            story_path = None

    return post_format, image_path, video_path, carousel_paths, story_path


def _maybe_reconcile_state(
    state: PublishState,
    config: AppConfig,
    *,
    page_id: str,
    access_token: str,
    is_dry_run: bool,
) -> PublishState:
    """Reconcile state against live Facebook posts when not dry-run and credentials exist."""
    if is_dry_run or not page_id or not access_token:
        return state
    try:
        reconciled, recovered_ids = reconcile_state_from_facebook(
            state,
            page_id=page_id,
            access_token=access_token,
            api_version=config.facebook.api_version,
            calendar_timezone=config.content.calendar_timezone,
        )
        if recovered_ids:
            save_state(config.paths.state_file, reconciled)
            print(
                f"[INFO] Reconciled {len(recovered_ids)} post(s) from Facebook: "
                f"{', '.join(recovered_ids)}"
            )
        return reconciled
    except Exception as exc:
        msg = str(exc)
        if access_token and access_token in msg:
            msg = msg.replace(access_token, "[REDACTED]")
        print(f"[WARN] Facebook state reconciliation error ({msg}); continuing fail-open.")
        return state


def _publish_rendered_assets(
    *,
    post_format: Literal["photo", "carousel", "video", "reel"],
    image_path: Path | None,
    video_path: Path | None,
    carousel_paths: list[Path] | None,
    story_path: Path | None,
    caption: str,
    config: AppConfig,
    page_id: str,
    access_token: str,
    is_dry_run: bool,
    on_primary_published: Callable[[dict], None] | None = None,
) -> tuple[dict, dict | None]:
    """Upload rendered primary media and optional companion Story to Facebook."""
    api_version = config.facebook.api_version

    if post_format == "reel" and video_path is not None:
        result = publish_reel_post(
            page_id=page_id,
            video_path=video_path,
            caption=caption,
            access_token=access_token,
            dry_run=is_dry_run,
            caption_output_path=config.paths.output_caption,
            api_version=api_version,
        )
    elif post_format == "video" and video_path is not None:
        result = publish_video_post(
            page_id=page_id,
            access_token=access_token,
            video_path=video_path,
            caption=caption,
            dry_run=is_dry_run,
            caption_output_path=config.paths.output_caption,
            api_version=api_version,
        )
    elif post_format == "carousel" and carousel_paths:
        result = publish_carousel_post(
            page_id=page_id,
            image_paths=carousel_paths,
            caption=caption,
            access_token=access_token,
            dry_run=is_dry_run,
            caption_output_path=config.paths.output_caption,
            api_version=api_version,
        )
    else:
        assert image_path is not None
        result = publish_photo_post(
            page_id=page_id,
            access_token=access_token,
            image_path=image_path,
            caption=caption,
            dry_run=is_dry_run,
            caption_output_path=config.paths.output_caption,
            api_version=api_version,
        )

    if on_primary_published is not None:
        on_primary_published(result)

    story_response: dict | None = None
    if config.content.enable_stories and story_path is not None and story_path.is_file():
        try:
            story_response = publish_photo_story(
                page_id=page_id,
                image_path=story_path,
                access_token=access_token,
                dry_run=is_dry_run,
                api_version=api_version,
            )
        except Exception as exc:
            print(f"[WARN] Story publishing failed ({exc}); continuing.")
            story_response = None

    return result, story_response


def prepare_next_post(
    config_path: str | Path = "config.yaml",
    force_type: ContentType | None = None,
    lead_minutes: int = 15,
    force_rebuild: bool = False,
    ttl_hours: float = 4.0,
) -> dict:
    """Pre-render the next scheduled post (including HyperFrames Reel) into staging without publishing."""
    load_dotenv(override=True)
    config = AppConfig.from_yaml(config_path)
    state = load_state(config.paths.state_file)
    page_id = os.getenv("FB_PAGE_ID", "")
    access_token = os.getenv("FB_ACCESS_TOKEN", "")
    state = _maybe_reconcile_state(
        state,
        config,
        page_id=page_id,
        access_token=access_token,
        is_dry_run=False,
    )

    existing = load_prepared_post(config.paths.prepared_post_file)
    if (
        not force_rebuild
        and is_prepared_post_valid(existing, state)
        and existing is not None
        and (force_type is None or existing.content_type == force_type)
    ):
        print(
            f"[SKIP] Valid prepared post already staged: ID={existing.post.id} "
            f"| Format={existing.post_format} | Target={existing.target_publish_at}"
        )
        return {
            "prepared": True,
            "skipped": True,
            "post_id": existing.post.id,
            "content_type": existing.content_type,
            "media_type": existing.post_format,
            "post_format": existing.post_format,
            "theme": existing.theme,
            "image_path": existing.image_path,
            "video_path": existing.video_path,
            "carousel_paths": existing.carousel_paths,
            "story_path": existing.story_path,
            "prepared_post_file": config.paths.prepared_post_file,
        }

    exclude_ids = set(state.published_ids)
    now_local = datetime.now(_get_timezone(config.content.calendar_timezone))
    target_local = now_local + timedelta(minutes=max(0, int(lead_minutes)))

    calendar_due = False
    if config.content.enable_calendar_awareness:
        alert_active, _ = is_calendar_alert_day(
            tz_name=config.content.calendar_timezone,
            lead_days=config.content.calendar_alert_lead_days,
        )
        local_today_iso = target_local.date().isoformat()
        calendar_due = alert_active and (f"calendar:{local_today_iso}" not in exclude_ids)

    content_type = force_type or choose_next_content_type(
        config.content.mode, state, calendar_due=calendar_due, now=target_local
    )
    post = fetch_next_content(
        content_type=content_type,
        config=config,
        exclude_ids=exclude_ids,
        recent_topics=state.recent_topics,
    )
    theme, theme_idx = select_theme(config.design.theme, state.last_theme_index)
    caption = format_caption(post)

    try:
        use_video = should_use_video(config.content, state, post, now=target_local)
    except TypeError:
        use_video = should_use_video(config.content, state, post)

    staged_dir = Path(config.paths.staged_output_dir)
    staged_dir.mkdir(parents=True, exist_ok=True)
    post_format, image_path, video_path, carousel_paths, story_path = _render_post_assets(
        post=post,
        config=config,
        theme=theme,
        use_video=use_video,
        output_image=staged_dir / "staged_post.png",
        output_video=staged_dir / "staged_post.mp4",
    )

    now_utc = datetime.now(timezone.utc)
    expires_utc = now_utc + timedelta(hours=max(0.5, float(ttl_hours)))
    prepared = PreparedPost(
        post=post,
        content_type=post.content_type,
        theme=theme,
        theme_index=theme_idx,
        post_format=post_format,
        caption=caption,
        image_path=str(image_path) if image_path is not None else None,
        video_path=str(video_path) if video_path is not None else None,
        carousel_paths=[str(p) for p in carousel_paths] if carousel_paths else None,
        story_path=str(story_path) if story_path is not None else None,
        prepared_at=now_utc.isoformat(),
        target_publish_at=target_local.isoformat(),
        expires_at=expires_utc.isoformat(),
    )
    save_prepared_post(config.paths.prepared_post_file, prepared)

    cap_path = Path(config.paths.output_caption)
    cap_path.parent.mkdir(parents=True, exist_ok=True)
    cap_path.write_text(caption, encoding="utf-8")

    return {
        "prepared": True,
        "skipped": False,
        "post_id": post.id,
        "content_type": post.content_type,
        "media_type": post_format,
        "post_format": post_format,
        "theme": theme,
        "image_path": prepared.image_path,
        "video_path": prepared.video_path,
        "carousel_paths": prepared.carousel_paths,
        "story_path": prepared.story_path,
        "prepared_post_file": config.paths.prepared_post_file,
    }


def run_pipeline(
    config_path: str | Path = "config.yaml",
    dry_run: bool | None = None,
    force_type: ContentType | None = None,
    use_prepared: bool = True,
) -> dict:
    """Execute one publish cycle, consuming a valid pre-rendered post if staged or rendering on the fly."""
    load_dotenv(override=True)
    config = AppConfig.from_yaml(config_path)
    state = load_state(config.paths.state_file)

    is_dry_run = (
        dry_run
        if dry_run is not None
        else os.getenv("DRY_RUN", "false").strip().lower() in {"1", "true", "yes"}
    )

    page_id = os.getenv("FB_PAGE_ID", "")
    access_token = os.getenv("FB_ACCESS_TOKEN", "")
    state = _maybe_reconcile_state(
        state,
        config,
        page_id=page_id,
        access_token=access_token,
        is_dry_run=is_dry_run,
    )

    used_prepared = False
    prepared = load_prepared_post(config.paths.prepared_post_file) if (use_prepared and force_type is None) else None
    if prepared is not None and is_prepared_post_valid(prepared, state):
        used_prepared = True
        post = prepared.post
        theme = prepared.theme
        theme_idx = prepared.theme_index
        caption = prepared.caption
        post_format = prepared.post_format
        image_path = Path(prepared.image_path) if prepared.image_path else None
        video_path = Path(prepared.video_path) if prepared.video_path else None
        carousel_paths = [Path(p) for p in prepared.carousel_paths] if prepared.carousel_paths else None
        story_path = Path(prepared.story_path) if prepared.story_path else None
    else:
        exclude_ids = set(state.published_ids)
        now_local = datetime.now(_get_timezone(config.content.calendar_timezone))
        calendar_due = False
        if config.content.enable_calendar_awareness:
            alert_active, _ = is_calendar_alert_day(
                tz_name=config.content.calendar_timezone,
                lead_days=config.content.calendar_alert_lead_days,
            )
            local_today_iso = now_local.date().isoformat()
            calendar_due = alert_active and (f"calendar:{local_today_iso}" not in exclude_ids)

        content_type = force_type or choose_next_content_type(
            config.content.mode, state, calendar_due=calendar_due, now=now_local
        )
        post = fetch_next_content(
            content_type=content_type,
            config=config,
            exclude_ids=exclude_ids,
            recent_topics=state.recent_topics,
        )
        theme, theme_idx = select_theme(config.design.theme, state.last_theme_index)
        caption = format_caption(post)

        try:
            use_video = should_use_video(config.content, state, post, now=now_local)
        except TypeError:
            use_video = should_use_video(config.content, state, post)

        post_format, image_path, video_path, carousel_paths, story_path = _render_post_assets(
            post=post,
            config=config,
            theme=theme,
            use_video=use_video,
            output_image=config.paths.output_image,
            output_video=config.paths.output_video,
        )

    persisted = False

    def _persist_primary_publication(_result: dict) -> None:
        nonlocal persisted
        if is_dry_run or persisted:
            return
        updated_state = record_publication(
            state=state,
            content_id=post.id,
            content_type=post.content_type,
            theme_index=theme_idx,
            is_video=post_format in ("video", "reel"),
            topic_tag=post.topic_tag,
            post_format=post_format,
        )
        save_state(config.paths.state_file, updated_state)
        if used_prepared:
            clear_prepared_post(config.paths.prepared_post_file)
        persisted = True

    result, story_response = _publish_rendered_assets(
        post_format=post_format,
        image_path=image_path,
        video_path=video_path,
        carousel_paths=carousel_paths,
        story_path=story_path,
        caption=caption,
        config=config,
        page_id=page_id,
        access_token=access_token,
        is_dry_run=is_dry_run,
        on_primary_published=_persist_primary_publication,
    )

    if not is_dry_run and not persisted:
        _persist_primary_publication(result)

    return {
        "post_id": post.id,
        "content_type": post.content_type,
        "media_type": post_format,
        "post_format": post_format,
        "theme": theme,
        "image_path": str(image_path) if image_path is not None else None,
        "video_path": str(video_path) if video_path is not None else None,
        "carousel_paths": [str(p) for p in carousel_paths] if carousel_paths else None,
        "story_path": str(story_path) if story_path is not None else None,
        "story_response": story_response,
        "dry_run": is_dry_run,
        "used_prepared": used_prepared,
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
        choices=["quran", "hadith", "dua", "rabbana_dua", "seerah", "calendar", "misconception"],
        default=None,
        help="Force content type instead of following config.content.mode",
    )
    parser.add_argument(
        "--prepare",
        action="store_true",
        help="Pre-render the next scheduled post (including HyperFrames Reel) into staging without publishing",
    )
    parser.add_argument(
        "--lead-minutes",
        type=int,
        default=15,
        help="Minutes ahead of target posting time used for slot selection during --prepare (default: 15)",
    )
    parser.add_argument(
        "--force-rebuild",
        action="store_true",
        help="With --prepare, force re-rendering even if a valid prepared post already exists",
    )
    parser.add_argument(
        "--no-prepared",
        action="store_true",
        help="Ignore any staged prepared post and render fresh on the fly",
    )
    args = parser.parse_args(argv)

    if args.prepare:
        summary = prepare_next_post(
            config_path=args.config,
            force_type=args.type,
            lead_minutes=args.lead_minutes,
            force_rebuild=args.force_rebuild,
        )
        status = "Skipped(already staged)" if summary.get("skipped") else "Prepared"
        print(
            f"[OK] {status} | ID={summary['post_id']} "
            f"| Media={summary['media_type']} | Theme={summary['theme']}"
        )
        if summary.get("image_path"):
            print(f"[OK] Staged image: {summary['image_path']}")
        if summary.get("video_path"):
            print(f"[OK] Staged video: {summary['video_path']}")
        return 0

    summary = run_pipeline(
        config_path=args.config,
        dry_run=args.dry_run,
        force_type=args.type,
        use_prepared=not args.no_prepared,
    )
    print(
        f"[OK] Published={not summary['dry_run']} | UsedPrepared={summary.get('used_prepared', False)} "
        f"| ID={summary['post_id']} | Media={summary['media_type']} | Theme={summary['theme']}"
    )
    if summary.get("image_path"):
        print(f"[OK] Image saved to: {summary['image_path']}")
    if summary.get("video_path"):
        print(f"[OK] Video saved to: {summary['video_path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
