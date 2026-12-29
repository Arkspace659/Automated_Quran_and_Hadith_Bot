"""Unit tests for fail-open Facebook caption state reconciliation."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from src.facebook_client import format_caption
from src.models import PostContent
from src.state import PublishState
from src.state_reconciler import (
    normalize_arabic_text,
    parse_canonical_post_from_caption,
    reconcile_state_from_facebook,
    reconcile_state_from_posts,
)


def _load_item(filename: str, item_id: str) -> dict:
    items = json.loads(Path("data", filename).read_text(encoding="utf-8"))
    return next(item for item in items if item["id"] == item_id)


def _post_from_data(filename: str, item_id: str, content_type: str) -> PostContent:
    raw = _load_item(filename, item_id)
    return PostContent(
        id=raw["id"],
        content_type=content_type,  # type: ignore[arg-type]
        arabic_text=raw["arabic_text"],
        english_text=raw["english_text"],
        reference_ar=raw["reference_ar"],
        reference_en=raw["reference_en"],
        source_url=raw.get("source_url", ""),
        question_ar=raw.get("question_ar", ""),
        question_en=raw.get("question_en", ""),
        topic_tag=raw.get("topic_tag", ""),
    )


def test_normalize_arabic_text_strips_diacritics_and_normalizes_letters():
    voweled = "رَبَّنَا تَقَبَّلْ مِنَّا ۖ إِنَّكَ أَنتَ السَّمِيعُ الْعَلِيمُ"
    plain = "ربنا تقبل منا انك انت السميع العليم"
    assert normalize_arabic_text(voweled) == normalize_arabic_text(plain)
    assert normalize_arabic_text("إلى أُمَّةٍـ مؤمنةٌ مِائَةٌ") == "الي امه مومنه مايه"


def test_parse_quran_and_hadith_and_calendar():
    quran_cap = format_caption(
        PostContent(
            id="quran:94:5",
            content_type="quran",
            arabic_text="فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا",
            english_text="For indeed, with hardship [will be] ease.",
            reference_ar="سورة الشرح - آية ٥-٦",
            reference_en="Surah Ash-Sharh (94:5-6)",
            source_url="https://quran.com/94/5-6?translations=20",
        )
    )
    assert parse_canonical_post_from_caption(quran_cap, post_format="reel") == (
        "quran:94:5",
        "quran",
        True,
        None,
    )

    quran_no_url = (
        "📖 القرآن الكريم | The Noble Quran\n\n"
        "اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ\n\n"
        '"Allah - there is no deity except Him."\n\n'
        "📌 سورة البقرة - آية ٢٥٥\n"
        "📚 Surah Al-Baqarah (2:255)"
    )
    assert parse_canonical_post_from_caption(quran_no_url, post_format="photo") == (
        "quran:2:255",
        "quran",
        False,
        None,
    )

    hadith_cap = format_caption(
        PostContent(
            id="hadith:muslim:1162c",
            content_type="hadith",
            arabic_text="حديث",
            english_text="Hadith",
            reference_ar="صحيح مسلم",
            reference_en="Sahih Muslim 1162c",
            source_url="https://sunnah.com/muslim:1162c",
        )
    )
    assert parse_canonical_post_from_caption(hadith_cap, post_format="video") == (
        "hadith:muslim:1162c",
        "hadith",
        True,
        None,
    )

    cal_cap = format_caption(
        PostContent(
            id="calendar:2026-12-20",
            content_type="calendar",
            arabic_text="10 رجب 1448 هـ",
            english_text="10 Rajab 1448 AH",
            reference_ar="التقويم الهجري",
            reference_en="Islamic Calendar",
            calendar_data={"gregorian_en": "Sunday, 20 December 2026"},
        )
    )
    assert parse_canonical_post_from_caption(cal_cap, post_format="photo") == (
        "calendar:2026-12-20",
        "calendar",
        False,
        None,
    )

    # Fallback to created_time converted in Africa/Casablanca when 📆 line is absent
    cal_no_greg = "📅 التقويم الهجري ومواقيت الصلاة | Islamic Calendar\n\n🌙 10 رجب"
    assert parse_canonical_post_from_caption(
        cal_no_greg,
        created_time="2026-12-19T23:30:00+00:00",
        calendar_timezone="Africa/Casablanca",
    ) == ("calendar:2026-12-20", "calendar", False, None)


def test_parse_quran_with_ibn_kathir_tafsir_footer():
    quran_post = PostContent(
        id="quran:94:5",
        content_type="quran",
        arabic_text="فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا",
        english_text="For indeed, with hardship [will be] ease.",
        reference_ar="سورة الشرح - آية ٥",
        reference_en="Surah Ash-Sharh (94:5)",
        source_url="https://quran.com/94/5?translations=20",
        tafsir_ar="يخبر تعالى أن مع العسر يوجد اليسر.",
        tafsir_en="Allah informs us that with hardship comes ease.",
        tafsir_source_ar="تفسير ابن كثير",
        tafsir_source_en="Tafsir Ibn Kathir",
    )
    cap = format_caption(quran_post)
    assert "📜 تفسير ابن كثير:" in cap
    assert "📖 Tafsir Ibn Kathir:" in cap
    assert parse_canonical_post_from_caption(cap, post_format="carousel") == (
        "quran:94:5",
        "quran",
        False,
        None,
    )
    # Without URL line, footer stripping must still isolate the ayah cleanly
    cap_no_url = "\n".join(line for line in cap.splitlines() if not line.startswith("🔗"))
    assert parse_canonical_post_from_caption(cap_no_url, post_format="photo") == (
        "quran:94:5",
        "quran",
        False,
        None,
    )


def test_parse_seerah_and_misconception_url_and_fallbacks():
    seerah_post = _post_from_data("seerah_curated.json", "seerah:1", "seerah")
    assert parse_canonical_post_from_caption(format_caption(seerah_post), post_format="carousel") == (
        "seerah:1",
        "seerah",
        False,
        seerah_post.topic_tag,
    )
    # Strip URL to exercise Arabic fallback
    seerah_no_url = "\n".join(
        line for line in format_caption(seerah_post).splitlines() if not line.startswith("🔗")
    )
    assert parse_canonical_post_from_caption(seerah_no_url) == (
        "seerah:1",
        "seerah",
        False,
        seerah_post.topic_tag,
    )
    # Strip Arabic + URL to exercise English fallback
    seerah_en_only = (
        "🕌 من السيرة النبوية | Seerah & Companions\n\n"
        "نص مختلف تماما\n\n"
        f'"{seerah_post.english_text}"\n\n'
        "📌 مرجع"
    )
    assert parse_canonical_post_from_caption(seerah_en_only) == (
        "seerah:1",
        "seerah",
        False,
        seerah_post.topic_tag,
    )

    misc_post = _post_from_data("misconceptions_curated.json", "misconception:7", "misconception")
    misc_cap = format_caption(misc_post)
    assert parse_canonical_post_from_caption(misc_cap, post_format="carousel") == (
        "misconception:7",
        "misconception",
        False,
        None,
    )
    misc_no_url = "\n".join(line for line in misc_cap.splitlines() if not line.startswith("🔗"))
    assert parse_canonical_post_from_caption(misc_no_url) == (
        "misconception:7",
        "misconception",
        False,
        None,
    )
    misc_en_only = (
        "💡 تصحيح المفاهيم | Islamic Q&A & Clarification\n\n"
        "✅ الجواب:\n"
        "نص مختلف\n\n"
        "✅ Verified Answer:\n"
        f"{misc_post.english_text}\n\n"
        "📌 مرجع"
    )
    assert parse_canonical_post_from_caption(misc_en_only) == (
        "misconception:7",
        "misconception",
        False,
        None,
    )


def test_parse_rabbana_disambiguates_shared_url_and_cross_type_overlaps():
    r1 = _post_from_data("rabbana_duas.json", "rabbana:1", "rabbana_dua")
    assert parse_canonical_post_from_caption(format_caption(r1), post_format="photo") == (
        "rabbana:1",
        "rabbana_dua",
        False,
        "acceptance",
    )

    # rabbana:5, rabbana:6, rabbana:7 ALL share https://quran.com/2/286?translations=20
    for rid in ("rabbana:5", "rabbana:6", "rabbana:7"):
        post = _post_from_data("rabbana_duas.json", rid, "rabbana_dua")
        parsed = parse_canonical_post_from_caption(format_caption(post), post_format="reel")
        assert parsed is not None
        assert parsed[0] == rid
        assert parsed[1] == "rabbana_dua"
        assert parsed[2] is True

    # Cross-type overlap: rabbana:28 header keeps it as rabbana_dua, not dua
    r28 = _post_from_data("rabbana_duas.json", "rabbana:28", "rabbana_dua")
    parsed_r28 = parse_canonical_post_from_caption(format_caption(r28))
    assert parsed_r28 is not None and parsed_r28[0] == "rabbana:28" and parsed_r28[1] == "rabbana_dua"

    # Cross-type overlap: quran 2:286 header keeps it as quran, not rabbana:5/6/7
    q286 = PostContent(
        id="quran:2:286",
        content_type="quran",
        arabic_text=_load_item("rabbana_duas.json", "rabbana:5")["arabic_text"],
        english_text=_load_item("rabbana_duas.json", "rabbana:5")["english_text"],
        reference_ar="سورة البقرة - آية ٢٨٦",
        reference_en="Surah Al-Baqarah (2:286)",
        source_url="https://quran.com/2/286?translations=20",
    )
    assert parse_canonical_post_from_caption(format_caption(q286)) == (
        "quran:2:286",
        "quran",
        False,
        None,
    )


def test_parse_dua_disambiguates_intra_file_url_and_norm_ar_collisions():
    adhkar = json.loads(Path("data/adhkar_curated.json").read_text(encoding="utf-8"))
    # muslim:1342a appears 3 times with distinct Arabic text
    muslim_1342_entries = [x for x in adhkar if "muslim:1342a" in x.get("source_url", "")]
    assert len(muslim_1342_entries) == 3
    for raw in muslim_1342_entries:
        post = _post_from_data("adhkar_curated.json", raw["id"], "dua")
        parsed = parse_canonical_post_from_caption(format_caption(post))
        assert parsed == (raw["id"], "dua", False, None)

    # dua:evening:9 vs dua:arafah:1 collide on normalized arabic_text -> URL breaks tie
    for did in ("dua:evening:9", "dua:arafah:1"):
        post = _post_from_data("adhkar_curated.json", did, "dua")
        parsed = parse_canonical_post_from_caption(format_caption(post))
        assert parsed == (did, "dua", False, None)

    # Curated dua:prophetic:1 wins over identical fallback dua:fallback:1
    prophetic1 = _post_from_data("adhkar_curated.json", "dua:prophetic:1", "dua")
    parsed_p1 = parse_canonical_post_from_caption(format_caption(prophetic1))
    assert parsed_p1 == ("dua:prophetic:1", "dua", False, None)


def test_reconcile_state_from_posts_chronological_idempotent_and_preserves_theme():
    initial = PublishState(
        published_ids=["calendar:2026-12-20"],
        last_type="calendar",
        last_theme_index=4,
        last_published_at="2026-12-20T08:01:42+00:00",
        recent_types=["calendar"],
        recent_topics=["guidance"],
        last_format="photo",
        published_by_type={"calendar": ["calendar:2026-12-20"]},
    )

    r1_cap = format_caption(_post_from_data("rabbana_duas.json", "rabbana:1", "rabbana_dua"))
    q94_cap = format_caption(
        PostContent(
            id="quran:94:5",
            content_type="quran",
            arabic_text="فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا",
            english_text="Ease.",
            reference_ar="سورة الشرح",
            reference_en="Surah Ash-Sharh (94:5)",
            source_url="https://quran.com/94/5",
        )
    )
    cal_cap = format_caption(
        PostContent(
            id="calendar:2026-12-20",
            content_type="calendar",
            arabic_text="10 رجب",
            english_text="10 Rajab",
            reference_ar="التقويم",
            reference_en="Calendar",
            calendar_data={"gregorian_en": "Sunday, 20 December 2026"},
        )
    )

    posts = [
        # Already published -> skipped
        {"id": "p0", "text": cal_cap, "created_time": "2026-12-20T08:01:42+0000", "post_format": "photo"},
        # Dual Graph representation for quran:94:5 (photo stub + reel) -> merged as reel
        {"id": "pg_vid", "text": q94_cap, "created_time": "2026-12-20T14:00:00+0000", "post_format": "photo"},
        {"id": "vid", "text": q94_cap, "created_time": "2026-12-20T14:00:01+0000", "post_format": "reel"},
        # Earlier unseen rabbana:1 photo
        {"id": "p1", "text": r1_cap, "created_time": "2026-12-20T11:00:00+0000", "post_format": "photo"},
        # Unknown caption -> safely ignored
        {"id": "p_unknown", "text": "Hello followers!", "created_time": "2026-12-20T15:00:00+0000", "post_format": "photo"},
    ]

    updated, recovered = reconcile_state_from_posts(initial, posts)
    assert recovered == ["rabbana:1", "quran:94:5"]
    assert updated.published_ids == ["calendar:2026-12-20", "rabbana:1", "quran:94:5"]
    assert updated.last_theme_index == 4
    assert updated.last_type == "quran"
    assert updated.last_format == "reel"
    assert updated.last_quran_was_video is True
    assert updated.last_rabbana_dua_was_video is False
    assert updated.last_published_at == "2026-12-20T14:00:00+00:00"
    assert updated.recent_types == ["calendar", "rabbana_dua", "quran"]
    assert updated.recent_topics == ["guidance", "acceptance"]
    assert updated.published_by_type["rabbana_dua"] == ["rabbana:1"]
    assert updated.published_by_type["quran"] == ["quran:94:5"]

    # Replaying again is completely idempotent
    replayed, recovered_again = reconcile_state_from_posts(updated, posts)
    assert recovered_again == []
    assert replayed == updated

    # Older unseen post does NOT regress last_published_at
    older_post = _post_from_data("seerah_curated.json", "seerah:2", "seerah")
    after_old, rec_old = reconcile_state_from_posts(
        updated,
        [
            {
                "id": "old_s",
                "text": format_caption(older_post),
                "created_time": "2026-12-19T10:00:00+0000",
                "post_format": "carousel",
            }
        ],
    )
    assert rec_old == ["seerah:2"]
    assert after_old.last_published_at == "2026-12-20T14:00:00+00:00"


def test_reconcile_state_from_facebook_fail_open_and_redacts_token(capsys):
    state = PublishState(published_ids=["quran:1:1"])
    assert reconcile_state_from_facebook(state, page_id="", access_token="tok") == (state, [])
    assert reconcile_state_from_facebook(state, page_id="123", access_token="") == (state, [])

    secret = "secret-reconcile-token-42"
    with patch("src.state_reconciler.fetch_recent_posts", side_effect=RuntimeError(f"boom {secret}")):
        res_state, recovered = reconcile_state_from_facebook(
            state,
            page_id="123",
            access_token=secret,
        )
    assert res_state == state
    assert recovered == []
    out = capsys.readouterr().out
    assert "[WARN]" in out
    assert secret not in out
    assert "[REDACTED]" in out
