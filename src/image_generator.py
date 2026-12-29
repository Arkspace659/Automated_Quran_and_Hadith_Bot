"""Bilingual image card generator using Playwright headless Chromium."""

from __future__ import annotations

from functools import lru_cache
import html
import re
import tempfile
import time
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
STORY_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "story_card.html"
CAROUSEL_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "carousel_slide.html"


@lru_cache(maxsize=8)
def _read_template(path: Path) -> str:
    """Read and cache an HTML template file in memory."""
    return path.read_text(encoding="utf-8")


def _cleanup_stale_render_files(template_dir: Path, max_age_seconds: float = 120.0) -> None:
    """Remove orphaned temporary render HTML files older than ``max_age_seconds``."""
    now = time.time()
    for stale in template_dir.glob("_render_*.html"):
        try:
            if now - stale.stat().st_mtime > max_age_seconds:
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
    "rabbana_dua": ("أدعية قرآنية ونبوية", "RABBANA & PROPHETIC DUAS"),
    "seerah": ("السيرة والصحابة", "SEERAH & COMPANIONS"),
    "misconception": ("الرد على الشبهات", "CLARIFYING MISCONCEPTIONS"),
    "calendar": ("التقويم الهجري", "ISLAMIC CALENDAR"),
}


def _build_meta_badge(post: PostContent) -> str:
    """Build optional secondary badge HTML from series_label and occasion_tag."""
    parts: list[str] = []
    series_label = str(getattr(post, "series_label", "") or "").strip()
    occasion_tag = str(getattr(post, "occasion_tag", "") or "").strip()
    if series_label:
        parts.append(series_label)
    if occasion_tag:
        parts.append(occasion_tag.replace("_", " ").upper())
    if not parts:
        return ""
    return f'<div class="meta-badge">{html.escape(" • ".join(parts))}</div>'


