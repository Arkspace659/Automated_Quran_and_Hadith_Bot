"""Unit tests for state persistence and alternation logic."""

from __future__ import annotations

from src.models import ContentConfig, PostContent
from src.state import (
    PublishState,
    choose_next_content_type,
    load_state,
    record_publication,
    save_state,
    should_use_quran_video,
    should_use_video,
)


def test_choose_next_content_type_alternate():
    s0 = PublishState()
    assert choose_next_content_type("alternate", s0) == "quran"

    s1 = PublishState(last_type="quran")
    assert choose_next_content_type("alternate", s1) == "hadith"

    s2 = PublishState(last_type="hadith")
    assert choose_next_content_type("alternate", s2) == "quran"


def test_choose_next_content_type_diversified():
    s0 = PublishState()
    assert choose_next_content_type("diversified", s0, calendar_due=False) == "quran"

    s1 = PublishState(last_type="quran")
    assert choose_next_content_type("diversified", s1, calendar_due=False) == "hadith"

    s2 = PublishState(last_type="hadith")
    assert choose_next_content_type("diversified", s2, calendar_due=False) == "dua"

    s3 = PublishState(last_type="dua")
    assert choose_next_content_type("diversified", s3, calendar_due=False) == "misconception"

    s4 = PublishState(last_type="misconception")
    assert choose_next_content_type("diversified", s4, calendar_due=False) == "quran"

    s5 = PublishState(last_type="calendar")
    assert choose_next_content_type("diversified", s5, calendar_due=False) == "quran"


def test_choose_next_content_type_diversified_calendar_due():
    for last in (None, "quran", "hadith", "dua", "misconception", "calendar"):
        state = PublishState(last_type=last)
        assert choose_next_content_type("diversified", state, calendar_due=True) == "calendar"


def test_choose_next_content_type_dua_only():
    for last in (None, "quran", "hadith", "dua", "misconception", "calendar"):
        state = PublishState(last_type=last)
        assert choose_next_content_type("dua_only", state) == "dua"


def test_choose_next_content_type_misconception_only():
    for last in (None, "quran", "hadith", "dua", "misconception", "calendar"):
        state = PublishState(last_type=last)
        assert choose_next_content_type("misconception_only", state) == "misconception"


def test_choose_next_content_type_calendar_only():
    for last in (None, "quran", "hadith", "dua", "misconception", "calendar"):
        state = PublishState(last_type=last)
        assert choose_next_content_type("calendar_only", state) == "calendar"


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
    assert loaded.last_quran_was_video is False


def _make_post(content_type: str = "quran", audio_url: str = "https://example.com/audio.mp3") -> PostContent:
    return PostContent(
        id=f"{content_type}:test:1",
        content_type=content_type,  # type: ignore[arg-type]
        arabic_text="نص عربي",
        english_text="English text",
        reference_ar="مرجع",
        reference_en="Reference",
        audio_url=audio_url,
    )


def test_should_use_quran_video_modes_and_guards():
    quran_post = _make_post("quran", "https://example.com/1.mp3")
    quran_no_audio = _make_post("quran", "")
    hadith_post = _make_post("hadith", "https://example.com/1.mp3")
    dua_post = _make_post("dua", "")

    state_false = PublishState(last_quran_was_video=False)
    state_true = PublishState(last_quran_was_video=True)

    assert should_use_quran_video("never", state_false, quran_post) is False
    assert should_use_quran_video("always", state_false, quran_post) is True
    assert should_use_quran_video("always", state_true, quran_post) is True

    assert should_use_quran_video("alternate", state_false, quran_no_audio) is False
    assert should_use_quran_video("always", state_false, quran_no_audio) is False
    assert should_use_quran_video("always", state_false, hadith_post) is False
    assert should_use_quran_video("always", state_false, dua_post) is False


def test_quran_video_50_percent_alternation_and_preservation():
    quran_post = _make_post("quran", "https://example.com/1.mp3")

    # Start fresh: first Quran post -> video (True)
    state = PublishState()
    use_1 = should_use_quran_video("alternate", state, quran_post)
    assert use_1 is True
    state = record_publication(state, "quran:1:1", "quran", theme_index=0, is_video=use_1)
    assert state.last_quran_was_video is True

    # Intervening hadith & dua posts must preserve last_quran_was_video=True
    state = record_publication(state, "hadith:bukhari:1", "hadith", theme_index=1, is_video=False)
    assert state.last_quran_was_video is True
    state = record_publication(state, "dua:1", "dua", theme_index=2, is_video=False)
    assert state.last_quran_was_video is True

    # Second Quran post -> photo (False)
    use_2 = should_use_quran_video("alternate", state, quran_post)
    assert use_2 is False
    state = record_publication(state, "quran:1:2", "quran", theme_index=0, is_video=use_2)
    assert state.last_quran_was_video is False

    # Intervening hadith post must preserve last_quran_was_video=False
    state = record_publication(state, "hadith:bukhari:2", "hadith", theme_index=1, is_video=False)
    assert state.last_quran_was_video is False

    # Third Quran post -> video (True)
    use_3 = should_use_quran_video("alternate", state, quran_post)
    assert use_3 is True


