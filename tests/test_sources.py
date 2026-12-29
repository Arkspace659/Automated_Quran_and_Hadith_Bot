"""Unit tests for Quran and Hadith source clients."""

from __future__ import annotations

import responses

from src.sources.hadith_client import (
    fetch_random_hadith,
    fetch_specific_hadith,
    load_fallback_content,
    parse_sunnah_reference,
)
from src.sources.quran_client import (
    MAX_TAFSIR_AR_CHARS,
    MAX_TAFSIR_EN_CHARS,
    TAFSIR_SOURCE_AR,
    TAFSIR_SOURCE_EN,
    _clean_tafsir_html,
    fetch_random_ayah,
    fetch_specific_ayah,
    to_arabic_numerals,
)


def test_to_arabic_numerals():
    assert to_arabic_numerals(255) == "٢٥٥"
    assert to_arabic_numerals(1) == "١"


def test_clean_tafsir_html_headings_punctuation_and_truncation():
    raw = (
        "<h2>The Virtue of Ayat al-Kursi</h2>"
        "<p>This is <strong>Ayat al-Kursi</strong> , the greatest Ayah ! "
        "It affirms Allah&#x27;s sovereignty .</p>"
    )
    assert (
        _clean_tafsir_html(raw)
        == "The Virtue of Ayat al-Kursi — This is Ayat al-Kursi, the greatest Ayah! It affirms Allah's sovereignty."
    )
    ar_raw = "<h3>فضل آية الكرسي</h3><p>هذه أعظم آية في كتاب الله ، وفيها التوحيد الخالص ؛</p>"
    assert _clean_tafsir_html(ar_raw) == "فضل آية الكرسي — هذه أعظم آية في كتاب الله، وفيها التوحيد الخالص؛"
    assert _clean_tafsir_html("<h2>Heading Only</h2>") == "Heading Only"
    assert _clean_tafsir_html("") == ""

    long_html = "<p>" + ("word " * 140) + "</p>"
    cleaned = _clean_tafsir_html(long_html, max_chars=MAX_TAFSIR_EN_CHARS)
    assert "<p>" not in cleaned
    assert cleaned.endswith("...")
    assert len(cleaned) <= MAX_TAFSIR_EN_CHARS + 3


def test_parse_sunnah_reference():
    assert parse_sunnah_reference(4523) == (4523, "4523")
    assert parse_sunnah_reference("370") == (370, "370")
    assert parse_sunnah_reference("80.01") == (80, "80a")
    assert parse_sunnah_reference("1162.03") == (1162, "1162c")
    assert parse_sunnah_reference("715.26") == (715, "715z")
    assert parse_sunnah_reference(None) is None
    assert parse_sunnah_reference("0") is None
    assert parse_sunnah_reference("100.27") is None


@responses.activate
def test_fetch_random_ayah_success(monkeypatch):
    monkeypatch.setattr("src.sources.quran_client.random.randint", lambda a, b: 262)
    responses.add(
        responses.GET,
        "https://api.alquran.cloud/v1/ayah/262/editions/quran-uthmani,en.sahih,ar.minshawi",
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
                {
                    "audio": "https://cdn.islamic.network/quran/audio/128/ar.minshawi/262.mp3",
                    "numberInSurah": 255,
                    "surah": {"number": 2, "englishName": "Al-Baqara"},
                },
            ],
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/14/by_ayah/2:255",
        json={
            "tafsir": {
                "resource_id": 14,
                "text": "<h2>آية الكرسي</h2><p>هذه آية الكرسي ، ولها شأن عظيم .</p>",
            }
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/169/by_ayah/2:255",
        json={
            "tafsir": {
                "resource_id": 169,
                "text": "<h2>Ayat al-Kursi</h2><p>This is <strong>Ayat al-Kursi</strong> , the greatest Ayah in the Quran.</p>",
            }
        },
        status=200,
    )

    post = fetch_random_ayah(exclude_ids=set(), max_retries=1)
    assert post is not None
    assert post.id == "quran:2:255"
    assert post.content_type == "quran"
    assert "سُورَةُ البَقَرَةِ" in post.reference_ar
    assert "Al-Baqara (2:255)" in post.reference_en
    assert post.source_url == "https://quran.com/2/255?translations=20"
    assert post.audio_url == "https://cdn.islamic.network/quran/audio/128/ar.minshawi/262.mp3"
    assert post.tafsir_ar == "آية الكرسي — هذه آية الكرسي، ولها شأن عظيم."
    assert post.tafsir_en == "Ayat al-Kursi — This is Ayat al-Kursi, the greatest Ayah in the Quran."
    assert post.tafsir_source_ar == TAFSIR_SOURCE_AR == "تفسير ابن كثير"
    assert post.tafsir_source_en == TAFSIR_SOURCE_EN == "Tafsir Ibn Kathir"
    assert all("ar.muyassar" not in call.request.url for call in responses.calls)


