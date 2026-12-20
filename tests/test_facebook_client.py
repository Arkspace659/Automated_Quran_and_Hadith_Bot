"""Unit tests for Facebook Graph API publisher and caption formatting."""

from __future__ import annotations

import json
from urllib.parse import parse_qs

import pytest
import requests
import responses

from src.facebook_client import (
    DEFAULT_GRAPH_API_VERSION,
    FacebookGraphError,
    _request_with_retry,
    fetch_recent_posts,
    format_caption,
    publish_carousel_post,
    publish_photo_post,
    publish_photo_story,
    publish_reel_post,
    publish_video_post,
    publish_video_story,
)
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


def test_format_caption_dynamic_hashtags():
    post = _sample_post().model_copy(update={"occasion_tag": "friday_jumuah"})
    caption = format_caption(post)
    assert "#FridayJumuah" in caption

    # Simulate topic_tag attribute (even if PostContent doesn't declare it yet)
    object.__setattr__(post, "topic_tag", "patience_gratitude")
    caption2 = format_caption(post)
    assert "#FridayJumuah" in caption2
    assert "#PatienceGratitude" in caption2

    # Deduplication against existing base hashtag
    dup_post = _sample_post().model_copy(update={"occasion_tag": "quran"})
    caption3 = format_caption(dup_post)
    assert caption3.lower().count("#quran") == 1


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


