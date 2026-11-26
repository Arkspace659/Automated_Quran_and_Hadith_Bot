"""Bilingual image card generator using Playwright headless Chromium."""

from __future__ import annotations

import html
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from src.models import PostContent

THEMES = ("emerald_gold", "obsidian_gold", "parchment_ink")
TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "card.html"


def select_theme(configured_theme: str, last_theme_index: int) -> tuple[str, int]:
    """Resolve the active theme name and next theme index."""
    if configured_theme in THEMES:
        return configured_theme, THEMES.index(configured_theme)
    next_index = (last_theme_index + 1) % len(THEMES)
    return THEMES[next_index], next_index


def _compute_arabic_font_size(text: str) -> int:
    length = len(text)
    if length <= 100:
        return 58
    if length <= 180:
        return 50
    if length <= 280:
        return 42
    return 36


def _compute_english_font_size(text: str) -> int:
    length = len(text)
    if length <= 120:
        return 34
    if length <= 220:
        return 30
    if length <= 340:
        return 26
    return 23


def render_card_html(
    post: PostContent,
    theme: str,
    branding: str,
) -> str:
    """Populate the HTML template with escaped bilingual content."""
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    badge_ar = "القرآن الكريم" if post.content_type == "quran" else "حديث شريف"
    badge_en = "THE NOBLE QURAN" if post.content_type == "quran" else "SAHIH HADITH"

    replacements = {
        "{{THEME}}": html.escape(theme),
        "{{BADGE_AR}}": badge_ar,
        "{{BADGE_EN}}": badge_en,
        "{{ARABIC_TEXT}}": html.escape(post.arabic_text),
        "{{ENGLISH_TEXT}}": html.escape(post.english_text),
        "{{AR_FONT_SIZE}}": str(_compute_arabic_font_size(post.arabic_text)),
        "{{EN_FONT_SIZE}}": str(_compute_english_font_size(post.english_text)),
        "{{REF_AR}}": html.escape(post.reference_ar),
        "{{REF_EN}}": html.escape(post.reference_en),
        "{{BRANDING}}": html.escape(branding),
    }

    rendered = template
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered


def generate_post_image(
    post: PostContent,
    output_path: str | Path,
    theme: str = "emerald_gold",
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1350,
) -> Path:
    """Render a bilingual Quran/Hadith card to a PNG file."""
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    html_content = render_card_html(post=post, theme=theme, branding=branding)

    # Write temporarily next to card.html so relative local font URLs resolve offline
    tmp_file = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=TEMPLATE_PATH.parent,
        prefix="_render_",
        suffix=".html",
        delete=False,
    )
    tmp_path = Path(tmp_file.name)
    try:
        tmp_file.write(html_content)
        tmp_file.close()

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.goto(tmp_path.as_uri(), wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.screenshot(path=str(out_file), type="png")
            browser.close()
    finally:
        tmp_path.unlink(missing_ok=True)

    return out_file
