"""Unit tests for Quran and Hadith source clients."""

from __future__ import annotations

import responses

from src.sources.hadith_client import fetch_random_hadith, load_fallback_content
from src.sources.quran_client import fetch_random_ayah, to_arabic_numerals


def test_to_arabic_numerals():
    assert to_arabic_numerals(255) == "٢٥٥"
    assert to_arabic_numerals(1) == "١"


@responses.activate
def test_fetch_random_ayah_success(monkeypatch):
    monkeypatch.setattr("src.sources.quran_client.random.randint", lambda a, b: 262)
    responses.add(
        responses.GET,
        "https://api.alquran.cloud/v1/ayah/262/editions/quran-uthmani,en.sahih",
        json={
            "code": 200,
            "data": [
                {
                    "text": "ٱللَّهُ لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْحَىُّ ٱلْقَيُّومُ",
                    "numberInSurah": 255,
                    "surah": {
                        "number": 2,
                        "name": "سُورَةُ البَقَرَةِ",
                        "englishName": "Al-Baqara",
                    },
                },
                {
                    "text": "Allah - there is no deity except Him, the Ever-Living, the Sustainer of [all] existence.",
                    "numberInSurah": 255,
                    "surah": {"number": 2, "englishName": "Al-Baqara"},
                },
            ],
        },
        status=200,
    )

    post = fetch_random_ayah(exclude_ids=set(), max_retries=1)
    assert post is not None
    assert post.id == "quran:2:255"
    assert post.content_type == "quran"
    assert "سُورَةُ البَقَرَةِ" in post.reference_ar
    assert "Al-Baqara (2:255)" in post.reference_en


@responses.activate
def test_fetch_random_hadith_success(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: seq[0])
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: 1)

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-bukhari/1.json",
        json={"hadiths": [{"text": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ"}]},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-bukhari/1.json",
        json={"hadiths": [{"text": "Actions are judged by intentions."}]},
        status=200,
    )

    post = fetch_random_hadith(collections=["bukhari"], exclude_ids=set(), max_retries=1)
    assert post is not None
    assert post.id == "hadith:bukhari:1"
    assert post.content_type == "hadith"
    assert "Sahih al-Bukhari 1" == post.reference_en


def test_load_fallback_content():
    quran_post = load_fallback_content("data/fallback_content.json", "quran")
    hadith_post = load_fallback_content("data/fallback_content.json", "hadith")
    assert quran_post is not None and quran_post.content_type == "quran"
    assert hadith_post is not None and hadith_post.content_type == "hadith"
