"""Tests for curated Adhkar/Dua client and Islamic calendar scheduler."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

from hijridate import Hijri

from src.sources.calendar_scheduler import (
    OCCASION_HADITHS,
    OCCASION_QURAN_AYAHS,
    build_calendar_post,
    fetch_moroccan_prayer_times,
    get_islamic_occasion,
    get_preferred_hadith,
    get_preferred_quran_ayah,
    is_calendar_alert_day,
)
from src.sources.dua_client import fetch_curated_dua, fetch_rabbana_dua
from src.sources.seerah_client import fetch_curated_seerah

ADHKAR_PATH = Path("data/adhkar_curated.json")
RABBANA_PATH = Path("data/rabbana_duas.json")
SEERAH_PATH = Path("data/seerah_curated.json")


def test_adhkar_curated_json_schema_and_limits():
    with open(ADHKAR_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)

    assert len(entries) >= 60
    valid_categories = {
        "morning_adhkar",
        "evening_adhkar",
        "prophetic_dua",
        "sleep_waking",
        "istighfar",
        "distress_relief",
        "parents_family",
        "travel",
        "jumuah",
        "ramadan",
        "arafah",
        "dhul_hijjah",
        "ashura",
        "eid",
        "white_days",
    }
    required_keys = {
        "id",
        "category",
        "arabic_text",
        "english_text",
        "reference_ar",
        "reference_en",
        "source_url",
        "occasion_tag",
    }

    seen_ids: set[str] = set()
    for item in entries:
        assert required_keys.issubset(item.keys())
        assert item["id"] not in seen_ids
        seen_ids.add(item["id"])
        assert item["category"] in valid_categories
        assert 0 < len(item["arabic_text"]) <= 420
        assert 0 < len(item["english_text"]) <= 450
        assert item["reference_ar"]
        assert item["reference_en"]
        assert item["source_url"].startswith("https://")


def test_fetch_curated_dua_time_of_day_morning():
    post = fetch_curated_dua(now=datetime(2025, 1, 15, 7, 30), data_path=ADHKAR_PATH)
    assert post is not None
    assert post.content_type == "dua"
    assert post.id.startswith("dua:morning:")


def test_fetch_curated_dua_time_of_day_evening():
    post = fetch_curated_dua(now=datetime(2025, 1, 15, 18, 0), data_path=ADHKAR_PATH)
    assert post is not None
    assert post.content_type == "dua"
    assert post.id.startswith("dua:evening:")


def test_fetch_curated_dua_time_of_day_istighfar_and_sleep_waking():
    midday_post = fetch_curated_dua(now=datetime(2025, 1, 15, 13, 0), data_path=ADHKAR_PATH)
    assert midday_post is not None
    assert midday_post.content_type == "dua"
    assert midday_post.id.startswith("dua:istighfar:")

    for hour in (23, 2):
        night_post = fetch_curated_dua(now=datetime(2025, 1, 15, hour, 0), data_path=ADHKAR_PATH)
        assert night_post is not None
        assert night_post.content_type == "dua"
        assert night_post.id.startswith("dua:sleep_waking:")


def test_fetch_curated_dua_explicit_category():
    post = fetch_curated_dua(category="jumuah", data_path=ADHKAR_PATH)
    assert post is not None
    assert post.id.startswith("dua:jumuah:")
    assert post.occasion_tag == "jumuah"


def test_fetch_curated_dua_deduplication_and_fallback():
    with open(ADHKAR_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)

    morning_ids = {e["id"] for e in entries if e["category"] == "morning_adhkar"}
    all_ids = {e["id"] for e in entries}

    # Exhaust morning category at 07:00 -> falls back to another unposted dua
    fallback_post = fetch_curated_dua(
        exclude_ids=morning_ids,
        now=datetime(2025, 1, 15, 7, 0),
        data_path=ADHKAR_PATH,
    )
    assert fallback_post is not None
    assert fallback_post.id not in morning_ids

    # Exhaust all entries -> wraps around and still returns a valid PostContent
    wrapped = fetch_curated_dua(
        exclude_ids=all_ids,
        now=datetime(2025, 1, 15, 7, 0),
        data_path=ADHKAR_PATH,
    )
    assert wrapped is not None
    assert wrapped.id in all_ids


def test_fetch_curated_dua_missing_file(tmp_path: Path):
    result = fetch_curated_dua(data_path=tmp_path / "nonexistent.json")
    assert result is None


def test_get_islamic_occasion_jumuah_and_ordinary():
    # 18 Rajab 1446 = 2025-01-18 (Saturday, ordinary day)
    saturday = datetime(2025, 1, 18, 12, 0)
    assert get_islamic_occasion(saturday) is None

    # 15 Rajab 1446 = 2025-01-15 (Wednesday, White Days)
    wednesday_white = datetime(2025, 1, 15, 12, 0)
    assert get_islamic_occasion(wednesday_white) == "white_days"

    # 17 Rajab 1446 = 2025-01-17 (Friday, Jumu'ah)
    friday = datetime(2025, 1, 17, 12, 0)
    assert get_islamic_occasion(friday) == "jumuah"

    # 6 Rajab 1446 = 2025-01-06 (Monday, Sunnah fasting day)
    monday = datetime(2025, 1, 6, 12, 0)
    assert get_islamic_occasion(monday) == "fasting_day"


def test_get_islamic_occasion_hijri_events():
    ramadan_g = Hijri(1446, 9, 15).to_gregorian()
    assert get_islamic_occasion(datetime(ramadan_g.year, ramadan_g.month, ramadan_g.day)) == "ramadan"

    dhul_hijjah_g = Hijri(1446, 12, 5).to_gregorian()
    assert get_islamic_occasion(
        datetime(dhul_hijjah_g.year, dhul_hijjah_g.month, dhul_hijjah_g.day)
    ) == "dhul_hijjah"

    arafah_g = Hijri(1446, 12, 9).to_gregorian()
    assert get_islamic_occasion(datetime(arafah_g.year, arafah_g.month, arafah_g.day)) == "arafah"

    eid_adha_g = Hijri(1446, 12, 10).to_gregorian()
    assert get_islamic_occasion(datetime(eid_adha_g.year, eid_adha_g.month, eid_adha_g.day)) == "eid_adha"

    eid_fitr_g = Hijri(1446, 10, 1).to_gregorian()
    assert get_islamic_occasion(datetime(eid_fitr_g.year, eid_fitr_g.month, eid_fitr_g.day)) == "eid_fitr"

    ashura_g = Hijri(1446, 1, 10).to_gregorian()
    assert get_islamic_occasion(datetime(ashura_g.year, ashura_g.month, ashura_g.day)) == "ashura"


def test_get_preferred_quran_ayah():
    for occasion, expected_pool in OCCASION_QURAN_AYAHS.items():
        ayah = get_preferred_quran_ayah(occasion)
        assert ayah in expected_pool

    assert get_preferred_quran_ayah("unknown_occasion") is None


def test_fetch_moroccan_prayer_times_success_and_strips_suffix():
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "code": 200,
        "data": {
            "timings": {
                "Fajr": "05:12 (GMT+1)",
                "Sunrise": "06:45 (GMT+1)",
                "Dhuhr": "13:20 (GMT+1)",
                "Asr": "16:48 (+01)",
                "Maghrib": "19:45 (GMT+1)",
                "Isha": "21:05 (GMT+1)",
                "Midnight": "01:15 (GMT+1)",
            }
        },
    }

    with patch("src.sources.calendar_scheduler.requests.get", return_value=mock_response) as mock_get:
        timings = fetch_moroccan_prayer_times(
            city="Casablanca",
            country="Morocco",
            now=datetime(2025, 1, 15, 10, 0),
        )

    assert timings == {
        "Fajr": "05:12",
        "Sunrise": "06:45",
        "Dhuhr": "13:20",
        "Asr": "16:48",
        "Maghrib": "19:45",
        "Isha": "21:05",
    }
    assert mock_get.call_count == 2
    assert "habous.gov.ma/data/horaires-2025-01.js" in mock_get.call_args_list[0].args[0]
    assert "api.aladhan.com" in mock_get.call_args_list[1].args[0]
    call_url = mock_get.call_args.args[0]
    assert "15-01-2025" in call_url
    assert mock_get.call_args.kwargs["params"] == {
        "city": "Casablanca",
        "country": "Morocco",
        "method": 21,
    }


def test_fetch_moroccan_prayer_times_failure_returns_empty():
    with patch("src.sources.calendar_scheduler.requests.get", side_effect=RuntimeError("network down")):
        timings = fetch_moroccan_prayer_times(now=datetime(2025, 1, 15, 10, 0))
    assert timings == {}


def test_build_calendar_post_white_days_full_moon():
    # 14 Rajab 1446 = 2025-01-14 (Tuesday -> White Days / Full Moon)
    g = Hijri(1446, 7, 14).to_gregorian()
    dt = datetime(g.year, g.month, g.day, 9, 30)

    with patch("src.sources.calendar_scheduler.fetch_moroccan_prayer_times", return_value={"Fajr": "06:50"}):
        post = build_calendar_post(now=dt)

    assert post.content_type == "calendar"
    assert post.id == f"calendar:{dt.date().isoformat()}"
    assert post.source_url == "https://www.habous.gov.ma"
    assert "وزارة الأوقاف والشؤون الإسلامية بالمغرب" in post.reference_ar
    assert post.occasion_tag == "white_days"
    assert post.calendar_data is not None
    assert "Full Moon" in post.calendar_data["moon_phase_en"]
    assert "بدر" in post.calendar_data["moon_phase_ar"]
    assert "White Days" in post.calendar_data["fasting_en"]
    assert post.calendar_data["prayer_times"] == {"Fajr": "06:50"}

    expected_keys = {
        "hijri_ar",
        "hijri_en",
        "gregorian_ar",
        "gregorian_en",
        "morocco_time",
        "city",
        "country",
        "occasion_ar",
        "occasion_en",
        "fasting_ar",
        "fasting_en",
        "moon_phase_ar",
        "moon_phase_en",
        "upcoming_ar",
        "upcoming_en",
        "prayer_times",
    }
    assert expected_keys.issubset(post.calendar_data.keys())


def test_build_calendar_post_mon_thu_fasting():
    # 2025-01-13 is Monday (13 Rajab 1446 -> also White Days, so test 2025-01-06 Monday = 6 Rajab 1446)
    monday = datetime(2025, 1, 6, 8, 15)
    thursday = datetime(2025, 1, 9, 8, 15)

    with patch("src.sources.calendar_scheduler.fetch_moroccan_prayer_times", return_value={}):
        mon_post = build_calendar_post(now=monday)
        thu_post = build_calendar_post(now=thursday)

    assert mon_post.occasion_tag == "sunnah_fasting"
    assert "Monday" in mon_post.calendar_data["fasting_en"]
    assert "الاثنين" in mon_post.calendar_data["fasting_ar"]

    assert thu_post.occasion_tag == "sunnah_fasting"
    assert "Thursday" in thu_post.calendar_data["fasting_en"]
    assert "الخميس" in thu_post.calendar_data["fasting_ar"]


def test_build_calendar_post_eid_al_fitr():
    eid_g = Hijri(1446, 10, 1).to_gregorian()
    dt = datetime(eid_g.year, eid_g.month, eid_g.day, 7, 0)

    with patch("src.sources.calendar_scheduler.fetch_moroccan_prayer_times", return_value={}):
        post = build_calendar_post(now=dt)

    assert post.occasion_tag == "eid_al_fitr"
    assert post.calendar_data["occasion_en"] == "Eid al-Fitr"
    assert "عيد الفطر" in post.calendar_data["occasion_ar"]
    assert "Prohibited" in post.calendar_data["fasting_en"]


def test_build_calendar_post_arafah():
    arafah_g = Hijri(1446, 12, 9).to_gregorian()
    dt = datetime(arafah_g.year, arafah_g.month, arafah_g.day, 12, 0)

    with patch("src.sources.calendar_scheduler.fetch_moroccan_prayer_times", return_value={}):
        post = build_calendar_post(now=dt)

    assert post.occasion_tag == "arafah"
    assert post.calendar_data["occasion_en"] == "Day of Arafah"
    assert "عرفة" in post.calendar_data["occasion_ar"]
    assert "Arafah" in post.calendar_data["fasting_en"]


def test_build_calendar_post_moroccan_timezone_conversion():
    # 23:30 UTC on 2025-01-15 is 00:30 on 2025-01-16 in Morocco (UTC+1)
    utc_dt = datetime(2025, 1, 15, 23, 30, tzinfo=timezone.utc)

    with patch("src.sources.calendar_scheduler.fetch_moroccan_prayer_times", return_value={}):
        post = build_calendar_post(
            city="Rabat",
            country="Morocco",
            tz_name="Africa/Casablanca",
            now=utc_dt,
        )

    assert post.id == "calendar:2025-01-16"
    assert post.calendar_data["morocco_time"] == "00:30"
    assert post.calendar_data["city"] == "Rabat"
    assert post.calendar_data["country"] == "Morocco"


def test_get_preferred_hadith_and_exclusions():
    expected_occasions = {
        "jumuah",
        "ramadan",
        "dhul_hijjah",
        "arafah",
        "ashura",
        "eid_fitr",
        "eid_adha",
        "white_days",
        "fasting_day",
    }
    assert expected_occasions.issubset(OCCASION_HADITHS.keys())

    for occasion, pool in OCCASION_HADITHS.items():
        hadith = get_preferred_hadith(occasion)
        assert hadith in pool

    assert get_preferred_hadith("unknown_occasion") is None

    # Exclude all Dhul-Hijjah hadiths -> wraps around and returns one from the pool
    dh_all = {f"{col}:{num}" for col, num in OCCASION_HADITHS["dhul_hijjah"]}
    wrapped_hadith = get_preferred_hadith("dhul_hijjah", exclude_ids=dh_all)
    assert wrapped_hadith in OCCASION_HADITHS["dhul_hijjah"]

    # Exclude one of jumuah hadiths -> returns one of the remaining
    first_col, first_num = OCCASION_HADITHS["jumuah"][0]
    picked = get_preferred_hadith("jumuah", exclude_ids={f"{first_col}:{first_num}"})
    assert picked is not None
    assert picked != (first_col, first_num)


def test_fetch_curated_dua_occasion_aware_and_fallback():
    for cat in ("arafah", "dhul_hijjah", "ashura", "eid", "white_days"):
        post = fetch_curated_dua(category=cat, data_path=ADHKAR_PATH)
        assert post is not None
        assert post.occasion_tag == cat

    # Alias mapping: eid_fitr / eid_adha -> eid
    fitr_post = fetch_curated_dua(category="eid_fitr", data_path=ADHKAR_PATH)
    assert fitr_post is not None
    assert fitr_post.id.startswith("dua:eid:")

    adha_post = fetch_curated_dua(category="eid_adha", data_path=ADHKAR_PATH)
    assert adha_post is not None
    assert adha_post.id.startswith("dua:eid:")

    # Alias mapping: fasting_day -> white_days or prophetic_dua
    fast_post = fetch_curated_dua(category="fasting_day", data_path=ADHKAR_PATH)
    assert fast_post is not None
    assert fast_post.id.startswith("dua:white_days:") or fast_post.id.startswith("dua:prophetic:")

    # Exhausting occasion category falls back to time-of-day
    with open(ADHKAR_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)
    jumuah_ids = {e["id"] for e in entries if e["category"] == "jumuah"}
    fallback = fetch_curated_dua(
        exclude_ids=jumuah_ids,
        category="jumuah",
        now=datetime(2025, 1, 15, 7, 0),
        data_path=ADHKAR_PATH,
    )
    assert fallback is not None
    assert fallback.id.startswith("dua:morning:")


def test_is_calendar_alert_day():
    # Active day: Eid al-Fitr (1 Shawwal 1446)
    eid_g = Hijri(1446, 10, 1).to_gregorian()
    is_alert, reason = is_calendar_alert_day(now=datetime(eid_g.year, eid_g.month, eid_g.day, 9, 0))
    assert is_alert is True
    assert reason == "eid_fitr"

    # Active day: White Days (14 Rajab 1446)
    wd_g = Hijri(1446, 7, 14).to_gregorian()
    is_alert, reason = is_calendar_alert_day(now=datetime(wd_g.year, wd_g.month, wd_g.day, 9, 0))
    assert is_alert is True
    assert reason == "white_days"

    # 2 days before White Days (11 Rajab 1446 = 2025-01-11 Saturday)
    pre_wd_g = Hijri(1446, 7, 11).to_gregorian()
    is_alert, reason = is_calendar_alert_day(
        now=datetime(pre_wd_g.year, pre_wd_g.month, pre_wd_g.day, 9, 0),
        lead_days=2,
    )
    assert is_alert is True
    assert reason == "upcoming_white_days_in_2d"

    # 1 day before Eid al-Fitr (29 Ramadan 1446)
    pre_eid_g = Hijri(1446, 9, 29).to_gregorian()
    is_alert, reason = is_calendar_alert_day(
        now=datetime(pre_eid_g.year, pre_eid_g.month, pre_eid_g.day, 9, 0),
        lead_days=2,
    )
    assert is_alert is True
    assert reason is not None

    # Ordinary non-alert day: 18 Rajab 1446 (2025-01-18 Saturday)
    ord_g = Hijri(1446, 7, 18).to_gregorian()
    is_alert, reason = is_calendar_alert_day(
        now=datetime(ord_g.year, ord_g.month, ord_g.day, 9, 0),
        lead_days=2,
    )
    assert is_alert is False
    assert reason is None


def test_get_islamic_occasion_new_year_laylatul_qadr_and_timezone():
    new_year_g = Hijri(1446, 1, 1).to_gregorian()
    assert get_islamic_occasion(datetime(new_year_g.year, new_year_g.month, new_year_g.day)) == "islamic_new_year"

    qadr_g = Hijri(1446, 9, 27).to_gregorian()
    assert get_islamic_occasion(datetime(qadr_g.year, qadr_g.month, qadr_g.day)) == "laylatul_qadr"

    # 23:30 UTC on Thursday 2025-01-16 is 00:30 Friday 2025-01-17 in Africa/Casablanca (Jumu'ah)
    utc_thursday_late = datetime(2025, 1, 16, 23, 30, tzinfo=timezone.utc)
    assert get_islamic_occasion(utc_thursday_late, tz_name="Africa/Casablanca") == "jumuah"


def test_fetch_rabbana_dua_and_wrap_around():
    with open(RABBANA_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)
    all_ids = {e["id"] for e in entries}

    post = fetch_rabbana_dua(data_path=RABBANA_PATH)
    assert post is not None
    assert post.content_type == "rabbana_dua"
    assert post.id in all_ids
    assert post.arabic_text
    assert post.english_text

    wrapped = fetch_rabbana_dua(exclude_ids=all_ids, data_path=RABBANA_PATH)
    assert wrapped is not None
    assert wrapped.id in all_ids


def test_fetch_curated_seerah_and_wrap_around():
    with open(SEERAH_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)
    all_ids = {e["id"] for e in entries}

    post = fetch_curated_seerah(data_path=SEERAH_PATH)
    assert post is not None
    assert post.content_type == "seerah"
    assert post.id in all_ids
    assert post.question_ar
    assert post.question_en
    assert post.tafsir_ar
    assert post.tafsir_en

    wrapped = fetch_curated_seerah(exclude_ids=all_ids, data_path=SEERAH_PATH)
    assert wrapped is not None
    assert wrapped.id in all_ids


def test_habous_hijri_js_parsing_and_resolution():
    from datetime import date
    from src.sources.calendar_scheduler import _parse_habous_hijri_js, resolve_moroccan_hijri_date

    sample_js = """
    window.HIJRI = {
      mois: [
        { debut: '2026-11-11', mois: 6, annee: 1448, duree: 30 },
        { debut: '2026-12-11', mois: 7, annee: 1448, duree: null }
      ]
    };
    """
    months = _parse_habous_hijri_js(sample_js)
    assert len(months) == 2
    assert resolve_moroccan_hijri_date(date(2026, 12, 18), months) == (1448, 7, 8, True)
    assert resolve_moroccan_hijri_date(date(2026, 12, 11), months) == (1448, 7, 1, True)
    assert resolve_moroccan_hijri_date(date(2026, 12, 10), months) == (1448, 6, 30, True)


def test_fetch_moroccan_prayer_times_prefers_habous_horaires():
    sample_horaires = (
        '(window.HORAIRES_MOIS=window.HORAIRES_MOIS||[]).push('
        '{"annee":2026,"mois":12,"fuseau":"GMT","cols":["Fajr","Chorouq","Dhuhr","Asr","Maghrib","Ishae"],'
        '"villes":[{"c":58,"n":"الدار البيضاء","h":'
        + json.dumps([["05:55", "07:26", "12:32", "15:07", "17:30", "18:49"]] * 31)
        + '}]});'
    )
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.text = sample_horaires
    mock_resp.raise_for_status.return_value = None

    with patch("src.sources.calendar_scheduler.requests.get", return_value=mock_resp) as mock_get:
        times = fetch_moroccan_prayer_times(city="Casablanca", country="Morocco", now=datetime(2026, 12, 18, 12, 0))

    assert times == {
        "Fajr": "05:55",
        "Sunrise": "07:26",
        "Dhuhr": "12:32",
        "Asr": "15:07",
        "Maghrib": "17:30",
        "Isha": "18:49",
    }
    assert "habous.gov.ma/data/horaires-2026-12.js" in mock_get.call_args.args[0]