@responses.activate
def test_fetch_random_ayah_two_editions_backward_compat(monkeypatch):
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

    post = fetch_random_ayah(
        exclude_ids=set(), max_retries=1, include_audio=False, include_tafsir=False
    )
    assert post is not None
    assert post.id == "quran:2:255"
    assert post.audio_url == ""
    assert post.tafsir_ar == ""
    assert post.tafsir_en == ""
    assert post.tafsir_source_ar == ""
    assert post.tafsir_source_en == ""


@responses.activate
def test_fetch_specific_ayah_success():
    responses.add(
        responses.GET,
        "https://api.alquran.cloud/v1/ayah/18:10/editions/quran-uthmani,en.asad,ar.minshawi",
        json={
            "code": 200,
            "data": [
                {
                    "text": "رَبَّنَآ ءَاتِنَا مِن لَّدُنكَ رَحْمَةً",
                    "numberInSurah": 10,
                    "surah": {
                        "number": 18,
                        "name": "سُورَةُ الكَهْفِ",
                        "englishName": "Al-Kahf",
                    },
                },
                {
                    "text": "O our Sustainer! Bestow on us grace from Thyself.",
                    "numberInSurah": 10,
                    "surah": {"number": 18, "englishName": "Al-Kahf"},
                },
                {
                    "audio": "https://cdn.islamic.network/quran/audio/128/ar.minshawi/2150.mp3",
                    "numberInSurah": 10,
                    "surah": {"number": 18, "englishName": "Al-Kahf"},
                },
            ],
        },
        status=200,
    )
    long_ar_tafsir = "<p>" + ("كلمة " * 140) + "</p>"
    long_en_tafsir = "<p>" + ("word " * 140) + "</p>"
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/14/by_ayah/18:10",
        json={"tafsir": {"text": long_ar_tafsir}},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/169/by_ayah/18:10",
        json={"tafsir": {"text": long_en_tafsir}},
        status=200,
    )

    post = fetch_specific_ayah(18, 10, translation_edition="en.asad")
    assert post is not None
    assert post.id == "quran:18:10"
    assert post.content_type == "quran"
    assert "Al-Kahf (18:10)" in post.reference_en
    assert post.audio_url == "https://cdn.islamic.network/quran/audio/128/ar.minshawi/2150.mp3"
    assert "<p>" not in post.tafsir_ar
    assert post.tafsir_ar.endswith("...")
    assert len(post.tafsir_ar) <= MAX_TAFSIR_AR_CHARS + 3
    assert "<p>" not in post.tafsir_en
    assert post.tafsir_en.endswith("...")
    assert len(post.tafsir_en) <= MAX_TAFSIR_EN_CHARS + 3
    assert post.tafsir_source_ar == "تفسير ابن كثير"
    assert post.tafsir_source_en == "Tafsir Ibn Kathir"


