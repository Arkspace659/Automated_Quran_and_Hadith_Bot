"""Unit tests for state persistence and alternation logic."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from src.models import ContentConfig, PostContent, PreparedPost
from src.state import (
    PublishState,
    choose_next_content_type,
    clear_prepared_post,
    is_prepared_post_valid,
    load_prepared_post,
    load_state,
    record_publication,
    save_prepared_post,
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

    # Quran (with audio), Hadith, Dua, Rabbana Dua, and Seerah use Reels; Calendar & Misconception stay Feed (False)
    rabbana_post = _make_post("rabbana_dua", "")
    seerah_post = _make_post("seerah", "")
    cfg_always = ContentConfig(
        quran_video_mode="always",
        hadith_video_mode="always",
        dua_video_mode="always",
        rabbana_dua_video_mode="always",
        seerah_video_mode="always",
        misconception_video_mode="always",
    )
    assert should_use_video(cfg_always, state, calendar_post) is False
    assert should_use_video(cfg_always, state, misconception_post) is False
    assert should_use_video(cfg_always, state, quran_post) is True
    assert should_use_video(cfg_always, state, quran_no_audio) is False
    assert should_use_video(cfg_always, state, hadith_post) is True
    assert should_use_video(cfg_always, state, dua_post) is True
    assert should_use_video(cfg_always, state, rabbana_post) is True
    assert should_use_video(cfg_always, state, seerah_post) is True

    cfg_never = ContentConfig(
        quran_video_mode="never",
        hadith_video_mode="never",
        dua_video_mode="never",
        rabbana_dua_video_mode="never",
        seerah_video_mode="never",
        misconception_video_mode="never",
    )
    assert should_use_video(cfg_never, state, quran_post) is False
    assert should_use_video(cfg_never, state, hadith_post) is False
    assert should_use_video(cfg_never, state, dua_post) is False
    assert should_use_video(cfg_never, state, rabbana_post) is False
    assert should_use_video(cfg_never, state, seerah_post) is False
    assert should_use_video(cfg_never, state, misconception_post) is False
    assert should_use_video(cfg_never, state, calendar_post) is False


def test_should_use_video_independent_50_percent_alternation():
    cfg = ContentConfig(
        quran_video_mode="alternate",
        hadith_video_mode="alternate",
        dua_video_mode="alternate",
        rabbana_dua_video_mode="alternate",
        seerah_video_mode="alternate",
    )
    quran_post = _make_post("quran", "https://example.com/1.mp3")
    hadith_post = _make_post("hadith", "")
    dua_post = _make_post("dua", "")
    seerah_post = _make_post("seerah", "")
    calendar_post = _make_post("calendar", "")

    state = PublishState()

    # 1. Quran -> video/Reel (True)
    assert should_use_video(cfg, state, quran_post) is True
    state = record_publication(state, "quran:1:1", "quran", theme_index=0, is_video=True)
    assert state.last_quran_was_video is True

    # 2. Hadith alternates independently via last_hadith_was_video
    assert should_use_video(cfg, state, hadith_post) is True
    state = record_publication(state, "hadith:bukhari:1", "hadith", theme_index=1, is_video=True)
    assert state.last_hadith_was_video is True
    assert should_use_video(cfg, state, hadith_post) is False
    state = record_publication(state, "hadith:bukhari:2", "hadith", theme_index=1, is_video=False)
    assert state.last_hadith_was_video is False
    assert should_use_video(cfg, state, hadith_post) is True

    # 3. Dua and Seerah also alternate independently; Calendar stays False
    assert should_use_video(cfg, state, dua_post) is True
    state = record_publication(state, "dua:1", "dua", theme_index=2, is_video=True)
    assert should_use_video(cfg, state, dua_post) is False
    assert should_use_video(cfg, state, seerah_post) is True
    state = record_publication(state, "seerah:1", "seerah", theme_index=2, is_video=True)
    assert should_use_video(cfg, state, seerah_post) is False
    assert should_use_video(cfg, state, calendar_post) is False
    state = record_publication(state, "calendar:2026-01-01", "calendar", theme_index=3, is_video=False)
    assert state.last_quran_was_video is True

    # 4. Next Quran -> photo/Carousel (False)
    assert should_use_video(cfg, state, quran_post) is False
    state = record_publication(state, "quran:1:2", "quran", theme_index=0, is_video=False)
    assert state.last_quran_was_video is False

    # 5. Third Quran -> video/Reel (True) again
    assert should_use_video(cfg, state, quran_post) is True


def test_prepared_post_manifest_lifecycle_and_validation(tmp_path):
    manifest_path = tmp_path / "prepared_post.json"
    reel_path = tmp_path / "staged_reel.mp4"
    reel_path.write_bytes(b"fake-mp4-bytes")

    now = datetime.now(timezone.utc)
    prepared = PreparedPost(
        post=_make_post("hadith", ""),
        content_type="hadith",
        theme="night_stars",
        theme_index=0,
        post_format="reel",
        caption="Test caption",
        video_path=str(reel_path),
        prepared_at=now.isoformat(),
        target_publish_at=(now + timedelta(minutes=15)).isoformat(),
        expires_at=(now + timedelta(hours=4)).isoformat(),
    )
    save_prepared_post(manifest_path, prepared)
    loaded = load_prepared_post(manifest_path)
    assert loaded is not None
    assert loaded.post.id == "hadith:test:1"
    assert is_prepared_post_valid(loaded, PublishState(), now_utc=now) is True

    # Already published -> invalid
    assert is_prepared_post_valid(loaded, PublishState(published_ids=["hadith:test:1"]), now_utc=now) is False

    # Expired TTL -> invalid
    assert is_prepared_post_valid(loaded, PublishState(), now_utc=now + timedelta(hours=5)) is False

    # Missing file on disk -> invalid
    reel_path.unlink()
    assert is_prepared_post_valid(loaded, PublishState(), now_utc=now) is False

    # Clear removes manifest cleanly
    clear_prepared_post(manifest_path)
    assert load_prepared_post(manifest_path) is None


def test_record_publication_caps_published_ids_history():
    from src.state import MAX_PUBLISHED_HISTORY

    state = PublishState(published_ids=[f"id:{i}" for i in range(MAX_PUBLISHED_HISTORY)])
    updated = record_publication(state, "id:newest", "hadith", theme_index=0, is_video=False)

    assert len(updated.published_ids) == MAX_PUBLISHED_HISTORY
    assert updated.published_ids[0] == "id:1"
    assert updated.published_ids[-1] == "id:newest"


def test_choose_next_content_type_calendar_due_all_non_only_modes():
    for last in (None, "quran", "hadith", "dua", "misconception", "calendar"):
        state = PublishState(last_type=last)
        assert choose_next_content_type("alternate", state, calendar_due=True) == "calendar"
        assert choose_next_content_type("diversified", state, calendar_due=True) == "calendar"

    assert choose_next_content_type("quran_only", PublishState(), calendar_due=True) == "quran"
    assert choose_next_content_type("hadith_only", PublishState(), calendar_due=True) == "hadith"
    assert choose_next_content_type("dua_only", PublishState(), calendar_due=True) == "dua"
    assert choose_next_content_type("misconception_only", PublishState(), calendar_due=True) == "misconception"


def test_choose_next_content_type_time_of_day_awareness():
    # Tuesday 2026-12-01 (regular weekday)
    morning = datetime(2026, 12, 1, 8, 0, tzinfo=timezone.utc)
    midday = datetime(2026, 12, 1, 13, 30, tzinfo=timezone.utc)
    evening = datetime(2026, 12, 1, 20, 30, tzinfo=timezone.utc)
    night = datetime(2026, 12, 1, 1, 0, tzinfo=timezone.utc)

    assert choose_next_content_type("diversified", PublishState(), now=morning) == "dua"
    assert choose_next_content_type("diversified", PublishState(last_type="dua"), now=morning) == "rabbana_dua"

    assert choose_next_content_type("diversified", PublishState(), now=midday) == "quran"
    assert choose_next_content_type("diversified", PublishState(last_type="quran"), now=midday) == "hadith"

    assert choose_next_content_type("diversified", PublishState(), now=evening) == "seerah"
    assert choose_next_content_type("diversified", PublishState(last_type="seerah"), now=evening) == "quran"

    assert choose_next_content_type("diversified", PublishState(last_type="hadith"), now=night) == "dua"


def test_choose_next_content_type_day_of_week_awareness():
    # Friday 2026-12-04 (Jumu'ah)
    fri_morning = datetime(2026, 12, 4, 8, 0, tzinfo=timezone.utc)
    fri_midday = datetime(2026, 12, 4, 13, 30, tzinfo=timezone.utc)
    fri_evening = datetime(2026, 12, 4, 20, 30, tzinfo=timezone.utc)

    assert choose_next_content_type("diversified", PublishState(), now=fri_morning) == "quran"
    assert choose_next_content_type("diversified", PublishState(last_type="quran"), now=fri_morning) == "dua"
    assert choose_next_content_type("diversified", PublishState(), now=fri_midday) == "hadith"
    assert choose_next_content_type("diversified", PublishState(), now=fri_evening) == "dua"

    # Monday 2026-11-30 and Thursday 2026-12-03
    mon_midday = datetime(2026, 11, 30, 13, 30, tzinfo=timezone.utc)
    thu_morning = datetime(2026, 12, 3, 8, 0, tzinfo=timezone.utc)
    assert choose_next_content_type("diversified", PublishState(), now=mon_midday) == "hadith"
    assert choose_next_content_type("diversified", PublishState(last_type="hadith"), now=mon_midday) == "quran"
    assert choose_next_content_type("diversified", PublishState(), now=thu_morning) == "dua"
    assert choose_next_content_type("diversified", PublishState(last_type="dua"), now=thu_morning) == "rabbana_dua"


def test_record_publication_tracks_recent_and_by_type():
    state = PublishState()
    for i in range(12):
        ctype = ("quran", "hadith", "dua", "misconception")[i % 4]
        fmt = ("photo", "video", "carousel", "reel")[i % 4]
        state = record_publication(
            state,
            content_id=f"{ctype}:{i}",
            content_type=ctype,  # type: ignore[arg-type]
            theme_index=i % 5,
            is_video=(fmt in ("video", "reel")),
            topic_tag=f"topic_{i}",
            post_format=fmt,  # type: ignore[arg-type]
        )

    assert len(state.recent_types) == 10
    assert state.recent_types[0] == "dua"
    assert state.recent_types[-1] == "misconception"
    assert len(state.recent_topics) == 10
    assert state.recent_topics[0] == "topic_2"
    assert state.recent_topics[-1] == "topic_11"
    assert state.last_format == "reel"
    assert len(state.published_by_type["quran"]) == 3
    assert len(state.published_by_type["hadith"]) == 3
    assert len(state.published_by_type["dua"]) == 3
    assert len(state.published_by_type["misconception"]) == 3


def test_save_state_atomic_and_roundtrip(tmp_path):
    state_file = tmp_path / "nested" / "history.json"
    s1 = record_publication(
        PublishState(),
        "calendar:2026-12-04",
        "calendar",
        theme_index=2,
        is_video=True,
        topic_tag="jumuah",
        post_format="reel",
    )
    save_state(state_file, s1)

    s2 = record_publication(
        s1,
        "quran:18:10",
        "quran",
        theme_index=3,
        is_video=False,
        topic_tag="kahf",
        post_format="carousel",
    )
    save_state(state_file, s2)

    tmp_leftovers = list(state_file.parent.glob("*.tmp"))
    assert tmp_leftovers == []

    loaded = load_state(state_file)
    assert loaded.recent_types == ["calendar", "quran"]
    assert loaded.recent_topics == ["jumuah", "kahf"]
    assert loaded.last_format == "carousel"
    assert loaded.last_calendar_was_video is True
    assert loaded.published_by_type == {
        "calendar": ["calendar:2026-12-04"],
        "quran": ["quran:18:10"],
    }


def test_should_use_video_calendar_occasion_posts():
    cfg = ContentConfig()
    plain_calendar = _make_post("calendar", "")
    occasion_calendar = PostContent(
        id="calendar:2026-12-04",
        content_type="calendar",
        arabic_text="جمعة مباركة",
        english_text="Blessed Jumu'ah",
        reference_ar="الجمعة",
        reference_en="Friday",
        occasion_tag="jumuah",
    )

    state = PublishState()
    assert should_use_video(cfg, state, plain_calendar) is False
    assert should_use_video(cfg, state, occasion_calendar) is False


def test_multi_day_3_slot_simulation_reaches_all_6_types():
    from datetime import timedelta

    state = PublishState()
    seen: list[str] = []
    start_day = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)  # Tuesday
    slots = [(8, 0), (13, 30), (20, 30)]

    for day_offset in range(4):  # 12 posts across 4 days
        day = start_day + timedelta(days=day_offset)
        for hour, minute in slots:
            now = day.replace(hour=hour, minute=minute)
            ctype = choose_next_content_type("diversified", state, calendar_due=False, now=now)
            assert ctype != state.last_type
            seen.append(ctype)
            state = record_publication(
                state,
                content_id=f"{ctype}:{len(seen)}",
                content_type=ctype,
                theme_index=len(seen) % 5,
                is_video=False,
            )

    assert set(seen) == {"quran", "hadith", "dua", "rabbana_dua", "misconception", "seerah"}


def test_should_use_video_seerah_and_rabbana_dua():
    cfg = ContentConfig()
    seerah_post = _make_post("seerah", "")
    rabbana_post = _make_post("rabbana_dua", "")
    midday = datetime(2026, 12, 1, 13, 30, tzinfo=timezone.utc)
    evening = datetime(2026, 12, 1, 20, 30, tzinfo=timezone.utc)

    state = PublishState()
    # Both seerah and rabbana_dua default to 'alternate' -> True on first post, False after video
    assert should_use_video(cfg, state, seerah_post, now=evening) is True
    assert should_use_video(cfg, state, rabbana_post, now=midday) is True

    state = record_publication(state, "seerah:1", "seerah", theme_index=0, is_video=True)
    assert should_use_video(cfg, state, seerah_post, now=evening) is False
    assert should_use_video(cfg, state, rabbana_post) is True

    state = record_publication(state, "rabbana:1", "rabbana_dua", theme_index=1, is_video=True)
    assert should_use_video(cfg, state, rabbana_post) is False
