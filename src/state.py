"""State persistence for deduplication, alternation, and theme rotation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from src.models import ContentConfig, PostContent

MAX_PUBLISHED_HISTORY = 1000


class PublishState(BaseModel):
    published_ids: list[str] = Field(default_factory=list)
    last_type: Literal["quran", "hadith", "dua", "calendar", "misconception"] | None = None
    last_theme_index: int = -1
    last_published_at: str | None = None
    last_quran_was_video: bool = False
    last_hadith_was_video: bool = False
    last_dua_was_video: bool = False
    last_misconception_was_video: bool = False


def load_state(path: str | Path) -> PublishState:
    """Load publishing history from JSON, returning a fresh state if missing."""
    file_path = Path(path)
    if not file_path.exists():
        return PublishState()
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return PublishState(**data)


def save_state(path: str | Path, state: PublishState) -> None:
    """Persist publishing history to JSON."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(state.model_dump(), f, indent=2, ensure_ascii=False)


_DIVERSIFIED_NEXT: dict[str, Literal["quran", "hadith", "dua", "misconception"]] = {
    "quran": "hadith",
    "hadith": "dua",
    "dua": "misconception",
    "misconception": "quran",
    "calendar": "quran",
}


def choose_next_content_type(
    mode: Literal["alternate", "diversified", "quran_only", "hadith_only", "dua_only", "calendar_only", "misconception_only"],
    state: PublishState,
    calendar_due: bool = False,
) -> Literal["quran", "hadith", "dua", "calendar", "misconception"]:
    """Determine whether the next post should be a Quran Ayah, Hadith, Dua, Misconception, or Calendar."""
    if mode == "quran_only":
        return "quran"
    if mode == "hadith_only":
        return "hadith"
    if mode == "dua_only":
        return "dua"
    if mode == "calendar_only":
        return "calendar"
    if mode == "misconception_only":
        return "misconception"
    if mode == "diversified":
        if calendar_due:
            return "calendar"
        return _DIVERSIFIED_NEXT.get(state.last_type or "", "quran")
    return "hadith" if state.last_type == "quran" else "quran"


def should_use_quran_video(
    quran_video_mode: Literal["alternate", "always", "never"],
    state: PublishState,
    post: PostContent,
) -> bool:
    """Determine whether a Quran post should be published as an MP4 recitation video."""
    if post.content_type != "quran" or not post.audio_url or quran_video_mode == "never":
        return False
    if quran_video_mode == "always":
        return True
    return not state.last_quran_was_video


def should_use_video(
    config_content: ContentConfig,
    state: PublishState,
    post: PostContent,
) -> bool:
    """Determine whether a post (quran, hadith, dua, or misconception) should be published as an MP4 video."""
    if post.content_type == "calendar":
        return False
    if post.content_type == "quran":
        return should_use_quran_video(config_content.quran_video_mode, state, post)
    video_modes = {
        "hadith": (config_content.hadith_video_mode, state.last_hadith_was_video),
        "dua": (config_content.dua_video_mode, state.last_dua_was_video),
        "misconception": (config_content.misconception_video_mode, state.last_misconception_was_video),
    }
    entry = video_modes.get(post.content_type)
    if entry is None:
        return False
    mode, last_was_video = entry
    if mode == "never":
        return False
    if mode == "always":
        return True
    return not last_was_video


def record_publication(
    state: PublishState,
    content_id: str,
    content_type: Literal["quran", "hadith", "dua", "calendar", "misconception"],
    theme_index: int,
    is_video: bool = False,
) -> PublishState:
    """Return an updated PublishState recording the newly published item."""
    updated_ids = list(state.published_ids)
    if content_id not in updated_ids:
        updated_ids.append(content_id)
    if len(updated_ids) > MAX_PUBLISHED_HISTORY:
        updated_ids = updated_ids[-MAX_PUBLISHED_HISTORY:]
    last_quran_was_video = is_video if content_type == "quran" else state.last_quran_was_video
    last_hadith_was_video = is_video if content_type == "hadith" else state.last_hadith_was_video
    last_dua_was_video = is_video if content_type == "dua" else state.last_dua_was_video
    last_misconception_was_video = (
        is_video if content_type == "misconception" else state.last_misconception_was_video
    )
    return PublishState(
        published_ids=updated_ids,
        last_type=content_type,
        last_theme_index=theme_index,
        last_published_at=datetime.now(timezone.utc).isoformat(),
        last_quran_was_video=last_quran_was_video,
        last_hadith_was_video=last_hadith_was_video,
        last_dua_was_video=last_dua_was_video,
        last_misconception_was_video=last_misconception_was_video,
    )