@responses.activate
def test_fetch_specific_ayah_tafsir_errors_do_not_break_fetch():
    responses.add(
        responses.GET,
        "https://api.alquran.cloud/v1/ayah/94:5/editions/quran-uthmani,en.sahih,ar.minshawi",
        json={
            "code": 200,
            "data": [
                {
                    "text": "فَإِنَّ مَعَ ٱلْعُسْرِ يُسْرًا",
                    "numberInSurah": 5,
                    "surah": {"number": 94, "name": "سُورَةُ الشَّرْحِ", "englishName": "Ash-Sharh"},
                },
                {
                    "text": "For indeed, with hardship [will be] ease.",
                    "numberInSurah": 5,
                    "surah": {"number": 94, "englishName": "Ash-Sharh"},
                },
                {
                    "audio": "https://cdn.islamic.network/quran/audio/128/ar.minshawi/6095.mp3",
                    "numberInSurah": 5,
                    "surah": {"number": 94, "englishName": "Ash-Sharh"},
                },
            ],
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/14/by_ayah/94:5",
        json={"error": "upstream error"},
        status=500,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/169/by_ayah/94:5",
        json={"error": "upstream error"},
        status=500,
    )

    post = fetch_specific_ayah(94, 5)
    assert post is not None
    assert post.id == "quran:94:5"
    assert post.tafsir_ar == ""
    assert post.tafsir_en == ""
    assert post.tafsir_source_ar == ""
    assert post.tafsir_source_en == ""


@responses.activate
def test_fetch_specific_ayah_partial_tafsir_sets_source_labels():
    responses.add(
        responses.GET,
        "https://api.alquran.cloud/v1/ayah/94:6/editions/quran-uthmani,en.sahih,ar.minshawi",
        json={
            "code": 200,
            "data": [
                {
                    "text": "إِنَّ مَعَ ٱلْعُسْرِ يُسْرًا",
                    "numberInSurah": 6,
                    "surah": {"number": 94, "name": "سُورَةُ الشَّرْحِ", "englishName": "Ash-Sharh"},
                },
                {
                    "text": "Indeed, with hardship [will be] ease.",
                    "numberInSurah": 6,
                    "surah": {"number": 94, "englishName": "Ash-Sharh"},
                },
                {
                    "audio": "https://cdn.islamic.network/quran/audio/128/ar.minshawi/6096.mp3",
                    "numberInSurah": 6,
                    "surah": {"number": 94, "englishName": "Ash-Sharh"},
                },
            ],
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/14/by_ayah/94:6",
        json={"tafsir": {"text": "<p>تأكيد أن مع العسر يسراً.</p>"}},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.quran.com/api/v4/tafsirs/169/by_ayah/94:6",
        json={"error": "upstream error"},
        status=500,
    )

    post = fetch_specific_ayah(94, 6)
    assert post is not None
    assert post.tafsir_ar == "تأكيد أن مع العسر يسراً."
    assert post.tafsir_en == ""
    assert post.tafsir_source_ar == "تفسير ابن كثير"
    assert post.tafsir_source_en == "Tafsir Ibn Kathir"


@responses.activate
def test_fetch_random_ayah_rejects_mismatch(monkeypatch):
    monkeypatch.setattr("src.sources.quran_client.random.randint", lambda a, b: 262)
    responses.add(
        responses.GET,
        "https://api.alquran.cloud/v1/ayah/262/editions/quran-uthmani,en.sahih,ar.minshawi",
        json={
            "code": 200,
            "data": [
                {"text": "آية", "numberInSurah": 255, "surah": {"number": 2}},
                {"text": "Wrong verse", "numberInSurah": 256, "surah": {"number": 2}},
            ],
        },
        status=200,
    )

    assert fetch_random_ayah(exclude_ids=set(), max_retries=1) is None


@responses.activate
def test_fetch_random_hadith_success(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: seq[0])
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: 1)

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-bukhari/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-bukhari/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "Actions are judged by intentions.",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )

    post = fetch_random_hadith(
        collections=["bukhari"], exclude_ids=set(), max_retries=1, index_path=None
    )
    assert post is not None
    assert post.id == "hadith:bukhari:1"
    assert post.content_type == "hadith"
    assert post.reference_ar == "صحيح البخاري - حديث رقم ١"
    assert post.reference_en == "Sahih al-Bukhari 1"
    assert post.source_url == "https://sunnah.com/bukhari:1"


