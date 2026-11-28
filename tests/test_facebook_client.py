"""Unit tests for Facebook Graph API publisher and caption formatting."""

from __future__ import annotations

import pytest
import responses

from src.facebook_client import format_caption, publish_photo_post, publish_video_post
from src.models import PostContent


def _sample_post() -> PostContent:
    return PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا",
        english_text="For indeed, with hardship [will be] ease.",
        reference_ar="سورة الشرح - آية ٥",
        reference_en="Surah Ash-Sharh (94:5)",
        source_url="https://quran.com/94/5",
    )


def test_format_caption_contains_bilingual_fields():
    caption = format_caption(_sample_post())
    assert "فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا" in caption
    assert "For indeed, with hardship [will be] ease." in caption
    assert "Surah Ash-Sharh (94:5)" in caption
    assert "التفسير الميسر" not in caption
    assert "Tafsir Ibn Kathir" not in caption


def test_format_caption_quran_with_tafsir():
    post = _sample_post().model_copy(
        update={
            "tafsir_ar": "فإن مع الشدة يسرًا، ومع الضيق فرجًا.",
            "tafsir_en": "Allah promises that with every hardship comes ease.",
        }
    )
    caption = format_caption(post)
    assert "📜 التفسير الميسر:" in caption
    assert "فإن مع الشدة يسرًا، ومع الضيق فرجًا." in caption
    assert "📖 Tafsir Ibn Kathir:" in caption
    assert "Allah promises that with every hardship comes ease." in caption


def test_format_caption_misconception():
    post = PostContent(
        id="misconception:islamqa:1",
        content_type="misconception",
        question_ar="هل يجوز التأخير في قضاء رمضان؟",
        question_en="Is it permissible to delay making up missed Ramadan fasts?",
        arabic_text="الأصل المبادرة بقضاء رمضان قبل دخول رمضان التالي.",
        english_text="One should make up missed Ramadan fasts before the next Ramadan arrives.",
        reference_ar="سورة البقرة - آية ١٨٤ | فتاوى اللجنة الدائمة",
        reference_en="Surah Al-Baqara (2:184) | Al-Lajnah al-Daimah",
        source_url="https://islamqa.info/en/answers/26865",
    )
    caption = format_caption(post)
    assert "💡 تصحيح المفاهيم | Islamic Q&A & Clarification" in caption
    assert "❓ السؤال: هل يجوز التأخير في قضاء رمضان؟" in caption
    assert "❓ Question: Is it permissible to delay making up missed Ramadan fasts?" in caption
    assert "✅ الجواب:" in caption
    assert "✅ Verified Answer:" in caption
    assert "Surah Al-Baqara (2:184)" in caption
    assert "🔗 https://islamqa.info/en/answers/26865" in caption
    assert "#IslamicQA" in caption


def test_format_caption_dua():
    dua_post = PostContent(
        id="dua:morning:1",
        content_type="dua",
        arabic_text="أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ",
        english_text="We have reached the morning and at this very time all sovereignty belongs to Allah.",
        reference_ar="أذكار الصباح - صحيح مسلم",
        reference_en="Morning Adhkar - Sahih Muslim (2723)",
    )
    caption = format_caption(dua_post)
    assert "🤲 أذكار وأدعية | Adhkar & Duas" in caption
    assert "أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ" in caption
    assert "#Dua #Adhkar #أذكار #Islam #DailyReminder" in caption


def test_format_caption_calendar():
    calendar_post = PostContent(
        id="calendar:2026-03-20",
        content_type="calendar",
        arabic_text="1 شوال 1447 هـ • عيد الفطر المبارك",
        english_text="1 Shawwal 1447 AH • Eid al-Fitr",
        reference_ar="التقويم الهجري • الدار البيضاء، المغرب",
        reference_en="Islamic Calendar • Casablanca, Morocco",
        source_url="https://habous.gov.ma",
        calendar_data={
            "hijri_ar": "1 شوال 1447 هـ",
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
    caption = format_caption(calendar_post)
    assert "📅 التقويم الهجري ومواقيت الصلاة | Islamic Calendar" in caption
    assert "1 Shawwal 1447 AH" in caption
    assert "Fajr (الفجر): 05:05" in caption
    assert "Maghrib (المغرب): 18:45" in caption
    assert "Fasting Prohibited (Eid)" in caption
    assert "New Crescent (Hilal)" in caption
    assert "#IslamicCalendar #Hijri #Morocco #PrayerTimes #التقويم_الهجري" in caption


def test_publish_photo_post_dry_run(tmp_path):
    img = tmp_path / "card.png"
    img.write_bytes(b"fake-png")
    cap_out = tmp_path / "caption.txt"

    result = publish_photo_post(
        page_id="",
        access_token="",
        image_path=img,
        caption="Test caption",
        dry_run=True,
        caption_output_path=cap_out,
    )
    assert result["dry_run"] is True
    assert cap_out.read_text(encoding="utf-8") == "Test caption"


@responses.activate
def test_publish_photo_post_live_mock(tmp_path):
    img = tmp_path / "card.png"
    img.write_bytes(b"fake-png")

    responses.add(
        responses.POST,
        "https://graph.facebook.com/v21.0/123456/photos",
        json={"id": "999", "post_id": "123456_999"},
        status=200,
    )

    result = publish_photo_post(
        page_id="123456",
        access_token="secret-token",
        image_path=img,
        caption="Hello",
        dry_run=False,
    )
    assert result["id"] == "999"


def test_publish_video_post_dry_run(tmp_path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"fake-mp4")
    cap_out = tmp_path / "caption.txt"

    result = publish_video_post(
        page_id="",
        access_token="",
        video_path=vid,
        caption="Video test caption",
        dry_run=True,
        caption_output_path=cap_out,
    )
    assert result == {
        "dry_run": True,
        "video_path": str(vid),
        "caption_preview": "Video test caption",
    }
    assert cap_out.read_text(encoding="utf-8") == "Video test caption"


@responses.activate
def test_publish_video_post_live_mock(tmp_path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"fake-mp4")

    responses.add(
        responses.POST,
        "https://graph-video.facebook.com/v21.0/123456/videos",
        json={"id": "888"},
        status=200,
    )

    result = publish_video_post(
        page_id="123456",
        access_token="secret-token",
        video_path=vid,
        caption="Video hello",
        dry_run=False,
    )
    assert result["id"] == "888"


@responses.activate
def test_publish_video_post_error_raises(tmp_path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"fake-mp4")

    responses.add(
        responses.POST,
        "https://graph-video.facebook.com/v21.0/123456/videos",
        json={"error": {"message": "Invalid token"}},
        status=400,
    )

    with pytest.raises(RuntimeError, match="Facebook Graph API error \\(400\\)"):
        publish_video_post(
            page_id="123456",
            access_token="bad-token",
            video_path=vid,
            caption="Video hello",
            dry_run=False,
        )
