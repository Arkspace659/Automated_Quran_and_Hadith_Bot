"""Unit tests for Facebook Graph API publisher and caption formatting."""

from __future__ import annotations

import responses

from src.facebook_client import format_caption, publish_photo_post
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