@responses.activate
def test_fetch_random_hadith_muslim_decimal_mapping(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: "muslim")
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: 1851)

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-muslim/1851.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1851,
                    "arabicnumber": "793.04",
                    "text": "أُعْطِيَ مِزْمَارًا مِنْ مَزَامِيرِ آلِ دَاوُدَ",
                    "reference": {"book": 6, "hadith": 279},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-muslim/1851.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1851,
                    "arabicnumber": "793.04",
                    "text": "He has been given a flute from the flutes of the family of David.",
                    "reference": {"book": 6, "hadith": 279},
                }
            ]
        },
        status=200,
    )

    post = fetch_random_hadith(
        collections=["muslim"], exclude_ids=set(), max_retries=1, index_path=None
    )
    assert post is not None
    assert post.id == "hadith:muslim:793d"
    assert post.reference_en == "Sahih Muslim 793d"
    assert post.reference_ar == "صحيح مسلم - حديث رقم ٧٩٣ (كتاب ٦، حديث ٢٧٩)"
    assert post.source_url == "https://sunnah.com/muslim:793d"


@responses.activate
def test_fetch_random_hadith_rejects_mismatched_metadata(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: "muslim")
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: 2748)

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-muslim/2748.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 2748,
                    "arabicnumber": "1162.03",
                    "text": "متن صحيح",
                    "reference": {"book": 13, "hadith": 254},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-muslim/2748.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 2748,
                    "arabicnumber": "2748",
                    "text": "Mismatched hadith text.",
                    "reference": {"book": 50, "hadith": 11},
                }
            ]
        },
        status=200,
    )

    assert fetch_random_hadith(
        collections=["muslim"], exclude_ids=set(), max_retries=1, index_path=None
    ) is None


@responses.activate
def test_fetch_random_hadith_rejects_chain_stubs_and_missing_arabicnumber(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: "muslim")
    nums = iter([213, 2748])
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: next(nums))

    # First try: Book 0 entry without arabicnumber
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-muslim/213.json",
        json={"hadiths": [{"hadithnumber": 213, "text": "مقدمة", "reference": {"book": 0, "hadith": 213}}]},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-muslim/213.json",
        json={"hadiths": [{"hadithnumber": 213, "text": "Introduction", "reference": {"book": 0, "hadith": 213}}]},
        status=200,
    )

    # Second try: Chain-only stub (1162c / hadithnumber 2748)
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-muslim/2748.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 2748,
                    "arabicnumber": "1162.03",
                    "text": "وَحَدَّثَنَاهُ عُبَيْدُ اللَّهِ بْنُ مُعَاذٍ، كُلُّهُمْ عَنْ شُعْبَةَ، بِهَذَا الإِسْنَادِ‏.‏",
                    "reference": {"book": 13, "hadith": 254},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-muslim/2748.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 2748,
                    "arabicnumber": "1162.03",
                    "text": "This hadith has been narrated by Shu'ba with the same chain of transmitters",
                    "reference": {"book": 13, "hadith": 254},
                }
            ]
        },
        status=200,
    )

    assert fetch_random_hadith(
        collections=["muslim"], exclude_ids=set(), max_retries=2, index_path=None
    ) is None


@responses.activate
def test_fetch_random_hadith_uses_prefiltered_index(tmp_path):
    import json

    index_file = tmp_path / "valid_hadith_index.json"
    index_file.write_text(
        json.dumps(
            {
                "bukhari": [
                    {"n": 1, "slug": "1", "ar_len": 25, "en_len": 35},
                    {"n": 2, "slug": "2", "ar_len": 900, "en_len": 900},
                ],
                "muslim": [
                    {"n": 1851, "slug": "793d", "ar_len": 40, "en_len": 60},
                ],
            }
        ),
        encoding="utf-8",
    )

    # Exclude bukhari:1, while bukhari:2 exceeds max_chars_ar/en -> only muslim:793d remains
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-muslim/1851.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1851,
                    "arabicnumber": "793.04",
                    "text": "أُعْطِيَ مِزْمَارًا مِنْ مَزَامِيرِ آلِ دَاوُدَ",
                    "reference": {"book": 6, "hadith": 279},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-muslim/1851.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1851,
                    "arabicnumber": "793.04",
                    "text": "He has been given a flute from the flutes of the family of David.",
                    "reference": {"book": 6, "hadith": 279},
                }
            ]
        },
        status=200,
    )

    post = fetch_random_hadith(
        collections=["bukhari", "muslim"],
        exclude_ids={"hadith:bukhari:1"},
        max_chars_ar=420,
        max_chars_en=450,
        max_retries=1,
        index_path=index_file,
    )
    assert post is not None
    assert post.id == "hadith:muslim:793d"
    assert post.source_url == "https://sunnah.com/muslim:793d"


