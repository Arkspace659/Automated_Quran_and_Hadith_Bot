"""Integration test for Playwright bilingual image card rendering."""

from __future__ import annotations

import inspect
import struct

import pytest

from src.image_generator import (
    THEMES,
    VIDEO_TEMPLATE_PATH,
    generate_post_image,
    generate_video_highlight_frames,
    render_card_html,
    render_video_card_html,
    select_nature_mood,
    select_theme,
)
from src.models import DesignConfig, PostContent


def _read_png_dimensions(path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _calendar_post() -> PostContent:
    return PostContent(
        id="calendar:2026-03-20",
        content_type="calendar",
        arabic_text="١ شوال ١٤٤٧ هـ • عيد الفطر المبارك",
        english_text="1 Shawwal 1447 AH • Eid al-Fitr",
        reference_ar="التقويم الهجري • الدار البيضاء، المغرب",
        reference_en="Islamic Calendar • Casablanca, Morocco",
        source_url="https://habous.gov.ma",
        occasion_tag="eid_al_fitr",
        calendar_data={
            "hijri_ar": "١ شوال ١٤٤٧ هـ",
            "hijri_en": "1 Shawwal 1447 AH",
            "gregorian_ar": "الجمعة، 20 مارس 2026",
            "gregorian_en": "Friday, 20 March 2026",
            "morocco_time": "08:30",
            "city": "Casablanca",
            "country": "Morocco",
            "occasion_ar": "عيد الفطر المبارك",
            "occasion_en": "Eid al-Fitr",
            "fasting_ar": "يحرم الصيام (يوم عيد)",
            "fasting_en": "Fasting Prohibited (Eid)",
            "moon_phase_ar": "هلال أول الشهر",
            "moon_phase_en": "New Crescent (Hilal)",
            "upcoming_ar": "الأيام البيض بعد 12 يوماً",
            "upcoming_en": "Ayyam al-Bid (White Days) in 12 days",
            "prayer_times": {
                "Fajr": "05:05",
                "Sunrise": "06:30",
                "Dhuhr": "12:38",
                "Asr": "16:02",
                "Maghrib": "18:45",
                "Isha": "19:58",
            },
        },
    )


def test_themes_and_design_config_allow_all_five_themes():
    expected = ("night_stars", "ocean_calm", "meadow_dawn", "golden_desert", "rose_dusk")
    assert THEMES == expected
    assert DesignConfig(theme="rotate").theme == "rotate"
    for theme in expected:
        assert DesignConfig(theme=theme).theme == theme


def test_select_theme_rotates_across_all_five_themes():
    expected = ("night_stars", "ocean_calm", "meadow_dawn", "golden_desert", "rose_dusk")
    idx = -1
    seen = []
    for _ in range(len(expected) * 2):
        theme, idx = select_theme("rotate", idx)
        seen.append(theme)

    assert tuple(seen[:5]) == expected
    assert tuple(seen[5:]) == expected

    for expected_idx, theme_name in enumerate(expected):
        resolved, resolved_idx = select_theme(theme_name, 0)
        assert resolved == theme_name
        assert resolved_idx == expected_idx


@pytest.mark.parametrize(
    ("content_type", "theme"),
    [
        ("hadith", "night_stars"),
        ("quran", "ocean_calm"),
        ("dua", "meadow_dawn"),
        ("hadith", "golden_desert"),
        ("dua", "rose_dusk"),
    ],
)
def test_generate_post_image_renders_exact_dimensions(tmp_path, content_type, theme):
    samples = {
        "hadith": PostContent(
            id="hadith:bukhari:1",
            content_type="hadith",
            arabic_text="إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى",
            english_text="The reward of deeds depends upon the intentions and every person will get the reward according to what he has intended.",
            reference_ar="صحيح البخاري - حديث رقم ١",
            reference_en="Sahih al-Bukhari 1",
        ),
        "quran": PostContent(
            id="quran:94:5",
            content_type="quran",
            arabic_text="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا",
            english_text="For indeed, with hardship will be ease.",
            reference_ar="سورة الشرح - آية ٥",
            reference_en="Surah Ash-Sharh 94:5",
        ),
        "dua": PostContent(
            id="dua:1",
            content_type="dua",
            arabic_text="رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ",
            english_text="Our Lord, give us in this world that which is good and in the Hereafter that which is good and protect us from the punishment of the Fire.",
            reference_ar="أذكار وأدعية مأثورة",
            reference_en="Authentic Adhkar & Duas",
        ),
    }

    post = samples[content_type]
    rendered_html = render_card_html(post=post, theme=theme, branding="Daily Guidance • هداية يومية")
    assert f'data-theme="{theme}"' in rendered_html

    out_path = tmp_path / f"test_card_{content_type}_{theme}.png"
    rendered = generate_post_image(post=post, output_path=out_path, theme=theme)

    assert rendered.exists()
    assert rendered.stat().st_size > 10_000
    assert _read_png_dimensions(rendered) == (1080, 1350)


def _misconception_post() -> PostContent:
    return PostContent(
        id="misconception:1",
        content_type="misconception",
        question_ar="هل يُكره الإسلام الناس على اعتناقه؟",
        question_en="Does Islam force people to convert?",
        arabic_text="﴿لَا إِكْرَاهَ فِي الدِّينِ ۖ قَد تَّبَيَّنَ الرُّشْدُ مِنَ الْغَيِّ﴾ — الإيمان في الإسلام يقوم على القناعة والاختيار الحر.",
        english_text="\"There shall be no compulsion in [acceptance of] the religion. The right course has become clear from the wrong.\" Faith in Islam rests on sincere conviction, not coercion.",
        reference_ar="سورة البقرة - آية ٢٥٦",
        reference_en="Quran 2:256 (Al-Baqarah)",
        source_url="https://quran.com/2/256",
    )


def test_generate_calendar_post_image_renders_exact_dimensions(tmp_path):
    post = _calendar_post()
    for theme in THEMES:
        rendered_html = render_card_html(post=post, theme=theme, branding="Daily Guidance • هداية يومية")
        assert f'data-theme="{theme}"' in rendered_html

    out_path = tmp_path / "test_calendar_card.png"
    rendered = generate_post_image(post=post, output_path=out_path, theme="rose_dusk")

    assert rendered.exists()
    assert rendered.stat().st_size > 10_000
    assert _read_png_dimensions(rendered) == (1080, 1350)


def test_generate_misconception_post_image_renders_exact_dimensions(tmp_path):
    post = _misconception_post()
    for theme in THEMES:
        rendered_html = render_card_html(post=post, theme=theme, branding="Daily Guidance • هداية يومية")
        assert f'data-theme="{theme}"' in rendered_html
        assert "الرد على الشبهات" in rendered_html
        assert "CLARIFYING MISCONCEPTIONS" in rendered_html
        assert post.question_ar in rendered_html
        assert post.question_en in rendered_html

    out_path = tmp_path / "test_misconception_card.png"
    rendered = generate_post_image(post=post, output_path=out_path, theme="night_stars")

    assert rendered.exists()
    assert rendered.stat().st_size > 10_000
    assert _read_png_dimensions(rendered) == (1080, 1350)


def test_select_nature_mood_matches_keywords_and_defaults():
    def _post(en: str) -> PostContent:
        return PostContent(
            id="quran:1:1",
            content_type="quran",
            arabic_text="بِسْمِ اللَّهِ",
            english_text=en,
            reference_ar="سورة الفاتحة",
            reference_en="Surah Al-Fatihah 1:1",
        )

    assert select_nature_mood(_post("Beneath which rivers flow in peace.")) == "ocean_calm"
    assert select_nature_mood(_post("Gardens of paradise with green trees.")) == "meadow_dawn"
    assert select_nature_mood(_post("The sun rises over the mountain path.")) == "golden_desert"
    assert select_nature_mood(_post("By the night and the bright stars.")) == "night_stars"
    assert select_nature_mood(_post("Indeed, Allah is with the patient.")) == "night_stars"


def test_generate_video_highlight_frames_default_max_steps():
    sig = inspect.signature(generate_video_highlight_frames)
    assert sig.parameters["max_steps"].default == 64


def test_generate_video_highlight_frames_produces_valid_pngs(tmp_path):
    post = PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا",
        english_text="For indeed, with hardship will be ease.",
        reference_ar="سورة الشرح - آية ٥",
        reference_en="Surah Ash-Sharh 94:5",
    )

    frames = generate_video_highlight_frames(
        post=post,
        output_dir=tmp_path / "frames",
        max_steps=4,
    )

    assert len(frames) == 4
    for idx, frame in enumerate(frames):
        assert frame.name == f"frame_{idx:03d}.png"
        assert frame.exists()
        assert frame.stat().st_size > 10_000
        assert _read_png_dimensions(frame) == (1080, 1350)

    # Progressive word highlighting should change the rendered pixels between first and last frame
    assert frames[0].read_bytes() != frames[-1].read_bytes()


