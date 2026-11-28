"""Bilingual image card generator using Playwright headless Chromium."""

from __future__ import annotations

from functools import lru_cache
import html
import re
import tempfile
from pathlib import Path
from typing import Literal

from src.browser_pool import get_browser
from src.models import PostContent

THEMES = ("night_stars", "ocean_calm", "meadow_dawn", "golden_desert", "rose_dusk")
NATURE_MOODS = ("night_stars", "ocean_calm", "meadow_dawn", "golden_desert", "rose_dusk")
TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "card.html"
CALENDAR_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "calendar_card.html"
MISCONCEPTION_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "misconception_card.html"
VIDEO_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "video_card.html"


@lru_cache(maxsize=8)
def _read_template(path: Path) -> str:
    """Read and cache an HTML template file in memory."""
    return path.read_text(encoding="utf-8")


def _cleanup_stale_render_files(template_dir: Path) -> None:
    """Remove any orphaned temporary render HTML files from prior crashed runs."""
    for stale in template_dir.glob("_render_*.html"):
        try:
            stale.unlink(missing_ok=True)
        except OSError:
            pass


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


_BADGES: dict[str, tuple[str, str]] = {
    "quran": ("القرآن الكريم", "THE NOBLE QURAN"),
    "hadith": ("حديث شريف", "SAHIH HADITH"),
    "dua": ("أذكار وأدعية", "ADHKAR & DUAS"),
    "misconception": ("الرد على الشبهات", "CLARIFYING MISCONCEPTIONS"),
}


def _render_calendar_html(post: PostContent, theme: str, branding: str) -> str:
    """Populate the Moroccan Islamic calendar HTML template with escaped data."""
    template = _read_template(CALENDAR_TEMPLATE_PATH)
    data = post.calendar_data or {}
    prayer_times = data.get("prayer_times") or {}

    replacements = {
        "{{THEME}}": html.escape(theme),
        "{{HIJRI_AR}}": html.escape(str(data.get("hijri_ar") or post.arabic_text)),
        "{{HIJRI_EN}}": html.escape(str(data.get("hijri_en") or post.english_text)),
        "{{GREGORIAN_AR}}": html.escape(str(data.get("gregorian_ar", ""))),
        "{{GREGORIAN_EN}}": html.escape(str(data.get("gregorian_en", ""))),
        "{{MOROCCO_TIME}}": html.escape(str(data.get("morocco_time", "--:--"))),
        "{{CITY}}": html.escape(str(data.get("city", "Casablanca"))),
        "{{COUNTRY}}": html.escape(str(data.get("country", "Morocco"))),
        "{{OCCASION_AR}}": html.escape(str(data.get("occasion_ar", "التقويم الهجري اليومي"))),
        "{{OCCASION_EN}}": html.escape(str(data.get("occasion_en", "Daily Islamic Calendar"))),
        "{{FASTING_AR}}": html.escape(str(data.get("fasting_ar", "صيام نافلة اختياري"))),
        "{{FASTING_EN}}": html.escape(str(data.get("fasting_en", "Optional Nafl Fasting"))),
        "{{MOON_PHASE_AR}}": html.escape(str(data.get("moon_phase_ar", ""))),
        "{{MOON_PHASE_EN}}": html.escape(str(data.get("moon_phase_en", ""))),
        "{{UPCOMING_AR}}": html.escape(str(data.get("upcoming_ar", ""))),
        "{{UPCOMING_EN}}": html.escape(str(data.get("upcoming_en", ""))),
        "{{FAJR}}": html.escape(str(prayer_times.get("Fajr") or "--:--")),
        "{{SUNRISE}}": html.escape(str(prayer_times.get("Sunrise") or "--:--")),
        "{{DHUHR}}": html.escape(str(prayer_times.get("Dhuhr") or "--:--")),
        "{{ASR}}": html.escape(str(prayer_times.get("Asr") or "--:--")),
        "{{MAGHRIB}}": html.escape(str(prayer_times.get("Maghrib") or "--:--")),
        "{{ISHA}}": html.escape(str(prayer_times.get("Isha") or "--:--")),
        "{{REF_AR}}": html.escape(post.reference_ar),
        "{{REF_EN}}": html.escape(post.reference_en),
        "{{BRANDING}}": html.escape(branding),
    }

    rendered = template
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered


