"""Integration test for Playwright bilingual image card rendering."""

from __future__ import annotations

import inspect
import struct

import pytest

from src.image_generator import (
    CAROUSEL_TEMPLATE_PATH,
    STORY_TEMPLATE_PATH,
    THEMES,
    VIDEO_TEMPLATE_PATH,
    build_default_carousel_slides,
    generate_carousel_images,
    generate_post_image,
    generate_story_image,
    generate_video_highlight_frames,
    render_card_html,
    render_carousel_slide_html,
    render_story_html,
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
        assert '<div class="badge">' not in rendered_html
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


@pytest.mark.parametrize("theme", ["night_stars", "meadow_dawn", "rose_dusk"])
def test_generate_story_image_renders_9_16_and_safe_zones(tmp_path, theme):
    story_template = STORY_TEMPLATE_PATH.read_text(encoding="utf-8")
    assert "1080px" in story_template
    assert "1920px" in story_template
    assert "padding: 250px 66px 280px" in story_template

    posts = [
        PostContent(
            id="dua:morning:1",
            content_type="dua",
            arabic_text="أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ",
            english_text="We have reached the morning and at this very time all sovereignty belongs to Allah.",
            reference_ar="أذكار الصباح",
            reference_en="Morning Adhkar • Hisn al-Muslim",
            occasion_tag="morning_adhkar",
        ),
        _calendar_post(),
    ]

    for idx, post in enumerate(posts):
        rendered_html = render_story_html(
            post=post,
            theme=theme,
            branding="Daily Guidance • هداية يومية",
        )
        assert f'data-theme="{theme}"' in rendered_html
        out_path = tmp_path / f"story_{idx}_{theme}.png"
        result = generate_story_image(post=post, output_path=out_path, theme=theme)
        assert result.exists()
        assert result.stat().st_size > 10_000
        assert _read_png_dimensions(result) == (1080, 1920)


def test_generate_carousel_images_renders_4_5_with_indicators(tmp_path):
    carousel_template = CAROUSEL_TEMPLATE_PATH.read_text(encoding="utf-8")
    assert '<div class="badge">' not in carousel_template
    assert "{{SLIDE_INDICATOR}}" in carousel_template
    assert "scrollHeight > card.clientHeight" in carousel_template

    post = PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ الْعُسْرِ يُسْرًا",
        english_text="For indeed, with hardship will be ease. Indeed, with hardship will be ease.",
        reference_ar="سورة الشرح - آية ٥-٦",
        reference_en="Surah Ash-Sharh 94:5-6",
        tafsir_ar="تكرار البشارة بأن مع كل ضيق فرجاً ويسراً قريباً.",
        tafsir_en="Allah repeats the promise twice: ease accompanies hardship, never trailing behind it.",
        source_url="https://quran.com/94/5",
    )

    slides = generate_carousel_images(
        post=post,
        output_dir=tmp_path / "carousel",
        theme="ocean_calm",
    )
    assert len(slides) == 3
    for idx, slide_path in enumerate(slides, start=1):
        assert slide_path.name == f"slide_{idx:02d}.png"
        assert slide_path.exists()
        assert slide_path.stat().st_size > 10_000
        assert _read_png_dimensions(slide_path) == (1080, 1350)

    html_slide_1 = render_carousel_slide_html(
        slide={
            "arabic_text": post.arabic_text,
            "english_text": post.english_text,
            "reference_ar": post.reference_ar,
            "reference_en": post.reference_en,
        },
        theme="ocean_calm",
        branding="Daily Guidance • هداية يومية",
        slide_index=1,
        total_slides=3,
        series_badge="Reflections • تدبر",
    )
    assert '<div class="badge">' not in html_slide_1
    assert "1/3" in html_slide_1


def test_quran_carousel_slide_2_shows_ibn_kathir_source_attribution():
    post = PostContent(
        id="quran:2:136",
        content_type="quran",
        arabic_text="قُولُوا آمَنَّا بِاللَّهِ",
        english_text="Say, We have believed in Allah.",
        reference_ar="سورة البقرة - آية ١٣٦",
        reference_en="Surah Al-Baqarah 2:136",
        tafsir_ar="أرشد الله تعالى عباده المؤمنين إلى الإيمان بما أنزل إليهم.",
        tafsir_en="Allah directs the believers to affirm faith in what was revealed to them.",
        tafsir_source_ar="تفسير ابن كثير",
        tafsir_source_en="Tafsir Ibn Kathir",
        source_url="https://quran.com/2/136",
    )

    slides = build_default_carousel_slides(post)
    assert len(slides) == 3
    slide2 = slides[1]
    assert slide2["title_layout"] == "inline"
    assert slide2["title_ar"] == "تفسير ابن كثير"
    assert slide2["title_en"] == "Tafsir Ibn Kathir"
    assert "source_ar" not in slide2
    assert "source_en" not in slide2
    assert slide2["arabic_text"] == post.tafsir_ar
    assert slide2["english_text"] == post.tafsir_en

    rendered = render_carousel_slide_html(
        slide=slide2,
        theme="night_stars",
        branding="Daily Guidance • هداية يومية",
        slide_index=2,
        total_slides=3,
    )
    assert "slide-title-inline" in rendered
    assert '<span class="slide-title-en" dir="ltr">Tafsir Ibn Kathir</span>' in rendered
    assert '<span class="slide-title-sep" aria-hidden="true">•</span>' in rendered
    assert '<span class="slide-title-ar" dir="rtl">تفسير ابن كثير</span>' in rendered
    assert rendered.index("Tafsir Ibn Kathir") < rendered.index("تفسير ابن كثير")
    assert "التفسير والفائدة" not in rendered
    assert "Explanation &amp; Reflection" not in rendered
    assert "المصدر:" not in rendered
    assert "Source:" not in rendered
    assert 'id="arabic-text"' in rendered
    assert '<div class="divider"></div>' in rendered
    assert 'id="english-text"' in rendered