def test_format_caption_calendar_no_hardcoded_gmt():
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
    assert "GMT+1" not in caption
    assert "📍 Casablanca, Morocco (08:30)" in caption

    # When timezone_label is explicitly provided, it is rendered
    calendar_post_tz = calendar_post.model_copy(
        update={
            "calendar_data": {
                **(calendar_post.calendar_data or {}),
                "timezone_label": "GMT",
            }
        }
    )
    assert "📍 Casablanca, Morocco (08:30 GMT)" in format_caption(calendar_post_tz)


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
def test_publish_photo_post_live_mock_and_bearer_header(tmp_path):
    img = tmp_path / "card.png"
    img.write_bytes(b"fake-png")

    responses.add(
        responses.POST,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/photos",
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
    assert responses.calls[0].request.headers["Authorization"] == "Bearer secret-token"


@responses.activate
def test_publish_photo_post_custom_api_version(tmp_path):
    img = tmp_path / "card.png"
    img.write_bytes(b"fake-png")

    responses.add(
        responses.POST,
        "https://graph.facebook.com/v24.0/123456/photos",
        json={"id": "777"},
        status=200,
    )

    result = publish_photo_post(
        page_id="123456",
        access_token="secret-token",
        image_path=img,
        caption="Custom version",
        dry_run=False,
        api_version="v24.0",
    )
    assert result["id"] == "777"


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
        f"https://graph-video.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/videos",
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
def test_publish_video_post_error_190_parsing(tmp_path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"fake-mp4")

    responses.add(
        responses.POST,
        f"https://graph-video.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/videos",
        json={
            "error": {
                "message": "Error validating access token: Session has expired.",
                "type": "OAuthException",
                "code": 190,
                "error_subcode": 463,
                "fbtrace_id": "AbCdEf123",
            }
        },
        status=400,
    )

    with pytest.raises(FacebookGraphError, match="code=190, subcode=463") as exc_info:
        publish_video_post(
            page_id="123456",
            access_token="bad-token",
            video_path=vid,
            caption="Video hello",
            dry_run=False,
        )

    err = exc_info.value
    assert err.status_code == 400
    assert err.error_code == 190
    assert err.error_subcode == 463
    assert err.fbtrace_id == "AbCdEf123"
    assert err.is_token_error is True


@responses.activate
def test_request_with_retry_5xx_then_success(monkeypatch):
    sleeps: list[float] = []
    monkeypatch.setattr("src.facebook_client.time.sleep", sleeps.append)

    url = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123/feed"
    responses.add(responses.POST, url, json={"error": {"message": "Temp"}}, status=503)
    responses.add(responses.POST, url, json={"error": {"message": "Temp2"}}, status=500)
    responses.add(responses.POST, url, json={"id": "ok-1"}, status=200)

    resp = _request_with_retry("POST", url, max_retries=3, backoff_base=0.5)
    assert resp.json()["id"] == "ok-1"
    assert sleeps == [0.5, 1.0]


@responses.activate
def test_request_with_retry_timeout_exhausted(monkeypatch):
    sleeps: list[float] = []
    monkeypatch.setattr("src.facebook_client.time.sleep", sleeps.append)

    url = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123/feed"
    responses.add(responses.POST, url, body=requests.Timeout("timed out"))
    responses.add(responses.POST, url, body=requests.Timeout("timed out"))

    with pytest.raises(FacebookGraphError, match="failed after 2 attempts"):
        _request_with_retry("POST", url, max_retries=2, backoff_base=0.25)
    assert sleeps == [0.25]


def test_publish_reel_post_dry_run(tmp_path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"fake-reel")
    cap_out = tmp_path / "reel_caption.txt"

    result = publish_reel_post(
        page_id="",
        video_path=vid,
        caption="Reel caption",
        access_token="",
        dry_run=True,
        caption_output_path=cap_out,
    )
    assert result["dry_run"] is True
    assert result["post_format"] == "reel"
    assert cap_out.read_text(encoding="utf-8") == "Reel caption"


@responses.activate
def test_publish_reel_post_live_3_phase(tmp_path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"reel-bytes-12345")

    reels_url = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/video_reels"
    rupload_url = f"https://rupload.facebook.com/video-upload/{DEFAULT_GRAPH_API_VERSION}/vid_42"

    responses.add(
        responses.POST,
        reels_url,
        json={"video_id": "vid_42", "upload_url": rupload_url},
        status=200,
    )
    responses.add(
        responses.POST,
        rupload_url,
        json={"success": True},
        status=200,
    )
    responses.add(
        responses.POST,
        reels_url,
        json={"success": True, "post_id": "123456_vid_42"},
        status=200,
    )

    result = publish_reel_post(
        page_id="123456",
        video_path=vid,
        caption="My Reel",
        access_token="tok-123",
        dry_run=False,
    )
    assert result["success"] is True
    assert result["video_id"] == "vid_42"

    assert len(responses.calls) == 3
    start_body = parse_qs(responses.calls[0].request.body)
    assert start_body["upload_phase"] == ["start"]
    assert responses.calls[0].request.headers["Authorization"] == "Bearer tok-123"

    assert responses.calls[1].request.headers["offset"] == "0"
    assert responses.calls[1].request.headers["file_size"] == str(len(b"reel-bytes-12345"))
    assert responses.calls[1].request.body == b"reel-bytes-12345"

    finish_body = parse_qs(responses.calls[2].request.body)
    assert finish_body["upload_phase"] == ["finish"]
    assert finish_body["video_id"] == ["vid_42"]
    assert finish_body["video_state"] == ["PUBLISHED"]
    assert finish_body["description"] == ["My Reel"]


def test_publish_photo_story_dry_run(tmp_path):
    img = tmp_path / "story.png"
    img.write_bytes(b"story-png")
    res = publish_photo_story("123", img, "", dry_run=True)
    assert res == {"dry_run": True, "image_path": str(img), "post_format": "photo_story"}


@responses.activate
def test_publish_photo_story_live(tmp_path):
    img = tmp_path / "story.png"
    img.write_bytes(b"story-png")

    responses.add(
        responses.POST,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/photos",
        json={"id": "photo_555"},
        status=200,
    )
    responses.add(
        responses.POST,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/photo_stories",
        json={"success": True, "post_id": "123456_555"},
        status=200,
    )

    res = publish_photo_story("123456", img, "tok-story", dry_run=False)
    assert res["success"] is True
    story_body = parse_qs(responses.calls[1].request.body)
    assert story_body["photo_id"] == ["photo_555"]


def test_publish_video_story_dry_run(tmp_path):
    vid = tmp_path / "story.mp4"
    vid.write_bytes(b"story-mp4")
    res = publish_video_story("123", vid, "", dry_run=True)
    assert res == {"dry_run": True, "video_path": str(vid), "post_format": "video_story"}


@responses.activate
def test_publish_video_story_live(tmp_path):
    vid = tmp_path / "story.mp4"
    vid.write_bytes(b"story-video-bytes")

    stories_url = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/video_stories"
    rupload_url = f"https://rupload.facebook.com/video-upload/{DEFAULT_GRAPH_API_VERSION}/svid_99"

    responses.add(
        responses.POST,
        stories_url,
        json={"video_id": "svid_99", "upload_url": rupload_url},
        status=200,
    )
    responses.add(responses.POST, rupload_url, json={"success": True}, status=200)
    responses.add(
        responses.POST,
        stories_url,
        json={"success": True, "post_id": "123456_svid_99"},
        status=200,
    )

    res = publish_video_story("123456", vid, "tok-vstory", dry_run=False)
    assert res["success"] is True
    assert res["video_id"] == "svid_99"
    assert len(responses.calls) == 3


def test_publish_carousel_post_dry_run_and_empty(tmp_path):
    with pytest.raises(ValueError, match="at least one image"):
        publish_carousel_post("123", [], "cap", "tok", dry_run=True)

    imgs = [tmp_path / "s1.png", tmp_path / "s2.png"]
    for p in imgs:
        p.write_bytes(b"png")

    res = publish_carousel_post("123", imgs, "Carousel cap", "", dry_run=True)
    assert res["dry_run"] is True
    assert res["post_format"] == "carousel"
    assert len(res["image_paths"]) == 2


@responses.activate
def test_publish_carousel_post_live(tmp_path):
    imgs = [tmp_path / "s1.png", tmp_path / "s2.png", tmp_path / "s3.png"]
    for p in imgs:
        p.write_bytes(b"png")

    photos_url = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/photos"
    feed_url = f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/feed"

    for pid in ("p1", "p2", "p3"):
        responses.add(responses.POST, photos_url, json={"id": pid}, status=200)
    responses.add(responses.POST, feed_url, json={"id": "123456_carousel"}, status=200)

    res = publish_carousel_post(
        page_id="123456",
        image_paths=imgs,
        caption="Carousel caption",
        access_token="tok-car",
        dry_run=False,
    )
    assert res["id"] == "123456_carousel"
    assert len(responses.calls) == 4
    feed_payload = json.loads(responses.calls[3].request.body)
    assert feed_payload["message"] == "Carousel caption"
    assert feed_payload["attached_media"] == [
        {"media_fbid": "p1"},
        {"media_fbid": "p2"},
        {"media_fbid": "p3"},
    ]


def test_fetch_recent_posts_missing_credentials_returns_empty():
    assert fetch_recent_posts("", "tok") == []
    assert fetch_recent_posts("123456", "") == []


@responses.activate
def test_fetch_recent_posts_merges_dedups_and_filters_since():
    since_iso = "2026-12-20T08:00:00+00:00"
    # 2026-12-20T08:00:00Z = 1797753600; minus 60s skew buffer = 1797753540
    expected_since_ts = 1797753540

    responses.add(
        responses.GET,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/published_posts",
        json={
            "data": [
                {
                    "id": "p_photo",
                    "message": "Photo caption",
                    "created_time": "2026-12-20T08:05:00+0000",
                    "attachments": {"data": [{"type": "photo", "description": "fallback"}]},
                },
                {
                    "id": "p_carousel",
                    "message": "",
                    "created_time": "2026-12-20T08:10:00+0000",
                    "attachments": {"data": [{"type": "album", "description": "Carousel desc"}]},
                },
                {
                    "id": "shared_id",
                    "message": "",
                    "created_time": "2026-12-20T08:15:00+0000",
                    "attachments": {"data": [{"type": "photo"}]},
                },
                {
                    "id": "p_too_old",
                    "message": "Old post",
                    "created_time": "2026-12-20T07:58:00+0000",
                },
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/video_reels",
        json={
            "data": [
                {
                    "id": "shared_id",
                    "description": "Reel caption",
                    "created_time": "2026-12-20T08:15:00+0000",
                },
                {
                    "id": "r_within_skew",
                    "description": "Within skew buffer",
                    "created_time": "2026-12-20T07:59:30+0000",
                },
                {
                    "id": "r_old",
                    "description": "Before skew buffer",
                    "created_time": "2026-12-20T07:58:59+0000",
                },
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/videos",
        json={
            "data": [
                {
                    "id": "v_1",
                    "description": "Standard video",
                    "created_time": "2026-12-20T08:20:00+0000",
                },
                {
                    "id": "shared_id",
                    "description": "Video duplicate of reel",
                    "created_time": "2026-12-20T08:15:00+0000",
                },
            ]
        },
        status=200,
    )

    posts = fetch_recent_posts("123456", "tok-read", since=since_iso, limit=20)
    assert [p["id"] for p in posts] == [
        "r_within_skew",
        "p_photo",
        "p_carousel",
        "shared_id",
        "v_1",
    ]
    assert posts[0]["post_format"] == "reel"
    assert posts[1]["post_format"] == "photo"
    assert posts[1]["text"] == "Photo caption"
    assert posts[2]["post_format"] == "carousel"
    assert posts[2]["text"] == "Carousel desc"
    assert posts[3]["post_format"] == "reel"
    assert posts[3]["text"] == "Reel caption"
    assert posts[4]["post_format"] == "video"

    first_url = responses.calls[0].request.url
    assert f"since={expected_since_ts}" in first_url
    assert "limit=20" in first_url
    for call in responses.calls:
        assert call.request.headers["Authorization"] == "Bearer tok-read"


@responses.activate
def test_fetch_recent_posts_fail_open_single_edge_and_no_token_leak(capsys):
    secret = "super-secret-fb-token-xyz"
    responses.add(
        responses.GET,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/published_posts",
        json={
            "data": [
                {
                    "id": "ok_photo",
                    "message": "Still returned",
                    "created_time": "2026-12-20T09:00:00+0000",
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/video_reels",
        json={"error": {"message": f"Missing permission for {secret}", "code": 10}},
        status=403,
    )
    responses.add(
        responses.GET,
        f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/videos",
        json={"data": []},
        status=200,
    )

    posts = fetch_recent_posts("123456", secret)
    assert len(posts) == 1
    assert posts[0]["id"] == "ok_photo"

    out = capsys.readouterr().out
    assert "[WARN]" in out
    assert "video_reels" in out
    assert secret not in out
    assert "[REDACTED]" in out


@responses.activate
def test_fetch_recent_posts_all_edges_fail_returns_empty(capsys, monkeypatch):
    monkeypatch.setattr("src.facebook_client.time.sleep", lambda *_: None)
    secret = "tok-all-fail-999"
    for edge in ("published_posts", "video_reels", "videos"):
        responses.add(
            responses.GET,
            f"https://graph.facebook.com/{DEFAULT_GRAPH_API_VERSION}/123456/{edge}",
            json={"error": {"message": "Permission denied", "code": 200}},
            status=403,
        )

    assert fetch_recent_posts("123456", secret) == []
    out = capsys.readouterr().out
    assert out.count("[WARN]") == 3
    assert secret not in out
