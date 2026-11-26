"""Unit tests for state persistence and alternation logic."""

from __future__ import annotations

from src.state import (
    PublishState,
    choose_next_content_type,
    load_state,
    record_publication,
    save_state,
)


def test_choose_next_content_type_alternate():
    s0 = PublishState()
    assert choose_next_content_type("alternate", s0) == "quran"

    s1 = PublishState(last_type="quran")
    assert choose_next_content_type("alternate", s1) == "hadith"

    s2 = PublishState(last_type="hadith")
    assert choose_next_content_type("alternate", s2) == "quran"


def test_save_and_load_state(tmp_path):
    state_file = tmp_path / "history.json"
    s = PublishState()
    s = record_publication(s, "quran:2:286", "quran", theme_index=0)
    save_state(state_file, s)

    loaded = load_state(state_file)
    assert loaded.published_ids == ["quran:2:286"]
    assert loaded.last_type == "quran"
    assert loaded.last_theme_index == 0
    assert loaded.last_published_at is not None