def test_quran_carousel_slide_2_without_tafsir_en_omits_english_block_and_fallback(tmp_path):
    post = PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا",
        english_text="VERSE_TRANSLATION_SHOULD_NOT_LEAK",
        reference_ar="سورة الشرح - آية ٥",
        reference_en="Surah Ash-Sharh 94:5",
        tafsir_ar="أخبر تعالى أن مع العسر يوجد اليسر.",
        tafsir_en="",
    )

    slides = build_default_carousel_slides(post)
    slide2 = slides[1]
    assert slide2["title_layout"] == "inline"
    assert slide2["title_ar"] == "تفسير ابن كثير"
    assert slide2["title_en"] == "Tafsir Ibn Kathir"
    assert slide2["english_text"] == ""
    assert "VERSE_TRANSLATION_SHOULD_NOT_LEAK" not in slide2["english_text"]

    rendered = render_carousel_slide_html(
        slide=slide2,
        theme="ocean_calm",
        branding="Daily Guidance • هداية يومية",
        slide_index=2,
        total_slides=3,
    )
    assert "slide-title-inline" in rendered
    assert "تفسير ابن كثير" in rendered
    assert "Tafsir Ibn Kathir" in rendered
    assert "التفسير والفائدة" not in rendered
    assert "المصدر:" not in rendered
    assert "Source:" not in rendered
    assert 'id="arabic-text"' in rendered
    assert '<div class="divider"></div>' not in rendered
    assert 'id="english-text"' not in rendered
    assert "VERSE_TRANSLATION_SHOULD_NOT_LEAK" not in rendered

    # Ensure fitCard() runs cleanly in Chromium without #english-text and produces valid PNGs
    out_paths = generate_carousel_images(
        post=post,
        output_dir=tmp_path / "quran_ar_only_carousel",
        theme="ocean_calm",
    )
    assert len(out_paths) == 3
    assert _read_png_dimensions(out_paths[1]) == (1080, 1350)


def test_quran_carousel_slide_2_without_tafsir_ar_omits_arabic_block_and_fallback(tmp_path):
    post = PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="VERSE_ARABIC_SHOULD_NOT_LEAK",
        english_text="For indeed, with hardship will be ease.",
        reference_ar="سورة الشرح - آية ٥",
        reference_en="Surah Ash-Sharh 94:5",
        tafsir_ar="",
        tafsir_en="Allah informs that with hardship comes ease.",
    )

    slides = build_default_carousel_slides(post)
    slide2 = slides[1]
    assert slide2["title_layout"] == "inline"
    assert slide2["title_ar"] == "تفسير ابن كثير"
    assert slide2["title_en"] == "Tafsir Ibn Kathir"
    assert slide2["arabic_text"] == ""
    assert "VERSE_ARABIC_SHOULD_NOT_LEAK" not in slide2["arabic_text"]

    rendered = render_carousel_slide_html(
        slide=slide2,
        theme="rose_dusk",
        branding="Daily Guidance • هداية يومية",
        slide_index=2,
        total_slides=3,
    )
    assert "slide-title-inline" in rendered
    assert "تفسير ابن كثير" in rendered
    assert "Tafsir Ibn Kathir" in rendered
    assert "التفسير والفائدة" not in rendered
    assert "المصدر:" not in rendered
    assert "Source:" not in rendered
    assert 'id="arabic-text"' not in rendered
    assert '<div class="divider"></div>' not in rendered
    assert 'id="english-text"' in rendered
    assert "VERSE_ARABIC_SHOULD_NOT_LEAK" not in rendered

    # Ensure fitCard() runs cleanly in Chromium without #arabic-text and produces valid PNGs
    out_paths = generate_carousel_images(
        post=post,
        output_dir=tmp_path / "quran_en_only_carousel",
        theme="rose_dusk",
    )
    assert len(out_paths) == 3
    assert _read_png_dimensions(out_paths[1]) == (1080, 1350)


