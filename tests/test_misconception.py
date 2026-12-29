"""Unit tests for curated misconceptions Q&A dataset and client."""

from __future__ import annotations

import json
from pathlib import Path

from src.sources.misconception_client import (
    DEFAULT_MISCONCEPTIONS_PATH,
    fetch_curated_misconception,
)

MISCONCEPTIONS_PATH = Path("data/misconceptions_curated.json")


def test_misconceptions_curated_json_schema_and_limits():
    with open(MISCONCEPTIONS_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)

    assert len(entries) >= 20
    required_keys = {
        "id",
        "question_ar",
        "question_en",
        "arabic_text",
        "english_text",
        "reference_ar",
        "reference_en",
        "source_url",
        "tafsir_ar",
        "tafsir_en",
        "tafsir_source_ar",
        "tafsir_source_en",
    }

    seen_ids: set[str] = set()
    for idx, item in enumerate(entries, start=1):
        assert required_keys.issubset(item.keys())
        assert item["id"] == f"misconception:{idx}"
        assert item["id"] not in seen_ids
        seen_ids.add(item["id"])
        assert item["question_ar"].strip()
        assert item["question_en"].strip()
        assert 0 < len(item["arabic_text"]) <= 320
        assert 0 < len(item["english_text"]) <= 360
        assert item["reference_ar"].strip()
        assert item["reference_en"].strip()
        assert item["source_url"].startswith(("https://quran.com/", "https://sunnah.com/"))
        assert item["tafsir_ar"].strip()
        assert item["tafsir_en"].strip()
        assert item["tafsir_source_ar"].strip()
        assert item["tafsir_source_en"].strip()


def test_fetch_curated_misconception_returns_post_content():
    post = fetch_curated_misconception(path=DEFAULT_MISCONCEPTIONS_PATH)
    assert post is not None
    assert post.content_type == "misconception"
    assert post.id.startswith("misconception:")
    assert post.question_ar
    assert post.question_en
    assert post.arabic_text
    assert post.english_text
    assert post.reference_ar
    assert post.reference_en
    assert post.source_url.startswith(("https://quran.com/", "https://sunnah.com/"))
    assert post.tafsir_ar
    assert post.tafsir_en
    assert post.tafsir_source_ar
    assert post.tafsir_source_en


def test_fetch_curated_misconception_deduplication_and_wrap_around():
    with open(MISCONCEPTIONS_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)

    all_ids = {item["id"] for item in entries}
    remaining_id = "misconception:7"
    exclude_most = all_ids - {remaining_id}

    post = fetch_curated_misconception(exclude_ids=exclude_most, path=MISCONCEPTIONS_PATH)
    assert post is not None
    assert post.id == remaining_id

    # When all IDs are excluded, wrap-around fallback still returns a valid entry.
    wrapped = fetch_curated_misconception(exclude_ids=all_ids, path=MISCONCEPTIONS_PATH)
    assert wrapped is not None
    assert wrapped.id in all_ids


def test_fetch_curated_misconception_missing_or_invalid_file(tmp_path):
    missing = tmp_path / "does_not_exist.json"
    assert fetch_curated_misconception(path=missing) is None

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not valid json", encoding="utf-8")
    assert fetch_curated_misconception(path=bad_json) is None
