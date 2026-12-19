"""State persistence for deduplication, alternation, and theme rotation."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from src.models import ContentConfig, PostContent, PreparedPost

MAX_PUBLISHED_HISTORY = 1000
MAX_RECENT_HISTORY = 10

ContentTypeLiteral = Literal[
    "quran",
    "hadith",
    "dua",
    "calendar",
    "misconception",
    "rabbana_dua",
    "seerah",
]
PostFormatLiteral = Literal["photo", "carousel", "video", "reel"]


class PublishState(BaseModel):
    published_ids: list[str] = Field(default_factory=list)
    last_type: ContentTypeLiteral | None = None
    last_theme_index: int = -1
    last_published_at: str | None = None
    last_quran_was_video: bool = False
    last_hadith_was_video: bool = False
    last_dua_was_video: bool = False
    last_misconception_was_video: bool = False
    last_calendar_was_video: bool = False
    last_seerah_was_video: bool = False
    last_rabbana_dua_was_video: bool = False
    recent_types: list[str] = Field(default_factory=list)
    recent_topics: list[str] = Field(default_factory=list)
    last_format: PostFormatLiteral | None = None
    published_by_type: dict[str, list[str]] = Field(default_factory=dict)


def load_state(path: str | Path) -> PublishState:
    """Load publishing history from JSON, returning a fresh state if missing."""
    file_path = Path(path)
    if not file_path.exists():
        return PublishState()
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return PublishState(**data)


def save_state(path: str | Path, state: PublishState) -> None:
    """Persist publishing history to JSON atomically using a temporary file and os.replace."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(file_path.parent),
        prefix=f".{file_path.stem}_",
        suffix=".tmp",
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state.model_dump(), f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, file_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


_DIVERSIFIED_NEXT: dict[str, ContentTypeLiteral] = {
    "quran": "hadith",
    "hadith": "dua",
    "dua": "misconception",
    "misconception": "quran",
    "seerah": "rabbana_dua",
    "rabbana_dua": "quran",
    "calendar": "quran",
}

_ONLY_MODES: dict[str, ContentTypeLiteral] = {
    "quran_only": "quran",
    "hadith_only": "hadith",
    "dua_only": "dua",
    "calendar_only": "calendar",
    "misconception_only": "misconception",
}


def _get_time_slot(now: datetime) -> str:
    """Classify local hour into morning (05-11), midday (11-16), evening (16-23), or night."""
    hour = now.hour
    if 5 <= hour < 11:
        return "morning"
    if 11 <= hour < 16:
        return "midday"
    if 16 <= hour < 23:
        return "evening"
    return "night"


def _preferred_types_for_time(now: datetime) -> list[ContentTypeLiteral] | None:
    """Return ordered content type preferences for the given local datetime, or None at night."""
    slot = _get_time_slot(now)
    if slot == "night":
        return None
    weekday = now.weekday()
    if weekday == 4:  # Friday (Jumu'ah)
        if slot == "morning":
            return ["quran", "dua", "rabbana_dua", "hadith"]
        if slot == "midday":
            return ["hadith", "quran", "misconception", "rabbana_dua"]
        return ["dua", "seerah", "quran", "misconception", "hadith", "rabbana_dua"]
    if weekday in (0, 3):  # Monday / Thursday
        if slot == "morning":
            return ["dua", "rabbana_dua", "hadith", "quran"]
        if slot == "midday":
            return ["hadith", "quran", "misconception", "rabbana_dua"]
        return ["seerah", "dua", "quran", "misconception", "hadith", "rabbana_dua"]
    # Other days
    if slot == "morning":
        return ["dua", "rabbana_dua", "quran", "hadith"]
    if slot == "midday":
        return ["quran", "hadith", "misconception", "rabbana_dua"]
    return ["seerah", "quran", "misconception", "dua", "hadith", "rabbana_dua"]


def _score_candidate(
    candidate: ContentTypeLiteral,
    slot_index: int,
    state: PublishState,
) -> float:
    """Score a content type candidate (lower is better) to avoid ping-pong and rotate all types."""
    recent_10 = state.recent_types[-MAX_RECENT_HISTORY:]
    recent_3 = state.recent_types[-3:]
    score = float(slot_index)
    if candidate == state.last_type:
        score += 1000.0
    if candidate in recent_3:
        score += 20.0
    score += 8.0 * recent_10.count(candidate)
    return score


def choose_next_content_type(
    mode: Literal["alternate", "diversified", "quran_only", "hadith_only", "dua_only", "calendar_only", "misconception_only"],
    state: PublishState,
    calendar_due: bool = False,
    now: datetime | None = None,
) -> ContentTypeLiteral:
    """Determine whether the next post should be a Quran Ayah, Hadith, Dua, Rabbana Dua, Seerah, Misconception, or Calendar."""
    if mode in _ONLY_MODES:
        return _ONLY_MODES[mode]
    if calendar_due:
        return "calendar"
    if mode == "diversified":
        if now is not None:
            preferred = _preferred_types_for_time(now)
            if preferred is not None:
                return min(
                    preferred,
                    key=lambda c: _score_candidate(c, preferred.index(c), state),
                )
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


def _should_use_tts_video(
    video_mode: Literal["alternate", "always", "never"],
    last_was_video: bool,
) -> bool:
    """Generic video alternation helper for TTS-backed HyperFrames Reels."""
    if video_mode == "never":
        return False
    if video_mode == "always":
        return True
    return not last_was_video