def test_render_video_card_html_wraps_misconception_question_and_answer_words():
    post = _misconception_post()
    rendered = render_video_card_html(
        post=post,
        mood="night_stars",
        branding="Daily Guidance • هداية يومية",
    )

    assert 'class="question-box"' in rendered
    assert 'class="q-ar-word"' in rendered
    assert 'class="q-en-word"' in rendered
    assert 'class="ar-word"' in rendered
    assert 'class="en-word"' in rendered


def test_misconception_video_highlights_question_before_answer(tmp_path):
    from src.browser_pool import get_browser

    post = _misconception_post()
    rendered = render_video_card_html(
        post=post,
        mood="night_stars",
        branding="Daily Guidance • هداية يومية",
    )

    html_file = VIDEO_TEMPLATE_PATH.parent / "_test_misconception_highlight.html"
    try:
        html_file.write_text(rendered, encoding="utf-8")
        browser = get_browser()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        try:
            page.goto(html_file.as_uri(), wait_until="load")

            counts = page.evaluate(
                """() => ({
                    qAr: document.querySelectorAll('.q-ar-word').length,
                    aAr: document.querySelectorAll('.ar-word').length,
                    qEn: document.querySelectorAll('.q-en-word').length,
                    aEn: document.querySelectorAll('.en-word').length,
                })"""
            )
            assert counts["qAr"] == len(post.question_ar.split())
            assert counts["aAr"] == len(post.arabic_text.split())
            assert counts["qEn"] == len(post.question_en.split())
            assert counts["aEn"] == len(post.english_text.split())

            # At mid-fraction where question words are covered, question is highlighted
            # while the answer is not yet fully highlighted.
            q_frac = max(
                counts["qAr"] / (counts["qAr"] + counts["aAr"]),
                counts["qEn"] / (counts["qEn"] + counts["aEn"]),
            )
            page.evaluate(f"window.setHighlightProgress({q_frac:.6f})")
            mid_state = page.evaluate(
                """() => ({
                    qArActive: document.querySelectorAll('.q-ar-word.active').length,
                    aArActive: document.querySelectorAll('.ar-word.active').length,
                    qEnActive: document.querySelectorAll('.q-en-word.active').length,
                    aEnActive: document.querySelectorAll('.en-word.active').length,
                })"""
            )
            assert mid_state["qArActive"] == counts["qAr"]
            assert mid_state["qEnActive"] == counts["qEn"]
            assert mid_state["aArActive"] < counts["aAr"]
            assert mid_state["aEnActive"] < counts["aEn"]

            # At 1.0, both question and answer are fully highlighted.
            page.evaluate("window.setHighlightProgress(1.0)")
            end_state = page.evaluate(
                """() => ({
                    qArActive: document.querySelectorAll('.q-ar-word.active').length,
                    aArActive: document.querySelectorAll('.ar-word.active').length,
                    qEnActive: document.querySelectorAll('.q-en-word.active').length,
                    aEnActive: document.querySelectorAll('.en-word.active').length,
                })"""
            )
            assert end_state["qArActive"] == counts["qAr"]
            assert end_state["aArActive"] == counts["aAr"]
            assert end_state["qEnActive"] == counts["qEn"]
            assert end_state["aEnActive"] == counts["aEn"]
        finally:
            page.close()
    finally:
        html_file.unlink(missing_ok=True)

    frames = generate_video_highlight_frames(
        post=post,
        output_dir=tmp_path / "misconception_frames",
        max_steps=6,
    )
    assert len(frames) == 6
    assert frames[0].read_bytes() != frames[2].read_bytes()
    assert frames[2].read_bytes() != frames[-1].read_bytes()


def test_generate_video_highlight_frames_supports_jpeg_format(tmp_path):
    post = PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا",
        english_text="For indeed, with hardship will be ease.",
        reference_ar="سورة الشرح - آية ٥",
        reference_en="Surah Ash-Sharh 94:5",
    )

    frames = generate_video_highlight_frames(
        post=post,
        output_dir=tmp_path / "jpeg_frames",
        max_steps=3,
        image_format="jpeg",
    )

    assert len(frames) == 3
    for idx, frame in enumerate(frames):
        assert frame.name == f"frame_{idx:03d}.jpg"
        assert frame.exists()
        assert frame.read_bytes().startswith(b"\xff\xd8\xff")