def _render_calendar_html(post: PostContent, theme: str, branding: str) -> str:
    """Populate the Islamic calendar HTML template with escaped data."""
    template = _read_template(CALENDAR_TEMPLATE_PATH)
    data = post.calendar_data or {}
    prayer_times = data.get("prayer_times") or {}

    city = str(data.get("city", "")).strip()
    country = str(data.get("country", "")).strip()
    country_ar = str(data.get("country_ar", "")).strip()

    header_ar = str(
        data.get("calendar_header_ar")
        or (f"التقويم الهجري • {country_ar}" if country_ar else "التقويم الهجري")
    )
    header_en = str(
        data.get("calendar_header_en")
        or (f"ISLAMIC CALENDAR • {country.upper()}" if country else "ISLAMIC CALENDAR")
    )
    time_val = str(data.get("local_time") or data.get("morocco_time") or "--:--").strip()
    tz_label = str(data.get("timezone_label") or data.get("timezone") or "").strip()
    local_time_display = f"{time_val} ({tz_label})" if tz_label else time_val
    prayer_header_en = str(
        data.get("prayer_header_en")
        or (f"{city} Prayer Times" if city else "Daily Prayer Times")
    )

    replacements = {
        "{{THEME}}": html.escape(theme),
        "{{CALENDAR_HEADER_AR}}": html.escape(header_ar),
        "{{CALENDAR_HEADER_EN}}": html.escape(header_en),
        "{{PRAYER_HEADER_EN}}": html.escape(prayer_header_en),
        "{{HIJRI_AR}}": html.escape(str(data.get("hijri_ar") or post.arabic_text)),
        "{{HIJRI_EN}}": html.escape(str(data.get("hijri_en") or post.english_text)),
        "{{GREGORIAN_AR}}": html.escape(str(data.get("gregorian_ar", ""))),
        "{{GREGORIAN_EN}}": html.escape(str(data.get("gregorian_en", ""))),
        "{{LOCAL_TIME}}": html.escape(local_time_display),
        "{{CITY}}": html.escape(city or "Casablanca"),
        "{{COUNTRY}}": html.escape(country or "Morocco"),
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
        "{{SOURCE_URL}}": html.escape(str(data.get("source_url") or post.source_url or "https://www.habous.gov.ma")),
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
        "{{META_BADGE}}": _build_meta_badge(post),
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
        "{{META_BADGE}}": _build_meta_badge(post),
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


def _render_html_to_png(
    html_content: str,
    output_path: str | Path,
    template_dir: Path,
    width: int,
    height: int,
    prefix: str = "_render_",
) -> Path:
    """Write temporary HTML next to templates so relative fonts resolve, then screenshot to PNG."""
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    _cleanup_stale_render_files(template_dir)
    tmp_file = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=template_dir,
        prefix=prefix,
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


def render_story_html(
    post: PostContent,
    theme: str,
    branding: str,
) -> str:
    """Populate the 9:16 Facebook Story HTML template with escaped bilingual content."""
    template = _read_template(STORY_TEMPLATE_PATH)
    badge_ar, badge_en = _BADGES.get(post.content_type, _BADGES["hadith"])

    title_block = ""
    if post.content_type == "calendar" and post.calendar_data:
        cal = post.calendar_data
        title_ar = str(cal.get("occasion_ar") or cal.get("hijri_ar") or "").strip()
        title_en = str(cal.get("occasion_en") or cal.get("hijri_en") or "").strip()
        if title_ar or title_en:
            title_block = (
                '<div class="story-title-block">'
                + (f'<div class="story-title-ar">{html.escape(title_ar)}</div>' if title_ar else "")
                + (f'<div class="story-title-en">{html.escape(title_en)}</div>' if title_en else "")
                + "</div>"
            )
    elif post.question_ar or post.question_en:
        title_block = (
            '<div class="story-title-block">'
            + (f'<div class="story-title-ar">{html.escape(post.question_ar)}</div>' if post.question_ar else "")
            + (f'<div class="story-title-en">{html.escape(post.question_en)}</div>' if post.question_en else "")
            + "</div>"
        )

    replacements = {
        "{{THEME}}": html.escape(theme),
        "{{BADGE_AR}}": badge_ar,
        "{{BADGE_EN}}": badge_en,
        "{{META_BADGE}}": _build_meta_badge(post),
        "{{TITLE_BLOCK}}": title_block,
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


def generate_story_image(
    post: PostContent,
    output_path: str | Path,
    theme: str = "night_stars",
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1920,
) -> Path:
    """Render a 9:16 (1080x1920) Facebook Story card to a PNG file."""
    html_content = render_story_html(post=post, theme=theme, branding=branding)
    return _render_html_to_png(
        html_content=html_content,
        output_path=output_path,
        template_dir=STORY_TEMPLATE_PATH.parent,
        width=width,
        height=height,
        prefix="_render_story_",
    )


def build_default_carousel_slides(post: PostContent) -> list[dict[str, str]]:
    """Build a 3-slide carousel breakdown from a PostContent item."""
    slide1: dict[str, str] = {
        "title_ar": post.question_ar,
        "title_en": post.question_en,
        "arabic_text": post.arabic_text,
        "english_text": post.english_text,
        "reference_ar": post.reference_ar,
        "reference_en": post.reference_en,
    }

    if post.tafsir_ar or post.tafsir_en:
        if post.content_type == "quran":
            title_ar = post.tafsir_source_ar.strip() or "تفسير ابن كثير"
            title_en = post.tafsir_source_en.strip() or "Tafsir Ibn Kathir"
            slide2_ar = post.tafsir_ar
            slide2_en = post.tafsir_en
        else:
            title_ar = post.tafsir_source_ar.strip() or "التفسير والفائدة"
            title_en = post.tafsir_source_en.strip() or "Explanation & Reflection"
            slide2_ar = post.tafsir_ar or post.arabic_text
            slide2_en = post.tafsir_en or post.english_text

        slide2 = {
            "title_ar": title_ar,
            "title_en": title_en,
            "title_layout": "inline",
            "arabic_text": slide2_ar,
            "english_text": slide2_en,
            "reference_ar": post.reference_ar,
            "reference_en": post.reference_en,
        }
    else:
        slide2 = {
            "title_ar": "تدبّر وتأمّل",
            "title_en": "Key Reflection",
            "arabic_text": post.arabic_text,
            "english_text": post.english_text,
            "reference_ar": post.reference_ar,
            "reference_en": post.reference_en,
        }

    slide3 = {
        "title_ar": "المصدر والمرجع",
        "title_en": "Source & Takeaway",
        "arabic_text": post.reference_ar,
        "english_text": (
            f"{post.reference_en}"
            + (f" — {post.source_url}" if post.source_url else "")
        ),
        "reference_ar": "شاركها مع من تحب",
        "reference_en": "Save & Share for Continuous Reward",
    }

    return [slide1, slide2, slide3]


def render_carousel_slide_html(
    slide: dict[str, str],
    theme: str,
    branding: str,
    slide_index: int,
    total_slides: int,
    series_badge: str = "",
) -> str:
    """Populate the 4:5 carousel slide HTML template with escaped bilingual content."""
    template = _read_template(CAROUSEL_TEMPLATE_PATH)

    title_ar = str(slide.get("title_ar", "") or "").strip()
    title_en = str(slide.get("title_en", "") or "").strip()
    source_ar = str(slide.get("source_ar", "") or "").strip()
    source_en = str(slide.get("source_en", "") or "").strip()
    inline = str(slide.get("title_layout", "") or "").strip() == "inline"
    title_block = ""
    if inline and (title_ar or title_en) and not (source_ar or source_en):
        inline_parts: list[str] = []
        if title_en:
            inline_parts.append(f'<span class="slide-title-en" dir="ltr">{html.escape(title_en)}</span>')
        if title_ar and title_en:
            inline_parts.append('<span class="slide-title-sep" aria-hidden="true">•</span>')
        if title_ar:
            inline_parts.append(f'<span class="slide-title-ar" dir="rtl">{html.escape(title_ar)}</span>')
        title_block = '<div class="slide-title-block slide-title-inline">' + "".join(inline_parts) + "</div>"
    elif title_ar or title_en or source_ar or source_en:
        title_parts: list[str] = []
        if title_ar:
            title_parts.append(f'<div class="slide-title-ar">{html.escape(title_ar)}</div>')
        if title_en:
            title_parts.append(f'<div class="slide-title-en">{html.escape(title_en)}</div>')
        if source_ar or source_en:
            if title_ar or title_en:
                title_parts.append('<div class="slide-source-divider"></div>')
            if source_ar:
                title_parts.append(f'<div class="slide-source-ar">{html.escape(source_ar)}</div>')
            if source_en:
                title_parts.append(f'<div class="slide-source-en">{html.escape(source_en)}</div>')
        title_block = '<div class="slide-title-block">' + "".join(title_parts) + "</div>"

    ar_text = str(slide.get("arabic_text", "") or "")
    en_text = str(slide.get("english_text", "") or "")
    has_ar = bool(ar_text.strip())
    has_en = bool(en_text.strip())
    arabic_block = (
        f'<p class="arabic-text" id="arabic-text" style="font-size: {_compute_arabic_font_size(ar_text)}px;">'
        f"{html.escape(ar_text)}</p>"
        if has_ar
        else ""
    )
    english_block = ""
    if has_en:
        divider = '<div class="divider"></div>\n      ' if has_ar else ""
        english_block = (
            f"{divider}"
            f'<p class="english-text" id="english-text" style="font-size: {_compute_english_font_size(en_text)}px;">'
            f"{html.escape(en_text)}</p>"
        )
    ref_ar = str(slide.get("reference_ar", "") or "")
    ref_en = str(slide.get("reference_en", "") or "")
    badge_text = series_badge.strip() or "DAILY GUIDANCE"

    replacements = {
        "{{THEME}}": html.escape(theme),
        "{{SERIES_BADGE}}": html.escape(badge_text),
        "{{SLIDE_INDICATOR}}": f"{slide_index}/{total_slides}",
        "{{SLIDE_TITLE_BLOCK}}": title_block,
        "{{ARABIC_BLOCK}}": arabic_block,
        "{{ENGLISH_BLOCK}}": english_block,
        "{{REF_AR}}": html.escape(ref_ar),
        "{{REF_EN}}": html.escape(ref_en),
        "{{BRANDING}}": html.escape(branding),
    }

    rendered = template
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered


def generate_carousel_images(
    post: PostContent,
    output_dir: str | Path,
    slides: list[dict[str, str]] | None = None,
    theme: str = "night_stars",
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1350,
) -> list[Path]:
    """Render a multi-slide 4:5 (1080x1350) carousel to PNG files in output_dir."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    resolved_slides = slides if slides else build_default_carousel_slides(post)
    total_slides = len(resolved_slides)

    series_label = str(getattr(post, "series_label", "") or "").strip()
    if not series_label:
        badge_ar, badge_en = _BADGES.get(post.content_type, _BADGES["hadith"])
        series_label = f"{badge_ar} • {badge_en}"

    _cleanup_stale_render_files(CAROUSEL_TEMPLATE_PATH.parent)
    slide_paths: list[Path] = []
    browser = get_browser()
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
    try:
        for idx, slide in enumerate(resolved_slides, start=1):
            html_content = render_carousel_slide_html(
                slide=slide,
                theme=theme,
                branding=branding,
                slide_index=idx,
                total_slides=total_slides,
                series_badge=series_label,
            )
            tmp_file = tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=CAROUSEL_TEMPLATE_PATH.parent,
                prefix="_render_carousel_",
                suffix=".html",
                delete=False,
            )
            tmp_path = Path(tmp_file.name)
            try:
                tmp_file.write(html_content)
                tmp_file.close()
                page.goto(tmp_path.as_uri(), wait_until="load")
                page.evaluate("() => document.fonts.ready")
                slide_path = out_dir / f"slide_{idx:02d}.png"
                page.screenshot(path=str(slide_path), type="png")
                slide_paths.append(slide_path)
            finally:
                tmp_path.unlink(missing_ok=True)
    finally:
        page.close()

    return slide_paths