def _render_misconception_html(post: PostContent, theme: str, branding: str) -> str:
    """Populate the misconception Q&A HTML template with escaped bilingual content."""
    template = _read_template(MISCONCEPTION_TEMPLATE_PATH)
    badge_ar, badge_en = _BADGES["misconception"]

    ar_font_size = max(30, _compute_arabic_font_size(post.arabic_text) - 4)
    en_font_size = max(21, _compute_english_font_size(post.english_text) - 2)

    replacements = {
        "{{THEME}}": html.escape(theme),
        "{{BADGE_AR}}": badge_ar,
        "{{BADGE_EN}}": badge_en,
        "{{QUESTION_AR}}": html.escape(post.question_ar),
        "{{QUESTION_EN}}": html.escape(post.question_en),
        "{{ARABIC_TEXT}}": html.escape(post.arabic_text),
        "{{ENGLISH_TEXT}}": html.escape(post.english_text),
        "{{AR_FONT_SIZE}}": str(ar_font_size),
        "{{EN_FONT_SIZE}}": str(en_font_size),
        "{{REF_AR}}": html.escape(post.reference_ar),
        "{{REF_EN}}": html.escape(post.reference_en),
        "{{BRANDING}}": html.escape(branding),
    }

    rendered = template
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered


def render_card_html(
    post: PostContent,
    theme: str,
    branding: str,
) -> str:
    """Populate the HTML template with escaped bilingual content."""
    if post.content_type == "calendar":
        return _render_calendar_html(post=post, theme=theme, branding=branding)
    if post.content_type == "misconception":
        return _render_misconception_html(post=post, theme=theme, branding=branding)

    template = _read_template(TEMPLATE_PATH)

    badge_ar, badge_en = _BADGES.get(post.content_type, _BADGES["hadith"])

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
    theme: str = "night_stars",
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1350,
) -> Path:
    """Render a bilingual Quran/Hadith card to a PNG file."""
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    html_content = render_card_html(post=post, theme=theme, branding=branding)

    _cleanup_stale_render_files(TEMPLATE_PATH.parent)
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

        browser = get_browser()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        try:
            page.goto(tmp_path.as_uri(), wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.screenshot(path=str(out_file), type="png")
        finally:
            page.close()
    finally:
        tmp_path.unlink(missing_ok=True)

    return out_file


_MOOD_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "ocean_calm",
        (
            "sea",
            "ocean",
            "water",
            "river",
            "rivers",
            "rain",
            "waves",
            "ship",
            "sail",
            "spring",
            "fountain",
            "stream",
        ),
    ),
    (
        "meadow_dawn",
        (
            "garden",
            "gardens",
            "paradise",
            "tree",
            "trees",
            "earth",
            "green",
            "dawn",
            "morning",
            "flower",
            "plant",
            "seed",
            "harvest",
            "shade",
            "meadow",
            "leaf",
            "leaves",
        ),
    ),
    (
        "golden_desert",
        (
            "sun",
            "desert",
            "sand",
            "mountain",
            "mountains",
            "gold",
            "fire",
            "heat",
            "journey",
            "path",
            "way",
            "rock",
            "stone",
            "dust",
            "wind",
            "camel",
        ),
    ),
    (
        "night_stars",
        (
            "night",
            "star",
            "stars",
            "moon",
            "sky",
            "heavens",
            "heaven",
            "darkness",
            "sleep",
            "rest",
            "peace",
            "calm",
            "light",
        ),
    ),
)


