"""Tests for lazy image rendering and fallback behavior in src.main."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from src.main import run_pipeline
from src.models import AppConfig, ContentConfig, PathsConfig, PostContent


def _sample_post() -> PostContent:
    return PostContent(
        id="hadith:bukhari:1",
        content_type="hadith",
        arabic_text="إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
        english_text="Actions are but by intentions.",
        reference_ar="صحيح البخاري • 1",
        reference_en="Sahih al-Bukhari • 1",
    )


def test_run_pipeline_skips_static_image_when_video_succeeds(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="always",
            enable_calendar_awareness=False,
        ),
        paths=PathsConfig(
            state_file=str(tmp_path / "state.json"),
            output_image=str(tmp_path / "out.png"),
            output_video=str(tmp_path / "out.mp4"),
            output_caption=str(tmp_path / "out.txt"),
        ),
    )
    video_file = tmp_path / "out.mp4"
    video_file.write_bytes(b"mp4")

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=_sample_post()),
        patch("src.main.generate_content_video", return_value=video_file) as mock_vid,
        patch("src.main.generate_post_image") as mock_img,
        patch("src.main.publish_video_post", return_value={"dry_run": True}) as mock_pub_vid,
    ):
        summary = run_pipeline(dry_run=True)

    mock_vid.assert_called_once()
    mock_img.assert_not_called()
    mock_pub_vid.assert_called_once()
    assert summary["media_type"] == "video"
    assert summary["image_path"] is None


def test_run_pipeline_renders_static_image_on_video_fallback(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="always",
            enable_calendar_awareness=False,
        ),
        paths=PathsConfig(
            state_file=str(tmp_path / "state.json"),
            output_image=str(tmp_path / "out.png"),
            output_video=str(tmp_path / "out.mp4"),
            output_caption=str(tmp_path / "out.txt"),
        ),
    )
    img_file = tmp_path / "out.png"
    img_file.write_bytes(b"png")

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=_sample_post()),
        patch("src.main.generate_content_video", side_effect=RuntimeError("quota")),
        patch("src.main.generate_post_image", return_value=img_file) as mock_img,
        patch("src.main.publish_photo_post", return_value={"dry_run": True}) as mock_pub_img,
    ):
        summary = run_pipeline(dry_run=True)

    mock_img.assert_called_once()
    mock_pub_img.assert_called_once()
    assert summary["media_type"] == "photo"
    assert summary["image_path"] == str(img_file)
