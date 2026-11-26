"""State persistence for deduplication, alternation, and theme rotation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class PublishState(BaseModel):
    published_ids: list[str] = Field(default_factory=list)
    last_type: Literal["quran", "hadith"] | None = None
    last_theme_index: int = -1
    last_published_at: str | None = None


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


def choose_next_content_type(
    mode: Literal["alternate", "quran_only", "hadith_only"],
    state: PublishState,
) -> Literal["quran", "hadith"]:
    """Determine whether the next post should be a Quran Ayah or a Hadith."""
    if mode == "quran_only":
        return "quran"
    if mode == "hadith_only":
        return "hadith"
    return "hadith" if state.last_type == "quran" else "quran"


def record_publication(
    state: PublishState,
    content_id: str,
    content_type: Literal["quran", "hadith"],
    theme_index: int,
) -> PublishState:
    """Return an updated PublishState recording the newly published item."""
    updated_ids = list(state.published_ids)
    if content_id not in updated_ids:
        updated_ids.append(content_id)
    return PublishState(
        published_ids=updated_ids,
        last_type=content_type,
        last_theme_index=theme_index,
        last_published_at=datetime.now(timezone.utc).isoformat(),
    )