def test_should_use_video_modes_and_calendar_guard():
    quran_post = _make_post("quran", "https://example.com/1.mp3")
    quran_no_audio = _make_post("quran", "")
    hadith_post = _make_post("hadith", "")
    dua_post = _make_post("dua", "")
    calendar_post = _make_post("calendar", "")
    misconception_post = _make_post("misconception", "")

    state = PublishState()

    # Calendar is never video regardless of modes; misconception follows misconception_video_mode
    cfg_always = ContentConfig(
        quran_video_mode="always",
        hadith_video_mode="always",
        dua_video_mode="always",
        misconception_video_mode="always",
    )
    assert should_use_video(cfg_always, state, calendar_post) is False
    assert should_use_video(cfg_always, state, misconception_post) is True
    assert should_use_video(cfg_always, state, quran_post) is True
    assert should_use_video(cfg_always, state, quran_no_audio) is False
    assert should_use_video(cfg_always, state, hadith_post) is True
    assert should_use_video(cfg_always, state, dua_post) is True

    cfg_never = ContentConfig(
        quran_video_mode="never",
        hadith_video_mode="never",
        dua_video_mode="never",
        misconception_video_mode="never",
    )
    assert should_use_video(cfg_never, state, quran_post) is False
    assert should_use_video(cfg_never, state, hadith_post) is False
    assert should_use_video(cfg_never, state, dua_post) is False
    assert should_use_video(cfg_never, state, misconception_post) is False
    assert should_use_video(cfg_never, state, calendar_post) is False


def test_should_use_video_independent_50_percent_alternation():
    cfg = ContentConfig(
        quran_video_mode="alternate",
        hadith_video_mode="alternate",
        dua_video_mode="alternate",
    )
    quran_post = _make_post("quran", "https://example.com/1.mp3")
    hadith_post = _make_post("hadith", "")
    dua_post = _make_post("dua", "")
    calendar_post = _make_post("calendar", "")

    state = PublishState()

    # 1. Quran -> video (True); hadith & dua flags remain False
    assert should_use_video(cfg, state, quran_post) is True
    state = record_publication(state, "quran:1:1", "quran", theme_index=0, is_video=True)
    assert state.last_quran_was_video is True
    assert state.last_hadith_was_video is False
    assert state.last_dua_was_video is False

    # 2. Hadith -> video (True) independently of Quran
    assert should_use_video(cfg, state, hadith_post) is True
    state = record_publication(state, "hadith:bukhari:1", "hadith", theme_index=1, is_video=True)
    assert state.last_quran_was_video is True
    assert state.last_hadith_was_video is True
    assert state.last_dua_was_video is False

    # 3. Dua -> video (True) independently of Quran & Hadith
    assert should_use_video(cfg, state, dua_post) is True
    state = record_publication(state, "dua:1", "dua", theme_index=2, is_video=True)
    assert state.last_quran_was_video is True
    assert state.last_hadith_was_video is True
    assert state.last_dua_was_video is True

    # 4. Calendar -> never video, preserves all three flags
    assert should_use_video(cfg, state, calendar_post) is False
    state = record_publication(state, "calendar:2026-01-01", "calendar", theme_index=3, is_video=False)
    assert state.last_quran_was_video is True
    assert state.last_hadith_was_video is True
    assert state.last_dua_was_video is True

    # 5. Next Quran, Hadith, Dua -> all photo (False)
    assert should_use_video(cfg, state, quran_post) is False
    state = record_publication(state, "quran:1:2", "quran", theme_index=0, is_video=False)
    assert state.last_quran_was_video is False
    assert state.last_hadith_was_video is True
    assert state.last_dua_was_video is True

    assert should_use_video(cfg, state, hadith_post) is False
    state = record_publication(state, "hadith:bukhari:2", "hadith", theme_index=1, is_video=False)
    assert state.last_hadith_was_video is False
    assert state.last_dua_was_video is True

    assert should_use_video(cfg, state, dua_post) is False
    state = record_publication(state, "dua:2", "dua", theme_index=2, is_video=False)
    assert state.last_dua_was_video is False

    # 6. Third round -> all video (True) again
    assert should_use_video(cfg, state, quran_post) is True
    assert should_use_video(cfg, state, hadith_post) is True
    assert should_use_video(cfg, state, dua_post) is True


def test_record_publication_caps_published_ids_history():
    from src.state import MAX_PUBLISHED_HISTORY

    state = PublishState(published_ids=[f"id:{i}" for i in range(MAX_PUBLISHED_HISTORY)])
    updated = record_publication(state, "id:newest", "hadith", theme_index=0, is_video=False)

    assert len(updated.published_ids) == MAX_PUBLISHED_HISTORY
    assert updated.published_ids[0] == "id:1"
    assert updated.published_ids[-1] == "id:newest"
