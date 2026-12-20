"""Tests for lazy image rendering, rotation, carousels, stories, reels, and fallback in src.main."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest

from src.main import fetch_next_content, prepare_next_post, run_pipeline
from src.models import AppConfig, ContentConfig, FacebookConfig, PathsConfig, PostContent
from src.state import PublishState, load_prepared_post, load_state, save_state


@pytest.fixture(autouse=True)
def _isolate_dotenv_and_fb_creds(monkeypatch):
    """Prevent unit tests from loading real .env secrets or hitting live Facebook API."""
    monkeypatch.setattr("src.main.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.delenv("FB_PAGE_ID", raising=False)
    monkeypatch.delenv("FB_ACCESS_TOKEN", raising=False)


def _sample_post(
    content_type: str = "hadith",
    *,
    post_id: str = "hadith:bukhari:1",
    tafsir_ar: str = "",
    tafsir_en: str = "",
    topic_tag: str = "intentions",
) -> PostContent:
    return PostContent(
        id=post_id,
        content_type=content_type,  # type: ignore[arg-type]
        arabic_text="إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
        english_text="Actions are but by intentions.",
        reference_ar="صحيح البخاري • 1",
        reference_en="Sahih al-Bukhari • 1",
        tafsir_ar=tafsir_ar,
        tafsir_en=tafsir_en,
        topic_tag=topic_tag,
    )


def _make_paths(tmp_path: Path) -> PathsConfig:
    return PathsConfig(
        state_file=str(tmp_path / "state.json"),
        prepared_post_file=str(tmp_path / "prepared_post.json"),
        staged_output_dir=str(tmp_path / "staged"),
        output_image=str(tmp_path / "out.png"),
        output_video=str(tmp_path / "out.mp4"),
        output_caption=str(tmp_path / "out.txt"),
    )


def test_run_pipeline_skips_static_image_when_video_succeeds(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="quran_only",
            quran_video_mode="always",
            enable_calendar_awareness=False,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
    )
    video_file = tmp_path / "out.mp4"
    video_file.write_bytes(b"mp4")
    quran_post = _sample_post("quran", post_id="quran:1:1").model_copy(
        update={"audio_url": "https://example.com/1.mp3"}
    )

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=quran_post),
        patch("src.main.is_hyperframes_available", return_value=False),
        patch("src.main.generate_content_video", return_value=video_file) as mock_vid,
        patch("src.main.generate_post_image") as mock_img,
        patch("src.main.publish_video_post", return_value={"dry_run": True}) as mock_pub_vid,
    ):
        summary = run_pipeline(dry_run=True)

    mock_vid.assert_called_once()
    mock_img.assert_not_called()
    mock_pub_vid.assert_called_once()
    assert summary["media_type"] == "video"
    assert summary["post_format"] == "video"
    assert summary["image_path"] is None


def test_run_pipeline_renders_static_image_on_video_fallback(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="quran_only",
            quran_video_mode="always",
            enable_calendar_awareness=False,
            enable_stories=False,
            enable_carousels=False,
        ),
        paths=_make_paths(tmp_path),
    )
    img_file = tmp_path / "out.png"
    img_file.write_bytes(b"png")
    quran_post = _sample_post("quran", post_id="quran:1:1").model_copy(
        update={"audio_url": "https://example.com/1.mp3"}
    )

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=quran_post),
        patch("src.main.is_hyperframes_available", return_value=False),
        patch("src.main.generate_content_video", side_effect=RuntimeError("quota")),
        patch("src.main.generate_post_image", return_value=img_file) as mock_img,
        patch("src.main.publish_photo_post", return_value={"dry_run": True}) as mock_pub_img,
    ):
        summary = run_pipeline(dry_run=True)

    mock_img.assert_called_once()
    mock_pub_img.assert_called_once()
    assert summary["media_type"] == "photo"
    assert summary["post_format"] == "photo"
    assert summary["image_path"] == str(img_file)


def test_fetch_next_content_supports_rabbana_dua_and_seerah(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(enable_calendar_awareness=False),
        paths=_make_paths(tmp_path),
    )
    rabbana_post = _sample_post("rabbana_dua", post_id="rabbana:1", topic_tag="guidance")
    seerah_post = _sample_post("seerah", post_id="seerah:1", topic_tag="mercy")

    with (
        patch("src.main.fetch_rabbana_dua", return_value=rabbana_post) as mock_rab,
        patch("src.main.fetch_curated_seerah", return_value=seerah_post) as mock_see,
    ):
        res_rab = fetch_next_content("rabbana_dua", cfg, exclude_ids={"rabbana:0"})
        res_see = fetch_next_content(
            "seerah", cfg, exclude_ids={"seerah:0"}, recent_topics=["patience"]
        )

    mock_rab.assert_called_once_with(exclude_ids={"rabbana:0"})
    assert mock_see.call_args.kwargs["exclude_ids"] == {"seerah:0"}
    assert mock_see.call_args.kwargs["recent_topics"] == ["patience"]
    assert res_rab.id == "rabbana:1"
    assert res_see.id == "seerah:1"


def test_run_pipeline_carousel_flow_dry_run_and_live(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="diversified",
            misconception_video_mode="never",
            enable_calendar_awareness=False,
            enable_carousels=True,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
        facebook=FacebookConfig(api_version="v25.0"),
    )
    slides = [tmp_path / "carousel" / "slide_01.png", tmp_path / "carousel" / "slide_02.png"]
    post = _sample_post("seerah", post_id="seerah:7", topic_tag="patience")

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.choose_next_content_type", return_value="seerah") as mock_choose,
        patch("src.main.fetch_next_content", return_value=post),
        patch("src.main.should_use_video", return_value=False),
        patch("src.main.generate_carousel_images", return_value=slides) as mock_car,
        patch("src.main.generate_post_image") as mock_img,
        patch("src.main.publish_carousel_post", return_value={"id": "post_123"}) as mock_pub_car,
    ):
        summary_dry = run_pipeline(dry_run=True)
        summary_live = run_pipeline(dry_run=False)

    assert mock_choose.call_args.kwargs["now"] is not None
    assert isinstance(mock_choose.call_args.kwargs["now"], datetime)
    mock_img.assert_not_called()
    assert mock_car.call_count == 2
    assert mock_pub_car.call_count == 2
    assert mock_pub_car.call_args_list[0].kwargs["dry_run"] is True
    assert mock_pub_car.call_args_list[1].kwargs["dry_run"] is False
    assert mock_pub_car.call_args_list[1].kwargs["api_version"] == "v25.0"

    assert summary_dry["post_format"] == "carousel"
    assert summary_dry["carousel_paths"] == [str(p) for p in slides]
    assert summary_live["facebook_response"] == {"id": "post_123"}

    saved = load_state(cfg.paths.state_file)
    assert "seerah:7" in saved.published_ids
    assert saved.last_format == "carousel"
    assert "patience" in saved.recent_topics


def test_run_pipeline_quran_with_tafsir_uses_carousel_and_without_tafsir_uses_photo(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="quran_only",
            quran_video_mode="never",
            enable_calendar_awareness=False,
            enable_carousels=True,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
    )
    slides = [tmp_path / "carousel" / "slide_01.png"]
    img_file = tmp_path / "out.png"

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch(
            "src.main.fetch_next_content",
            return_value=_sample_post("quran", post_id="quran:2:255", tafsir_en="Tafsir note"),
        ),
        patch("src.main.generate_carousel_images", return_value=slides) as mock_car,
        patch("src.main.publish_carousel_post", return_value={"dry_run": True}) as mock_pub_car,
    ):
        s1 = run_pipeline(dry_run=True)

    assert s1["post_format"] == "carousel"
    mock_car.assert_called_once()
    mock_pub_car.assert_called_once()

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=_sample_post("quran", post_id="quran:1:1")),
        patch("src.main.generate_carousel_images") as mock_car2,
        patch("src.main.generate_post_image", return_value=img_file) as mock_img,
        patch("src.main.publish_photo_post", return_value={"dry_run": True}) as mock_pub_img,
    ):
        s2 = run_pipeline(dry_run=True)

    assert s2["post_format"] == "photo"
    mock_car2.assert_not_called()
    mock_img.assert_called_once()
    mock_pub_img.assert_called_once()


def test_run_pipeline_reel_when_hyperframes_available_and_fallback_when_unavailable(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="quran_only",
            quran_video_mode="always",
            enable_calendar_awareness=False,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
        facebook=FacebookConfig(api_version="v25.0"),
    )
    reel_file = tmp_path / "out_reel.mp4"
    video_file = tmp_path / "out.mp4"
    post = _sample_post("quran", post_id="quran:2:255", topic_tag="tawhid").model_copy(
        update={"audio_url": "https://example.com/2_255.mp3"}
    )

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=post),
        patch("src.main.is_hyperframes_available", return_value=True),
        patch("src.main.generate_hyperframes_reel", return_value=reel_file) as mock_reel,
        patch("src.main.generate_content_video") as mock_vid,
        patch("src.main.publish_reel_post", return_value={"video_id": "reel_1"}) as mock_pub_reel,
    ):
        summary_reel = run_pipeline(dry_run=False)

    mock_reel.assert_called_once()
    assert mock_reel.call_args.kwargs["style"] == "split_horizon"
    assert mock_reel.call_args.kwargs["min_duration"] == 40.0
    assert mock_reel.call_args.kwargs["max_duration"] == 60.0
    mock_vid.assert_not_called()
    mock_pub_reel.assert_called_once()
    assert summary_reel["post_format"] == "reel"
    assert summary_reel["media_type"] == "reel"
    assert summary_reel["video_path"] == str(reel_file)
    assert load_state(cfg.paths.state_file).last_format == "reel"

    # Now test graceful fallback when HyperFrames CLI is unavailable
    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=post),
        patch("src.main.is_hyperframes_available", return_value=False),
        patch("src.main.generate_hyperframes_reel") as mock_reel_skip,
        patch("src.main.generate_content_video", return_value=video_file) as mock_vid_fb,
        patch("src.main.publish_video_post", return_value={"dry_run": True}) as mock_pub_vid,
    ):
        summary_fb = run_pipeline(dry_run=True)

    mock_reel_skip.assert_not_called()
    mock_vid_fb.assert_called_once()
    mock_pub_vid.assert_called_once()
    assert summary_fb["post_format"] == "video"
    assert summary_fb["video_path"] == str(video_file)


def test_run_pipeline_hadith_uses_split_horizon_hyperframes_reel(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="always",
            enable_calendar_awareness=False,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
        facebook=FacebookConfig(api_version="v25.0"),
    )
    reel_file = tmp_path / "out_reel.mp4"
    post = _sample_post("hadith", post_id="hadith:bukhari:1", topic_tag="intentions")

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=post),
        patch("src.main.is_hyperframes_available", return_value=True),
        patch("src.main.generate_hyperframes_reel", return_value=reel_file) as mock_reel,
        patch("src.main.generate_content_video") as mock_vid,
        patch("src.main.publish_reel_post", return_value={"video_id": "reel_hadith_1"}) as mock_pub_reel,
    ):
        summary = run_pipeline(dry_run=False)

    mock_reel.assert_called_once()
    assert mock_reel.call_args.kwargs["style"] == "split_horizon"
    assert mock_reel.call_args.kwargs["min_duration"] == 40.0
    assert mock_reel.call_args.kwargs["max_duration"] == 60.0
    mock_vid.assert_not_called()
    mock_pub_reel.assert_called_once()
    assert summary["post_format"] == "reel"
    assert summary["media_type"] == "reel"
    saved = load_state(cfg.paths.state_file)
    assert saved.last_hadith_was_video is True
    assert saved.last_format == "reel"


def test_run_pipeline_calendar_and_misconception_stay_feed_while_dua_seerah_use_reels(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="diversified",
            hadith_video_mode="always",
            dua_video_mode="always",
            rabbana_dua_video_mode="always",
            seerah_video_mode="always",
            misconception_video_mode="always",
            enable_calendar_awareness=False,
            enable_carousels=True,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
    )
    img_file = tmp_path / "out.png"
    slides = [tmp_path / "carousel" / "slide_01.png"]
    reel_file = tmp_path / "out_reel.mp4"
    reel_file.write_bytes(b"mp4")

    for ctype in ("misconception", "calendar"):
        post = _sample_post(ctype, post_id=f"{ctype}:1")
        with (
            patch("src.main.AppConfig.from_yaml", return_value=cfg),
            patch("src.main.choose_next_content_type", return_value=ctype),
            patch("src.main.fetch_next_content", return_value=post),
            patch("src.main.generate_hyperframes_reel") as mock_reel,
            patch("src.main.generate_content_video") as mock_vid,
            patch("src.main.generate_carousel_images", return_value=slides),
            patch("src.main.generate_post_image", return_value=img_file),
            patch("src.main.publish_carousel_post", return_value={"dry_run": True}),
            patch("src.main.publish_photo_post", return_value={"dry_run": True}),
        ):
            summary = run_pipeline(dry_run=True)
        mock_reel.assert_not_called()
        mock_vid.assert_not_called()
        assert summary["post_format"] in ("photo", "carousel")

    for ctype in ("seerah", "rabbana_dua", "dua"):
        post = _sample_post(ctype, post_id=f"{ctype}:1")
        with (
            patch("src.main.AppConfig.from_yaml", return_value=cfg),
            patch("src.main.choose_next_content_type", return_value=ctype),
            patch("src.main.fetch_next_content", return_value=post),
            patch("src.main.is_hyperframes_available", return_value=True),
            patch("src.main.generate_hyperframes_reel", return_value=reel_file) as mock_reel,
            patch("src.main.publish_reel_post", return_value={"dry_run": True}) as mock_pub_reel,
        ):
            summary = run_pipeline(dry_run=True)
        mock_reel.assert_called_once()
        mock_pub_reel.assert_called_once()
        assert summary["post_format"] == "reel"


def test_run_pipeline_story_enabled_dry_run_and_live(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="never",
            enable_calendar_awareness=False,
            enable_stories=True,
        ),
        paths=_make_paths(tmp_path),
        facebook=FacebookConfig(api_version="v25.0"),
    )
    img_file = tmp_path / "out.png"
    story_file = tmp_path / "out_story.png"
    story_file.write_bytes(b"png")

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=_sample_post()),
        patch("src.main.generate_post_image", return_value=img_file),
        patch("src.main.publish_photo_post", return_value={"id": "feed_1"}),
        patch("src.main.generate_story_image", return_value=story_file) as mock_story_img,
        patch("src.main.publish_photo_story", return_value={"id": "story_1"}) as mock_pub_story,
    ):
        summary_dry = run_pipeline(dry_run=True)
        summary_live = run_pipeline(dry_run=False)

    assert mock_story_img.call_count == 2
    assert mock_pub_story.call_count == 2
    assert mock_pub_story.call_args_list[0].kwargs["dry_run"] is True
    assert mock_pub_story.call_args_list[1].kwargs["dry_run"] is False
    assert mock_pub_story.call_args_list[1].kwargs["api_version"] == "v25.0"
    assert summary_dry["story_path"] == str(story_file)
    assert summary_live["story_response"] == {"id": "story_1"}


def test_prepare_and_fast_path_publish_staged_reel(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="always",
            enable_calendar_awareness=False,
            enable_stories=True,
        ),
        paths=_make_paths(tmp_path),
        facebook=FacebookConfig(api_version="v25.0"),
    )
    staged_reel = tmp_path / "staged" / "staged_post_reel.mp4"
    staged_story = tmp_path / "staged" / "staged_post_story.png"
    post = _sample_post("hadith", post_id="hadith:bukhari:999")

    def _fake_reel(**kwargs):
        out = Path(kwargs["output_path"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b"rendered-reel-mp4")
        return out

    def _fake_story(**kwargs):
        out = Path(kwargs["output_path"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b"rendered-story-png")
        return out

    # Phase 1: Prepare pre-renders reel + story without publishing or mutating published_history
    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content", return_value=post) as mock_fetch,
        patch("src.main.is_hyperframes_available", return_value=True),
        patch("src.main.generate_hyperframes_reel", side_effect=_fake_reel) as mock_reel,
        patch("src.main.generate_story_image", side_effect=_fake_story),
        patch("src.main.publish_reel_post") as mock_pub,
    ):
        prep1 = prepare_next_post(lead_minutes=15)
        # Idempotent second call skips re-render
        prep2 = prepare_next_post(lead_minutes=15)

    assert prep1["prepared"] is True
    assert prep1["skipped"] is False
    assert prep1["post_format"] == "reel"
    assert prep2["skipped"] is True
    mock_fetch.assert_called_once()
    mock_reel.assert_called_once()
    mock_pub.assert_not_called()
    assert load_state(cfg.paths.state_file).published_ids == []
    assert load_prepared_post(cfg.paths.prepared_post_file) is not None
    assert staged_reel.is_file()
    assert staged_story.is_file()

    # Phase 2: Scheduled Publish consumes staged reel instantly without re-fetching or re-rendering
    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.fetch_next_content") as mock_fetch_pub,
        patch("src.main.generate_hyperframes_reel") as mock_reel_pub,
        patch("src.main.publish_reel_post", return_value={"video_id": "fb_reel_42"}) as mock_pub_reel,
        patch("src.main.publish_photo_story", return_value={"id": "fb_story_42"}) as mock_pub_story,
    ):
        pub = run_pipeline(dry_run=False)

    mock_fetch_pub.assert_not_called()
    mock_reel_pub.assert_not_called()
    mock_pub_reel.assert_called_once()
    mock_pub_story.assert_called_once()
    assert pub["used_prepared"] is True
    assert pub["post_format"] == "reel"
    assert pub["facebook_response"] == {"video_id": "fb_reel_42"}
    # Manifest cleared and publication persisted
    assert load_prepared_post(cfg.paths.prepared_post_file) is None
    saved = load_state(cfg.paths.state_file)
    assert "hadith:bukhari:999" in saved.published_ids
    assert saved.last_hadith_was_video is True


def test_run_pipeline_reconciles_live_before_selecting_and_skips_on_dry_run(tmp_path, monkeypatch):
    monkeypatch.setenv("FB_PAGE_ID", "123456")
    monkeypatch.setenv("FB_ACCESS_TOKEN", "live-token")
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="never",
            enable_calendar_awareness=False,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
        facebook=FacebookConfig(api_version="v25.0"),
    )
    img_file = tmp_path / "out.png"
    img_file.write_bytes(b"png")

    def _fake_reconcile(state, **kwargs):
        updated = state.model_copy(
            update={"published_ids": [*state.published_ids, "hadith:bukhari:1"]}
        )
        return updated, ["hadith:bukhari:1"]

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.reconcile_state_from_facebook", side_effect=_fake_reconcile) as mock_rec,
        patch(
            "src.main.fetch_next_content",
            return_value=_sample_post("hadith", post_id="hadith:bukhari:2"),
        ) as mock_fetch,
        patch("src.main.generate_post_image", return_value=img_file),
        patch("src.main.publish_photo_post", return_value={"id": "fb_2"}),
    ):
        run_pipeline(dry_run=False)

    mock_rec.assert_called_once()
    assert "hadith:bukhari:1" in mock_fetch.call_args.kwargs["exclude_ids"]
    saved = load_state(cfg.paths.state_file)
    assert "hadith:bukhari:1" in saved.published_ids
    assert "hadith:bukhari:2" in saved.published_ids

    # Dry-run MUST skip reconciliation even when credentials are present
    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.reconcile_state_from_facebook") as mock_rec_dry,
        patch(
            "src.main.fetch_next_content",
            return_value=_sample_post("hadith", post_id="hadith:bukhari:3"),
        ),
        patch("src.main.generate_post_image", return_value=img_file),
        patch("src.main.publish_photo_post", return_value={"dry_run": True}),
    ):
        run_pipeline(dry_run=True)

    mock_rec_dry.assert_not_called()


def test_prepare_next_post_reconciles_when_credentials_present(tmp_path, monkeypatch):
    monkeypatch.setenv("FB_PAGE_ID", "123456")
    monkeypatch.setenv("FB_ACCESS_TOKEN", "live-token")
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="never",
            enable_calendar_awareness=False,
            enable_stories=False,
        ),
        paths=_make_paths(tmp_path),
    )
    img_file = tmp_path / "staged" / "staged_post.png"

    def _fake_img(**kwargs):
        img_file.parent.mkdir(parents=True, exist_ok=True)
        img_file.write_bytes(b"png")
        return img_file

    def _fake_reconcile(state, **kwargs):
        updated = state.model_copy(
            update={"published_ids": [*state.published_ids, "hadith:bukhari:10"]}
        )
        return updated, ["hadith:bukhari:10"]

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch("src.main.reconcile_state_from_facebook", side_effect=_fake_reconcile) as mock_rec,
        patch(
            "src.main.fetch_next_content",
            return_value=_sample_post("hadith", post_id="hadith:bukhari:11"),
        ) as mock_fetch,
        patch("src.main.generate_post_image", side_effect=_fake_img),
    ):
        prepare_next_post(lead_minutes=15)

    mock_rec.assert_called_once()
    assert "hadith:bukhari:10" in mock_fetch.call_args.kwargs["exclude_ids"]
    assert "hadith:bukhari:10" in load_state(cfg.paths.state_file).published_ids


def test_run_pipeline_saves_state_before_story_upload(tmp_path):
    cfg = AppConfig(
        content=ContentConfig(
            mode="hadith_only",
            hadith_video_mode="never",
            enable_calendar_awareness=False,
            enable_stories=True,
        ),
        paths=_make_paths(tmp_path),
    )
    save_state(cfg.paths.state_file, PublishState(published_ids=["hadith:bukhari:0"]))
    img_file = tmp_path / "out.png"
    story_file = tmp_path / "out_story.png"
    story_file.write_bytes(b"png")
    seen_before_story: dict[str, list[str]] = {}

    def _story_crash(**kwargs):
        # Verify primary post is ALREADY persisted before Story upload executes
        seen_before_story["ids"] = load_state(cfg.paths.state_file).published_ids
        raise RuntimeError("story upload timeout")

    with (
        patch("src.main.AppConfig.from_yaml", return_value=cfg),
        patch(
            "src.main.fetch_next_content",
            return_value=_sample_post("hadith", post_id="hadith:bukhari:77"),
        ),
        patch("src.main.generate_post_image", return_value=img_file),
        patch("src.main.generate_story_image", return_value=story_file),
        patch("src.main.publish_photo_post", return_value={"id": "feed_77"}),
        patch("src.main.publish_photo_story", side_effect=_story_crash),
    ):
        summary = run_pipeline(dry_run=False)

    assert "hadith:bukhari:77" in seen_before_story["ids"]
    assert summary["story_response"] is None
    assert "hadith:bukhari:77" in load_state(cfg.paths.state_file).published_ids
