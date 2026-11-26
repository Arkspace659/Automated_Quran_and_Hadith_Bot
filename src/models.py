"""Data models and configuration schema for the Facebook Quran & Hadith publisher."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class PostContent(BaseModel):
    """Represents a verified Quranic Ayah or Sahih Hadith ready for publishing."""

    id: str = Field(..., description="Unique identifier, e.g. quran:2:255 or hadith:bukhari:1")
    content_type: Literal["quran", "hadith"]
    arabic_text: str = Field(..., min_length=1)
    english_text: str = Field(..., min_length=1)
    reference_ar: str = Field(..., min_length=1)
    reference_en: str = Field(..., min_length=1)
    source_url: str = ""


class ContentConfig(BaseModel):
    mode: Literal["alternate", "quran_only", "hadith_only"] = "alternate"
    hadith_collections: list[Literal["bukhari", "muslim"]] = Field(
        default_factory=lambda: ["bukhari", "muslim"]
    )
    max_card_chars_ar: int = 420
    max_card_chars_en: int = 450
    max_fetch_retries: int = 15


class DesignConfig(BaseModel):
    theme: Literal["rotate", "emerald_gold", "obsidian_gold", "parchment_ink"] = "rotate"
    width: int = 1080
    height: int = 1350
    page_branding: str = "Daily Guidance • هداية يومية"


class PathsConfig(BaseModel):
    state_file: str = "state/published_history.json"
    fallback_file: str = "data/fallback_content.json"
    output_image: str = "output/latest_post.png"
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