def select_nature_mood(post: PostContent) -> str:
    """Pick a serene nature mood based on keywords in ``post.english_text``."""
    tokens = set(re.findall(r"[a-z]+", post.english_text.lower()))
    for mood, keywords in _MOOD_KEYWORDS:
        if any(kw in tokens for kw in keywords):
            return mood
    return "night_stars"


def _wrap_words_html(text: str, css_class: str) -> str:
    """Wrap whitespace-delimited words in indexed spans for highlight animation."""
    words = text.split()
    return " ".join(
        f'<span class="{css_class}" data-idx="{idx}">{html.escape(word)}</span>'
        for idx, word in enumerate(words)
    )


def render_video_card_html(
    post: PostContent,
    mood: str,
    branding: str,
) -> str:
    """Populate the video card HTML template with word-wrapped bilingual text."""
    template = _read_template(VIDEO_TEMPLATE_PATH)
    badge_ar, badge_en = _BADGES.get(post.content_type, _BADGES["hadith"])
    resolved_mood = mood if mood in NATURE_MOODS else "night_stars"

    question_block = ""
    if post.content_type == "misconception" and (post.question_ar or post.question_en):
        question_block = (
            '<div class="question-box">'
            f'<p class="question-ar">{_wrap_words_html(post.question_ar, "q-ar-word")}</p>'
            f'<p class="question-en">{_wrap_words_html(post.question_en, "q-en-word")}</p>'
            "</div>"
        )

    replacements = {
        "{{MOOD}}": html.escape(resolved_mood),
        "{{BADGE_AR}}": badge_ar,
        "{{BADGE_EN}}": badge_en,
        "{{QUESTION_BLOCK}}": question_block,
        "{{ARABIC_WORDS}}": _wrap_words_html(post.arabic_text, "ar-word"),
        "{{ENGLISH_WORDS}}": _wrap_words_html(post.english_text, "en-word"),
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


def generate_video_highlight_frames(
    post: PostContent,
    output_dir: str | Path,
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1350,
    max_steps: int = 64,
    mood: str | None = None,
    image_format: Literal["png", "jpeg"] = "png",
) -> list[Path]:
    """Render progressive word-highlight frames (PNG or JPEG) for a bilingual video card."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    resolved_mood = mood if mood in NATURE_MOODS else select_nature_mood(post)
    html_content = render_video_card_html(post=post, mood=resolved_mood, branding=branding)

    if post.content_type == "misconception" and (post.question_ar or post.question_en):
        ar_count = len(post.question_ar.split()) + len(post.arabic_text.split())
        en_count = len(post.question_en.split()) + len(post.english_text.split())
    else:
        ar_count = len(post.arabic_text.split())
        en_count = len(post.english_text.split())
    word_count = max(ar_count, en_count, 1)
    num_steps = min(max(word_count, 1), max(max_steps, 1))

    ext = "jpg" if image_format == "jpeg" else "png"
    _cleanup_stale_render_files(VIDEO_TEMPLATE_PATH.parent)
    tmp_file = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=VIDEO_TEMPLATE_PATH.parent,
        prefix="_render_video_",
        suffix=".html",
        delete=False,
    )
    tmp_path = Path(tmp_file.name)
    frame_paths: list[Path] = []
    try:
        tmp_file.write(html_content)
        tmp_file.close()

        browser = get_browser()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        try:
            page.goto(tmp_path.as_uri(), wait_until="load")
            page.evaluate("() => document.fonts.ready")
            for step in range(num_steps):
                frac = (step + 1) / num_steps
                page.evaluate(f"window.setHighlightProgress({frac:.6f})")
                frame_path = out_dir / f"frame_{step:03d}.{ext}"
                if image_format == "jpeg":
                    page.screenshot(path=str(frame_path), type="jpeg", quality=92)
                else:
                    page.screenshot(path=str(frame_path), type="png")
                frame_paths.append(frame_path)
        finally:
            page.close()
    finally:
        tmp_path.unlink(missing_ok=True)

    return frame_paths