def test_load_fallback_content():
    quran_post = load_fallback_content("data/fallback_content.json", "quran")
    hadith_post = load_fallback_content("data/fallback_content.json", "hadith")
    assert quran_post is not None and quran_post.content_type == "quran"
    assert hadith_post is not None and hadith_post.content_type == "hadith"


@responses.activate
def test_fetch_random_hadith_nawawi40(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: "nawawi40")
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: 1)

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-nawawi/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-nawawi/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "Actions are but by intentions.",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )

    post = fetch_random_hadith(
        collections=["nawawi40"], exclude_ids=set(), max_retries=1, index_path=None
    )
    assert post is not None
    assert post.id == "hadith:nawawi40:1"
    assert post.reference_ar == "الأربعون النووية - حديث رقم ١"
    assert post.reference_en == "40 Hadith Nawawi 1"
    assert post.source_url == "https://sunnah.com/nawawi40:1"


@responses.activate
def test_fetch_random_hadith_riyadussalihin(monkeypatch):
    monkeypatch.setattr("src.sources.hadith_client.random.choice", lambda seq: "riyadussalihin")
    monkeypatch.setattr("src.sources.hadith_client.random.randint", lambda a, b: 1)

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-riyadussalihin/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-riyadussalihin/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "The deeds are considered by the intentions.",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )

    post = fetch_random_hadith(
        collections=["riyadussalihin"], exclude_ids=set(), max_retries=1, index_path=None
    )
    assert post is not None
    assert post.id == "hadith:riyadussalihin:1"
    assert post.reference_ar == "رياض الصالحين - حديث رقم ١"
    assert post.reference_en == "Riyad as-Salihin 1"
    assert post.source_url == "https://sunnah.com/riyadussalihin:1"


@responses.activate
def test_fetch_specific_hadith_success():
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-bukhari/858.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 858,
                    "arabicnumber": 858,
                    "text": "لَا يَقْعُدْ أَحَدُكُمْ يَوْمَ الْجُمُعَةِ",
                    "reference": {"book": 11, "hadith": 1},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-bukhari/858.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 858,
                    "arabicnumber": 858,
                    "text": "The Prophet (ﷺ) said about Jumu'ah prayer.",
                    "reference": {"book": 11, "hadith": 1},
                }
            ]
        },
        status=200,
    )

    post = fetch_specific_hadith("bukhari", 858)
    assert post is not None
    assert post.id == "hadith:bukhari:858"
    assert post.content_type == "hadith"
    assert post.reference_ar == "صحيح البخاري - حديث رقم ٨٥٨"
    assert post.reference_en == "Sahih al-Bukhari 858"
    assert post.source_url == "https://sunnah.com/bukhari:858"


@responses.activate
def test_fetch_specific_hadith_tirmidhi_accepts_sahih_and_rejects_daif():
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-tirmidhi/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "لَا تُقْبَلُ صَلَاةٌ بِغَيْرِ طُهُورٍ",
                    "reference": {"book": 1, "hadith": 1},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-tirmidhi/1.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 1,
                    "arabicnumber": 1,
                    "text": "Prayer is not accepted without purification.",
                    "reference": {"book": 1, "hadith": 1},
                    "grades": [{"name": "Al-Albani", "grade": "Sahih"}],
                }
            ]
        },
        status=200,
    )

    post = fetch_specific_hadith("tirmidhi", 1)
    assert post is not None
    assert post.id == "hadith:tirmidhi:1"
    assert post.reference_ar == "جامع الترمذي - حديث رقم ١"
    assert post.reference_en == "Jami' at-Tirmidhi 1"
    assert post.source_url == "https://sunnah.com/tirmidhi:1"

    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-abudawud/999.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 999,
                    "arabicnumber": 999,
                    "text": "نص تجريبي",
                    "reference": {"book": 2, "hadith": 1},
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-abudawud/999.json",
        json={
            "hadiths": [
                {
                    "hadithnumber": 999,
                    "arabicnumber": 999,
                    "text": "Weak narration test.",
                    "reference": {"book": 2, "hadith": 1},
                    "grades": [{"name": "Al-Albani", "grade": "Da'if"}],
                }
            ]
        },
        status=200,
    )

    assert fetch_specific_hadith("abudawud", 999) is None


