"""Data models and configuration schema for the Facebook Quran & Hadith publisher."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


class PostContent(BaseModel):
    """Represents a verified Quranic Ayah, Sahih Hadith, Dua, Calendar, or Misconception Q&A."""

    id: str = Field(..., description="Unique identifier, e.g. quran:2:255 or hadith:bukhari:1")
    content_type: Literal["quran", "hadith", "dua", "calendar", "misconception"]
    arabic_text: str = Field(..., min_length=1)
    english_text: str = Field(..., min_length=1)
    reference_ar: str = Field(..., min_length=1)
    reference_en: str = Field(..., min_length=1)
    source_url: str = ""
    audio_url: str = ""
    tafsir_ar: str = ""
    tafsir_en: str = ""
    question_ar: str = ""
    question_en: str = ""
    narrator_en: str = ""
    occasion_tag: str = ""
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
    misconception_video_mode: Literal["alternate", "always", "never"] = "alternate"
    video_fps: int = 60
    tts_model: str = "gemini-3.8-flash-tts"
    tts_voice: str = "Charon"
    tts_style: str = (
        "Warm, resonant male Makkah (Masjid al-Haram) Hadith and Dua reciter voice. "
        "Dignified, unhurried, and deeply reverent Classical Arabic (Fusha) delivery "
        "with Hijazi Haramain spiritual gravitas, crisp makharij, full tashkeel and "
        "i'rab endings, gentle chest warmth, measured pauses at punctuation, and "
        "calm, natural pacing without theatrical exaggeration."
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
    fallback_file: str = "data/fallback_content.json"
    output_image: str = "output/latest_post.png"
    output_video: str = "output/latest_post.mp4"
    output_caption: str = "output/latest_caption.txt"


class AppConfig(BaseModel):
    content: ContentConfig = Field(default_factory=ContentConfig)
    design: DesignConfig = Field(default_factory=DesignConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> AppConfig:
        """Load and validate configuration from a YAML file."""
        with open(path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        return cls(**raw)
