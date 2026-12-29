"""Data models and configuration schema for the Facebook Quran & Hadith publisher."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


ContentType = Literal[
    "quran",
    "hadith",
    "dua",
    "rabbana_dua",
    "seerah",
    "calendar",
    "misconception",
]


class PostContent(BaseModel):
    """Represents a verified Quranic Ayah, Sahih Hadith, Dua, Seerah, Calendar, or Misconception Q&A."""

    id: str = Field(..., description="Unique identifier, e.g. quran:2:255 or hadith:bukhari:1")
    content_type: ContentType
    arabic_text: str = Field(..., min_length=1)
    english_text: str = Field(..., min_length=1)
    reference_ar: str = Field(..., min_length=1)
    reference_en: str = Field(..., min_length=1)
    source_url: str = ""
    audio_url: str = ""
    tafsir_ar: str = ""
    tafsir_en: str = ""
    tafsir_source_ar: str = ""
    tafsir_source_en: str = ""
    question_ar: str = ""
    question_en: str = ""
    hook_ar: str = ""
    hook_en: str = ""
    narrator_en: str = ""
    occasion_tag: str = ""
    series_label: str = ""
    topic_tag: str = ""
    calendar_data: dict[str, Any] | None = None


class ContentConfig(BaseModel):
    mode: Literal[
        "alternate",
        "diversified",
        "quran_only",
        "hadith_only",
        "dua_only",
        "calendar_only",
        "misconception_only",
    ] = "alternate"
    quran_video_mode: Literal["alternate", "always", "never"] = "alternate"
    hadith_video_mode: Literal["alternate", "always", "never"] = "alternate"
    dua_video_mode: Literal["alternate", "always", "never"] = "alternate"
    rabbana_dua_video_mode: Literal["alternate", "always", "never"] = "alternate"
    seerah_video_mode: Literal["alternate", "always", "never"] = "alternate"
    misconception_video_mode: Literal["alternate", "always", "never"] = "alternate"
    video_fps: int = 60
    reel_style: Literal["split_horizon", "default"] = "split_horizon"
    reel_fps: int = 30
    reel_run_check: bool = False
    reel_quality: Literal["draft", "standard", "high"] = "high"
    reel_min_duration: float = 40.0
    reel_max_duration: float = 60.0
    reel_pace: Literal["auto", "walk", "sprint"] = "auto"
    tts_model: str = "gemini-3.8-flash-tts"
    tts_voice: str = "Enceladus"
    tts_style: str = (
        "Very deep, velvety bass-baritone male senior Islamic scholar voice "
        "narrating Sahih Hadith in majestic Classical Arabic (Fusha). Rich low "
        "chest resonance, solemn Haramain spiritual gravitas, unhurried "
        "dignified cadence, crystal-clear makharij, complete tashkeel and "
        "i'rab endings, soft natural breaths at punctuation, and calm "
        "heartfelt authority."
    )
    hadith_collections: list[
        Literal["bukhari", "muslim", "tirmidhi", "abudawud", "nawawi40", "riyadussalihin"]
    ] = Field(
        default_factory=lambda: ["bukhari", "muslim"]
    )
    quran_translation: str = "en.sahih"
    quran_reciter: str = "ar.minshawi"
    enable_calendar_awareness: bool = True
    enable_adhkar: bool = True
    enable_tafsir: bool = True
    enable_stories: bool = True
    enable_carousels: bool = True
    calendar_city: str = "Casablanca"
    calendar_country: str = "Morocco"
    calendar_timezone: str = "Africa/Casablanca"
    calendar_alert_lead_days: int = 2
    max_card_chars_ar: int = 420
    max_card_chars_en: int = 450
    max_fetch_retries: int = 15


class DesignConfig(BaseModel):
    theme: Literal[
        "rotate",
        "night_stars",
        "ocean_calm",
        "meadow_dawn",
        "golden_desert",
        "rose_dusk",
    ] = "rotate"
    width: int = 1080
    height: int = 1350
    page_branding: str = "Daily Guidance • هداية يومية"


class PathsConfig(BaseModel):
    state_file: str = "state/published_history.json"
    prepared_post_file: str = "state/prepared_post.json"
    staged_output_dir: str = "output/staged"
    fallback_file: str = "data/fallback_content.json"
    output_image: str = "output/latest_post.png"
    output_video: str = "output/latest_post.mp4"
    output_caption: str = "output/latest_caption.txt"


class PreparedPost(BaseModel):
    """Staging manifest for a post pre-rendered ahead of its scheduled publish time."""

    post: PostContent
    content_type: ContentType
    theme: str
    theme_index: int
    post_format: Literal["photo", "carousel", "video", "reel"]
    caption: str
    image_path: str | None = None
    video_path: str | None = None
    carousel_paths: list[str] | None = None
    story_path: str | None = None
    prepared_at: str
    target_publish_at: str
    expires_at: str


class FacebookConfig(BaseModel):
    api_version: str = "v25.0"


class AppConfig(BaseModel):
    content: ContentConfig = Field(default_factory=ContentConfig)
    design: DesignConfig = Field(default_factory=DesignConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)
    facebook: FacebookConfig = Field(default_factory=FacebookConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> AppConfig:
        """Load and validate configuration from a YAML file."""
        with open(path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        return cls(**raw)