def test_fetch_curated_seerah_populates_hooks_and_topic_cooldown(tmp_path):
    import json
    from src.sources.seerah_client import fetch_curated_seerah

    sample = [
        {
            "id": "seerah:t1",
            "title_ar": "عنوان ١",
            "title_en": "Title 1",
            "hook_ar": "خطاف ١",
            "hook_en": "Hook 1",
            "arabic_text": "نص عربي ١",
            "english_text": "English text 1",
            "lesson_ar": "درس ١",
            "lesson_en": "Lesson 1",
            "reference_ar": "البخاري ١",
            "reference_en": "Bukhari 1",
            "source_url": "https://sunnah.com/bukhari:1",
            "topic_tag": "mercy",
        },
        {
            "id": "seerah:t2",
            "title_ar": "عنوان ٢",
            "title_en": "Title 2",
            "hook_ar": "خطاف ٢",
            "hook_en": "Hook 2",
            "arabic_text": "نص عربي ٢",
            "english_text": "English text 2",
            "lesson_ar": "درس ٢",
            "lesson_en": "Lesson 2",
            "reference_ar": "مسلم ٢",
            "reference_en": "Muslim 2",
            "source_url": "https://sunnah.com/muslim:2",
            "topic_tag": "patience",
        },
    ]
    data_file = tmp_path / "seerah.json"
    data_file.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

    # Cooldown on "mercy" forces selection of "patience"
    post = fetch_curated_seerah(data_path=data_file, recent_topics=["charity", "mercy"])
    assert post is not None
    assert post.id == "seerah:t2"
    assert post.hook_ar == "خطاف ٢"
    assert post.hook_en == "Hook 2"
    assert post.topic_tag == "patience"

    # If all topics are in recent_topics[-3:], falls back to all candidates instead of returning None
    fallback = fetch_curated_seerah(
        data_path=data_file,
        recent_topics=["old_topic", "mercy", "patience"],
    )
    assert fallback is not None
    assert fallback.id in {"seerah:t1", "seerah:t2"}


def test_fetch_curated_seerah_weighted_scoring_and_occasion_fit(tmp_path, monkeypatch):
    import json
    from src.sources.seerah_client import fetch_curated_seerah

    sample = [
        {
            "id": "seerah:plain",
            "title_ar": "عادي",
            "title_en": "Plain",
            "arabic_text": "نص عادي",
            "english_text": "Plain text",
            "reference_ar": "سيرة",
            "reference_en": "Sirah",
            "source_url": "",
            "topic_tag": "history",
        },
        {
            "id": "seerah:boosted",
            "title_ar": "مميز",
            "title_en": "Boosted",
            "hook_ar": "خطاف قوي",
            "hook_en": "Strong hook",
            "arabic_text": "نص مميز",
            "english_text": "Boosted text",
            "reference_ar": "البخاري",
            "reference_en": "Bukhari",
            "source_url": "https://sunnah.com/bukhari:3231",
            "topic_tag": "mercy",
        },
    ]
    data_file = tmp_path / "seerah_weighted.json"
    data_file.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

    captured_weights = []

    def fake_choices(population, weights=None, k=1):
        captured_weights.append(list(weights))
        return [population[-1]]

    monkeypatch.setattr("src.sources.seerah_client.random.choices", fake_choices)
    post = fetch_curated_seerah(data_path=data_file, occasion_tag="jumuah")
    assert post is not None
    assert post.id == "seerah:boosted"
    assert post.hook_ar == "خطاف قوي"
    assert post.hook_en == "Strong hook"
    assert len(captured_weights) == 1
    assert captured_weights[0][1] > captured_weights[0][0]