def test_misconception_carousel_slide_2_shows_source_and_renders_pngs(tmp_path):
    post = _misconception_post().model_copy(
        update={
            "tafsir_ar": "يوضح التفسير أن الإيمان لا يصح بالإكراه.",
            "tafsir_en": "The explanation clarifies that genuine faith cannot be coerced.",
            "tafsir_source_ar": "مستفاد من التفسير الميسر",
            "tafsir_source_en": "Based on Tafsir Al-Muyassar",
        }
    )

    slides = build_default_carousel_slides(post)
    slide2 = slides[1]
    assert slide2["title_layout"] == "inline"
    assert slide2["title_ar"] == "مستفاد من التفسير الميسر"
    assert slide2["title_en"] == "Based on Tafsir Al-Muyassar"
    assert "source_ar" not in slide2
    assert "source_en" not in slide2

    rendered = render_carousel_slide_html(
        slide=slide2,
        theme="meadow_dawn",
        branding="Daily Guidance • هداية يومية",
        slide_index=2,
        total_slides=3,
    )
    assert "slide-title-inline" in rendered
    assert '<span class="slide-title-en" dir="ltr">Based on Tafsir Al-Muyassar</span>' in rendered
    assert '<span class="slide-title-sep" aria-hidden="true">•</span>' in rendered
    assert '<span class="slide-title-ar" dir="rtl">مستفاد من التفسير الميسر</span>' in rendered
    assert rendered.index("Based on Tafsir Al-Muyassar") < rendered.index("مستفاد من التفسير الميسر")
    assert "التفسير والفائدة" not in rendered
    assert "Explanation &amp; Reflection" not in rendered
    assert "المصدر:" not in rendered
    assert "Source:" not in rendered

    out_paths = generate_carousel_images(
        post=post,
        output_dir=tmp_path / "misconception_carousel",
        theme="meadow_dawn",
    )
    assert len(out_paths) == 3
    for idx, slide_path in enumerate(out_paths, start=1):
        assert slide_path.name == f"slide_{idx:02d}.png"
        assert slide_path.exists()
        assert slide_path.stat().st_size > 10_000
        assert _read_png_dimensions(slide_path) == (1080, 1350)


def test_card_and_misconception_support_optional_occasion_badge():
    plain_post = PostContent(
        id="quran:1:1",
        content_type="quran",
        arabic_text="بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
        english_text="In the name of Allah, the Entirely Merciful, the Especially Merciful.",
        reference_ar="سورة الفاتحة - آية ١",
        reference_en="Surah Al-Fatihah 1:1",
    )
    plain_html = render_card_html(plain_post, theme="night_stars", branding="Daily Guidance")
    assert '<div class="meta-badge">' not in plain_html

    tagged_post = plain_post.model_copy(update={"occasion_tag": "jumuah_mubarak"})
    tagged_html = render_card_html(tagged_post, theme="night_stars", branding="Daily Guidance")
    assert '<div class="meta-badge">JUMUAH MUBARAK</div>' in tagged_html

    misc_tagged = _misconception_post().model_copy(update={"occasion_tag": "ramadan_series"})
    misc_html = render_card_html(misc_tagged, theme="night_stars", branding="Daily Guidance")
    assert '<div class="meta-badge">RAMADAN SERIES</div>' in misc_html


def test_calendar_card_avoids_hardcoded_gmt_plus_1_and_morocco_strings():
    post = PostContent(
        id="calendar:2026-05-01",
        content_type="calendar",
        arabic_text="١٤ ذو القعدة ١٤٤٧ هـ",
        english_text="14 Dhul Qi'dah 1447 AH",
        reference_ar="التقويم الهجري • لندن",
        reference_en="Islamic Calendar • London, UK",
        calendar_data={
            "hijri_ar": "١٤ ذو القعدة ١٤٤٧ هـ",
            "hijri_en": "14 Dhul Qi'dah 1447 AH",
            "gregorian_ar": "الجمعة، 1 مايو 2026",
            "gregorian_en": "Friday, 1 May 2026",
            "local_time": "09:15",
            "timezone_label": "BST",
            "city": "London",
            "country": "United Kingdom",
            "country_ar": "المملكة المتحدة",
            "prayer_times": {
                "Fajr": "03:45",
                "Sunrise": "05:31",
                "Dhuhr": "13:02",
                "Asr": "17:08",
                "Maghrib": "20:26",
                "Isha": "22:02",
            },
        },
    )

    rendered = render_card_html(post, theme="golden_desert", branding="Daily Guidance")
    assert "(GMT+1)" not in rendered
    assert "Moroccan Prayer Times" not in rendered
    assert "ISLAMIC CALENDAR • MOROCCO" not in rendered
    assert "09:15 (BST)" in rendered
    assert "London Prayer Times" in rendered
    assert "ISLAMIC CALENDAR • UNITED KINGDOM" in rendered
