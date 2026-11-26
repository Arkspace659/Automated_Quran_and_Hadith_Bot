"""CLI orchestrator for automated Quran & Sahih Hadith Facebook publishing."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

from src.facebook_client import format_caption, publish_photo_post
from src.image_generator import generate_post_image, select_theme
from src.models import AppConfig, PostContent
from src.sources.hadith_client import fetch_random_hadith, load_fallback_content
from src.sources.quran_client import fetch_random_ayah
from src.state import (
    choose_next_content_type,
    load_state,
    record_publication,
    save_state,
)


def fetch_next_content(
    content_type: Literal["quran", "hadith"],
    config: AppConfig,
    exclude_ids: set[str],
) -> PostContent:
    """Fetch verified content from primary APIs, falling back to local curated cache."""
    post: PostContent | None = None

    if content_type == "quran":
        post = fetch_random_ayah(
            exclude_ids=exclude_ids,
            max_chars_ar=config.content.max_card_chars_ar,
            max_chars_en=config.content.max_card_chars_en,
            max_retries=config.content.max_fetch_retries,
        )
    else:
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
    force_type: Literal["quran", "hadith"] | None = None,
) -> dict:
    """Execute one full fetch -> render -> publish -> persist cycle."""
    load_dotenv()
    config = AppConfig.from_yaml(config_path)
    state = load_state(config.paths.state_file)

    is_dry_run = (
        dry_run
        if dry_run is not None
        else os.getenv("DRY_RUN", "false").strip().lower() in {"1", "true", "yes"}
    )

    content_type = force_type or choose_next_content_type(config.content.mode, state)
    exclude_ids = set(state.published_ids)

    post = fetch_next_content(content_type=content_type, config=config, exclude_ids=exclude_ids)
    theme, theme_idx = select_theme(config.design.theme, state.last_theme_index)

    image_path = generate_post_image(
        post=post,
        output_path=config.paths.output_image,
        theme=theme,
        branding=config.design.page_branding,
        width=config.design.width,
        height=config.design.height,
    )
    caption = format_caption(post)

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
        )
        save_state(config.paths.state_file, updated_state)

    return {
        "post_id": post.id,
        "content_type": post.content_type,
        "theme": theme,
        "image_path": str(image_path),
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
        choices=["quran", "hadith"],
        default=None,
        help="Force content type instead of following config.content.mode",
    )
    args = parser.parse_args(argv)

    summary = run_pipeline(
        config_path=args.config,
        dry_run=args.dry_run,
        force_type=args.type,
    )
    print(f"[OK] Published={not summary['dry_run']} | ID={summary['post_id']} | Theme={summary['theme']}")
    print(f"[OK] Image saved to: {summary['image_path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