def should_use_hadith_video(
    hadith_video_mode: Literal["alternate", "always", "never"],
    state: PublishState,
    post: PostContent,
) -> bool:
    """Determine whether a Hadith post should be published as a HyperFrames Reel / MP4."""
    if post.content_type != "hadith":
        return False
    return _should_use_tts_video(hadith_video_mode, state.last_hadith_was_video)


def should_use_video(
    config_content: ContentConfig,
    state: PublishState,
    post: PostContent,
    now: datetime | None = None,
) -> bool:
    """Quran, Hadith, Dua, Rabbana Dua, and Seerah use HyperFrames Reels; Calendar & Misconception stay Feed."""
    if post.content_type == "quran":
        return should_use_quran_video(config_content.quran_video_mode, state, post)
    if post.content_type == "hadith":
        return should_use_hadith_video(config_content.hadith_video_mode, state, post)
    if post.content_type == "dua":
        return _should_use_tts_video(config_content.dua_video_mode, state.last_dua_was_video)
    if post.content_type == "rabbana_dua":
        return _should_use_tts_video(
            config_content.rabbana_dua_video_mode, state.last_rabbana_dua_was_video
        )
    if post.content_type == "seerah":
        return _should_use_tts_video(config_content.seerah_video_mode, state.last_seerah_was_video)
    return False


def save_prepared_post(path: str | Path, prepared: PreparedPost) -> None:
    """Persist a pre-rendered staging manifest atomically."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(file_path.parent),
        prefix=f".{file_path.stem}_",
        suffix=".tmp",
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(prepared.model_dump(), f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, file_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def load_prepared_post(path: str | Path) -> PreparedPost | None:
    """Load a staged PreparedPost manifest if present and valid JSON, else None."""
    file_path = Path(path)
    if not file_path.is_file():
        return None
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return PreparedPost(**data)
    except Exception:
        return None


def clear_prepared_post(path: str | Path) -> None:
    """Remove the staged PreparedPost manifest if it exists."""
    Path(path).unlink(missing_ok=True)


def _file_exists_non_empty(path_str: str | None) -> bool:
    if not path_str:
        return False
    p = Path(path_str)
    return p.is_file() and p.stat().st_size > 0


def is_prepared_post_valid(
    prepared: PreparedPost | None,
    state: PublishState,
    now_utc: datetime | None = None,
) -> bool:
    """Return True iff the staged post is unexpired, unpublished, and all required media exist."""
    if prepared is None:
        return False

    if prepared.post.id in state.published_ids:
        return False

    ref_now = now_utc or datetime.now(timezone.utc)
    try:
        expires = datetime.fromisoformat(prepared.expires_at)
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if ref_now > expires:
            return False
    except ValueError:
        return False

    if prepared.post_format in ("reel", "video"):
        if not _file_exists_non_empty(prepared.video_path):
            return False
    elif prepared.post_format == "carousel":
        if not prepared.carousel_paths or not all(_file_exists_non_empty(p) for p in prepared.carousel_paths):
            return False
    else:
        if not _file_exists_non_empty(prepared.image_path):
            return False

    return True


def record_publication(
    state: PublishState,
    content_id: str,
    content_type: ContentTypeLiteral,
    theme_index: int,
    is_video: bool = False,
    topic_tag: str = "",
    post_format: PostFormatLiteral | None = None,
) -> PublishState:
    """Return an updated PublishState recording the newly published item."""
    updated_ids = list(state.published_ids)
    if content_id not in updated_ids:
        updated_ids.append(content_id)
    if len(updated_ids) > MAX_PUBLISHED_HISTORY:
        updated_ids = updated_ids[-MAX_PUBLISHED_HISTORY:]

    updated_recent_types = (list(state.recent_types) + [content_type])[-MAX_RECENT_HISTORY:]
    updated_recent_topics = list(state.recent_topics)
    if topic_tag:
        updated_recent_topics = (updated_recent_topics + [topic_tag])[-MAX_RECENT_HISTORY:]

    updated_by_type = {k: list(v) for k, v in state.published_by_type.items()}
    type_ids = updated_by_type.setdefault(content_type, [])
    if content_id not in type_ids:
        type_ids.append(content_id)
    if len(type_ids) > MAX_PUBLISHED_HISTORY:
        updated_by_type[content_type] = type_ids[-MAX_PUBLISHED_HISTORY:]

    resolved_format: PostFormatLiteral = post_format if post_format is not None else ("video" if is_video else "photo")

    last_quran_was_video = is_video if content_type == "quran" else state.last_quran_was_video
    last_hadith_was_video = is_video if content_type == "hadith" else state.last_hadith_was_video
    last_dua_was_video = is_video if content_type == "dua" else state.last_dua_was_video
    last_misconception_was_video = (
        is_video if content_type == "misconception" else state.last_misconception_was_video
    )
    last_calendar_was_video = is_video if content_type == "calendar" else state.last_calendar_was_video
    last_seerah_was_video = is_video if content_type == "seerah" else state.last_seerah_was_video
    last_rabbana_dua_was_video = (
        is_video if content_type == "rabbana_dua" else state.last_rabbana_dua_was_video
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
        last_calendar_was_video=last_calendar_was_video,
        last_seerah_was_video=last_seerah_was_video,
        last_rabbana_dua_was_video=last_rabbana_dua_was_video,
        recent_types=updated_recent_types,
        recent_topics=updated_recent_topics,
        last_format=resolved_format,
        published_by_type=updated_by_type,
    )
