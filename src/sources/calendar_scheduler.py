"""Islamic calendar occasion detection, Moroccan prayer times, and calendar post builder."""

from __future__ import annotations

import random
import re
from datetime import datetime, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import requests
from hijri_converter import Gregorian

from src.models import PostContent

ALADHAN_TIMINGS_URL = "https://api.aladhan.com/v1/timingsByCity/{date_str}"
MOROCCO_HABOUS_METHOD = 21
PRAYER_KEYS = ("Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha")
_TZ_SUFFIX_RE = re.compile(r"\s*\([^)]*\)")

OCCASION_QURAN_AYAHS: dict[str, list[tuple[int, int]]] = {
    "eid_fitr": [(2, 185), (10, 58), (87, 14)],
    "eid_adha": [(108, 1), (108, 2), (22, 37)],
    "arafah": [(5, 3), (2, 198)],
    "ashura": [(26, 62), (26, 63)],
    "dhul_hijjah": [(22, 27), (22, 28), (89, 2)],
    "ramadan": [(2, 183), (2, 185), (97, 1)],
    "white_days": [(2, 183), (2, 184), (33, 35)],
    "jumuah": [(18, 10), (18, 110), (62, 9)],
    "fasting_day": [(2, 183), (2, 184), (33, 35)],
}

OCCASION_HADITHS: dict[str, list[tuple[str, int]]] = {
    "jumuah": [("bukhari", 877), ("bukhari", 935), ("muslim", 1965)],
    "ramadan": [("bukhari", 1899), ("bukhari", 1901), ("muslim", 1079)],
    "dhul_hijjah": [("bukhari", 971), ("bukhari", 1655)],
    "arafah": [("bukhari", 1659), ("bukhari", 1667)],
    "ashura": [("bukhari", 2000), ("bukhari", 2001), ("bukhari", 2006)],
    "eid_fitr": [("bukhari", 962), ("bukhari", 986)],
    "eid_adha": [("bukhari", 951), ("bukhari", 5546)],
    "white_days": [("bukhari", 1981), ("muslim", 721)],
    "fasting_day": [("bukhari", 1903)],
}

HIJRI_MONTHS_EN: dict[int, str] = {
    1: "Muharram",
    2: "Safar",
    3: "Rabi' al-Awwal",
    4: "Rabi' al-Thani",
    5: "Jumada al-Ula",
    6: "Jumada al-Akhirah",
    7: "Rajab",
    8: "Sha'ban",
    9: "Ramadan",
    10: "Shawwal",
    11: "Dhul-Qi'dah",
    12: "Dhul-Hijjah",
}

HIJRI_MONTHS_AR: dict[int, str] = {
    1: "محرم",
    2: "صفر",
    3: "ربيع الأول",
    4: "ربيع الآخر",
    5: "جمادى الأولى",
    6: "جمادى الآخرة",
    7: "رجب",
    8: "شعبان",
    9: "رمضان",
    10: "شوال",
    11: "ذو القعدة",
    12: "ذو الحجة",
}

GREGORIAN_MONTHS_AR: dict[int, str] = {
    1: "يناير",
    2: "فبراير",
    3: "مارس",
    4: "أبريل",
    5: "ماي",
    6: "يونيو",
    7: "يوليوز",
    8: "غشت",
    9: "شتنبر",
    10: "أكتوبر",
    11: "نونبر",
    12: "دجنبر",
}

WEEKDAYS_AR: dict[int, str] = {
    0: "الاثنين",
    1: "الثلاثاء",
    2: "الأربعاء",
    3: "الخميس",
    4: "الجمعة",
    5: "السبت",
    6: "الأحد",
}


def _get_timezone(tz_name: str) -> tzinfo:
    """Resolve an IANA timezone, falling back to UTC+1 for Morocco if tzdata is absent."""
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        if "Casablanca" in tz_name or "Morocco" in tz_name:
            return timezone(timedelta(hours=1), name=tz_name)
        return timezone.utc


def get_islamic_occasion(now: datetime | None = None) -> str | None:
    """Detect notable Islamic calendar occasions for the given date.

    Checks major Hijri occasions first (Eid al-Fitr, Eid al-Adha, Arafah,
    Ashura, Dhul-Hijjah first 10 days, Ramadan, White Days 13-15), then weekly
    Jumu'ah (Friday) and Sunnah fasting days (Monday/Thursday). Returns None on
    ordinary days.
    """
    current = now if now is not None else datetime.now()
    hijri = Gregorian(current.year, current.month, current.day).to_hijri()

    if (hijri.month, hijri.day) == (10, 1):
        return "eid_fitr"
    if (hijri.month, hijri.day) == (12, 10):
        return "eid_adha"
    if (hijri.month, hijri.day) == (12, 9):
        return "arafah"
    if hijri.month == 1 and hijri.day in (9, 10):
        return "ashura"
    if hijri.month == 12 and 1 <= hijri.day <= 10:
        return "dhul_hijjah"
    if hijri.month == 9:
        return "ramadan"
    if hijri.day in (13, 14, 15) and hijri.month != 12:
        return "white_days"
    if current.weekday() == 4:
        return "jumuah"
    if current.weekday() in (0, 3):
        return "fasting_day"
    return None


def get_preferred_quran_ayah(occasion: str) -> tuple[int, int] | None:
    """Return a preferred (surah, ayah) pair for a given Islamic occasion."""
    options = OCCASION_QURAN_AYAHS.get(occasion)
    if not options:
        return None
    return random.choice(options)


def get_preferred_hadith(
    occasion: str,
    exclude_ids: set[str] | None = None,
) -> tuple[str, int] | None:
    """Return a preferred (collection, hadith_number) pair for a given Islamic occasion."""
    options = OCCASION_HADITHS.get(occasion)
    if not options:
        return None
    if exclude_ids:
        filtered = [
            (col, num)
            for col, num in options
            if f"{col}:{num}" not in exclude_ids and f"hadith:{col}:{num}" not in exclude_ids
        ]
        if not filtered:
            return None
        return random.choice(filtered)
    return random.choice(options)


def is_calendar_alert_day(
    tz_name: str = "Africa/Casablanca",
    now: datetime | None = None,
    lead_days: int = 2,
) -> tuple[bool, str | None]:
    """Return (True, reason) if today is a special Islamic day or one is within lead_days."""
    tz = _get_timezone(tz_name)
    if now is None:
        current = datetime.now(tz)
    else:
        current = now.replace(tzinfo=tz) if now.tzinfo is None else now.astimezone(tz)

    hijri = Gregorian(current.year, current.month, current.day).to_hijri()

    if (hijri.month, hijri.day) == (10, 1):
        return True, "eid_fitr"
    if (hijri.month, hijri.day) == (12, 10):
        return True, "eid_adha"
    if (hijri.month, hijri.day) == (12, 9):
        return True, "arafah"
    if hijri.month == 1 and hijri.day in (9, 10):
        return True, "ashura"
    if (hijri.month, hijri.day) == (9, 1):
        return True, "ramadan"
    if (hijri.month, hijri.day) == (12, 1):
        return True, "dhul_hijjah"
    if hijri.day in (13, 14, 15) and hijri.month != 12:
        return True, "white_days"
    if current.weekday() == 4:
        return True, "jumuah"

    for offset in range(1, max(0, lead_days) + 1):
        future = current + timedelta(days=offset)
        h = Gregorian(future.year, future.month, future.day).to_hijri()
        if (h.month, h.day) == (10, 1):
            return True, f"upcoming_eid_fitr_in_{offset}d"
        if (h.month, h.day) == (12, 10):
            return True, f"upcoming_eid_adha_in_{offset}d"
        if (h.month, h.day) == (12, 9):
            return True, f"upcoming_arafah_in_{offset}d"
        if (h.month, h.day) == (1, 10):
            return True, f"upcoming_ashura_in_{offset}d"
        if (h.month, h.day) == (9, 1):
            return True, f"upcoming_ramadan_in_{offset}d"
        if (h.month, h.day) == (12, 1):
            return True, f"upcoming_dhul_hijjah_in_{offset}d"
        if h.day == 13 and h.month != 12:
            return True, f"upcoming_white_days_in_{offset}d"

    return False, None


def fetch_moroccan_prayer_times(
    city: str = "Casablanca",
    country: str = "Morocco",
    now: datetime | None = None,
    timeout: int = 15,
) -> dict[str, str]:
    """Fetch Moroccan prayer times from AlAdhan API using Habous method 21."""
    current = now if now is not None else datetime.now(_get_timezone("Africa/Casablanca"))
    date_str = current.strftime("%d-%m-%Y")
    url = ALADHAN_TIMINGS_URL.format(date_str=date_str)

    try:
        response = requests.get(
            url,
            params={"city": city, "country": country, "method": MOROCCO_HABOUS_METHOD},
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
        timings = payload.get("data", {}).get("timings", {})
        if not isinstance(timings, dict):
            return {}

        cleaned: dict[str, str] = {}
        for key in PRAYER_KEYS:
            raw_value = timings.get(key)
            if isinstance(raw_value, str) and raw_value.strip():
                cleaned[key] = _TZ_SUFFIX_RE.sub("", raw_value).strip()
        return cleaned
    except Exception:
        return {}


def _detect_occasion_details(hijri_month: int, hijri_day: int, weekday: int) -> tuple[str, str, str]:
    """Return (occasion_tag, occasion_en, occasion_ar) for the given Hijri date and weekday."""
    if (hijri_month, hijri_day) == (10, 1):
        return "eid_al_fitr", "Eid al-Fitr", "عيد الفطر المبارك"
    if (hijri_month, hijri_day) == (12, 10):
        return "eid_al_adha", "Eid al-Adha", "عيد الأضحى المبارك"
    if (hijri_month, hijri_day) == (1, 1):
        return "islamic_new_year", "Islamic New Year", "رأس السنة الهجرية"
    if (hijri_month, hijri_day) == (12, 9):
        return "arafah", "Day of Arafah", "يوم عرفة"
    if hijri_month == 1 and hijri_day in (9, 10):
        return "ashura", "Tasu'a & Ashura", "تاسوعاء وعاشوراء"
    if hijri_month == 12 and 1 <= hijri_day <= 10:
        return "dhul_hijjah", "First 10 Days of Dhul-Hijjah", "العشر الأوائل من ذي الحجة"
    if hijri_month == 9:
        if weekday == 4:
            return "ramadan", "Ramadan • Jumu'ah (Friday)", "شهر رمضان المبارك • يوم الجمعة"
        return "ramadan", "Blessed Month of Ramadan", "شهر رمضان المبارك"
    if weekday == 4:
        return "jumuah", "Jumu'ah (Friday)", "يوم الجمعة المبارك"
    if hijri_day in (13, 14, 15):
        return "white_days", "Ayyam al-Bid (White Days / Full Moon)", "الأيام البيض (اكتمال البدر)"
    if weekday == 0:
        return "sunnah_fasting", "Monday Sunnah Fasting", "صيام الاثنين (سنة نبوية)"
    if weekday == 3:
        return "sunnah_fasting", "Thursday Sunnah Fasting", "صيام الخميس (سنة نبوية)"
    return "daily_calendar", "Daily Islamic Calendar", "التقويم الهجري اليومي"


def _detect_fasting_details(hijri_month: int, hijri_day: int, weekday: int) -> tuple[str, str]:
    """Return (fasting_en, fasting_ar) guidance for the given Hijri date and weekday."""
    if (hijri_month, hijri_day) in ((10, 1), (12, 10)):
        return "Fasting Prohibited (Eid)", "يحرم الصيام (يوم عيد)"
    if hijri_month == 12 and hijri_day in (11, 12, 13):
        return "Fasting Prohibited (Days of Tashreeq)", "يحرم الصيام (أيام التشريق)"
    if (hijri_month, hijri_day) == (12, 9):
        return "Recommended Fasting: Day of Arafah", "صيام مستحب: يوم عرفة"
    if hijri_month == 1 and hijri_day in (9, 10):
        return "Recommended Fasting: Tasu'a & Ashura", "صيام مستحب: تاسوعاء وعاشوراء"
    if hijri_month == 9:
        return "Obligatory Fasting: Ramadan", "صيام مفروض: شهر رمضان"
    if hijri_month == 12 and 1 <= hijri_day <= 8:
        return "Recommended Fasting: First 10 Days of Dhul-Hijjah", "صيام مستحب: العشر الأوائل من ذي الحجة"

    notes_en: list[str] = []
    notes_ar: list[str] = []
    if hijri_day in (13, 14, 15):
        notes_en.append("Ayyam al-Bid (White Days)")
        notes_ar.append("الأيام البيض")
    if weekday == 0:
        notes_en.append("Monday Sunnah")
        notes_ar.append("سنة الاثنين")
    elif weekday == 3:
        notes_en.append("Thursday Sunnah")
        notes_ar.append("سنة الخميس")

    if notes_en:
        return (
            f"Recommended Fasting: {' • '.join(notes_en)}",
            f"صيام مستحب: {' • '.join(notes_ar)}",
        )
    return "Optional Nafl Fasting", "صيام نافلة اختياري"


def _detect_moon_phase(hijri_day: int) -> tuple[str, str]:
    """Return (moon_phase_en, moon_phase_ar) based on the Hijri day of the month."""
    if hijri_day <= 2:
        return "New Crescent (Hilal)", "هلال أول الشهر"
    if hijri_day <= 6:
        return "Waxing Crescent", "هلال متزايد"
    if hijri_day <= 9:
        return "First Quarter", "التربيع الأول"
    if hijri_day <= 12:
        return "Waxing Gibbous", "أحدب متزايد"
    if hijri_day <= 15:
        return "Full Moon (Badr)", "بدر مكتمل"
    if hijri_day <= 20:
        return "Waning Gibbous", "أحدب متناقص"
    if hijri_day <= 23:
        return "Last Quarter", "التربيع الأخير"
    if hijri_day <= 28:
        return "Waning Crescent", "هلال متناقص"
    return "End of Lunar Month (Dark Moon)", "محاق آخر الشهر"


def _find_next_upcoming_event(current: datetime) -> tuple[str, str]:
    """Find the nearest upcoming notable Islamic event and days remaining."""
    for offset in range(1, 367):
        candidate = current + timedelta(days=offset)
        h = Gregorian(candidate.year, candidate.month, candidate.day).to_hijri()
        event: tuple[str, str] | None = None

        if (h.month, h.day) == (10, 1):
            event = ("Eid al-Fitr", "عيد الفطر")
        elif (h.month, h.day) == (12, 9):
            event = ("Day of Arafah", "يوم عرفة")
        elif (h.month, h.day) == (12, 10):
            event = ("Eid al-Adha", "عيد الأضحى")
        elif (h.month, h.day) == (9, 1):
            event = ("Start of Ramadan", "بداية شهر رمضان")
        elif (h.month, h.day) == (1, 1):
            event = ("Islamic New Year", "رأس السنة الهجرية")
        elif (h.month, h.day) == (1, 10):
            event = ("Day of Ashura", "يوم عاشوراء")
        elif h.day == 13 and h.month != 12:
            event = ("Ayyam al-Bid (White Days)", "الأيام البيض")
        elif candidate.weekday() == 4:
            event = ("Jumu'ah (Friday)", "يوم الجمعة")

        if event is not None:
            event_en, event_ar = event
            unit_en = "day" if offset == 1 else "days"
            unit_ar = "يوم" if offset == 1 else ("أيام" if offset <= 10 else "يوماً")
            return f"{event_en} in {offset} {unit_en}", f"{event_ar} بعد {offset} {unit_ar}"

    return "Next Islamic Highlight", "المناسبة الإسلامية القادمة"


def build_calendar_post(
    city: str = "Casablanca",
    country: str = "Morocco",
    tz_name: str = "Africa/Casablanca",
    now: datetime | None = None,
) -> PostContent:
    """Build a daily Islamic calendar PostContent with Hijri date, highlights, and prayer times."""
    tz = _get_timezone(tz_name)
    if now is None:
        current = datetime.now(tz)
    else:
        current = now.replace(tzinfo=tz) if now.tzinfo is None else now.astimezone(tz)

    hijri = Gregorian(current.year, current.month, current.day).to_hijri()
    weekday = current.weekday()
    date_iso = current.date().isoformat()
    morocco_time = current.strftime("%H:%M")

    hijri_en = f"{hijri.day} {HIJRI_MONTHS_EN[hijri.month]} {hijri.year} AH"
    hijri_ar = f"{hijri.day} {HIJRI_MONTHS_AR[hijri.month]} {hijri.year} هـ"
    gregorian_en = current.strftime("%A, %d %B %Y")
    gregorian_ar = (
        f"{WEEKDAYS_AR[weekday]}، {current.day} {GREGORIAN_MONTHS_AR[current.month]} {current.year}"
    )

    occasion_tag, occasion_en, occasion_ar = _detect_occasion_details(hijri.month, hijri.day, weekday)
    fasting_en, fasting_ar = _detect_fasting_details(hijri.month, hijri.day, weekday)
    moon_phase_en, moon_phase_ar = _detect_moon_phase(hijri.day)
    upcoming_en, upcoming_ar = _find_next_upcoming_event(current)
    prayer_times = fetch_moroccan_prayer_times(city=city, country=country, now=current)

    arabic_text = f"{hijri_ar} • {occasion_ar} • {fasting_ar} • القادم: {upcoming_ar}"
    english_text = f"{hijri_en} • {occasion_en} • {fasting_en} • Next: {upcoming_en}"

    calendar_data = {
        "hijri_ar": hijri_ar,
        "hijri_en": hijri_en,
        "gregorian_ar": gregorian_ar,
        "gregorian_en": gregorian_en,
        "morocco_time": morocco_time,
        "city": city,
        "country": country,
        "occasion_ar": occasion_ar,
        "occasion_en": occasion_en,
        "fasting_ar": fasting_ar,
        "fasting_en": fasting_en,
        "moon_phase_ar": moon_phase_ar,
        "moon_phase_en": moon_phase_en,
        "upcoming_ar": upcoming_ar,
        "upcoming_en": upcoming_en,
        "prayer_times": prayer_times,
    }

    return PostContent(
        id=f"calendar:{date_iso}",
        content_type="calendar",
        arabic_text=arabic_text,
        english_text=english_text,
        reference_ar=f"التقويم الهجري • {city}، {country}",
        reference_en=f"Islamic Calendar • {city}, {country}",
        source_url="https://habous.gov.ma",
        occasion_tag=occasion_tag,
        calendar_data=calendar_data,
    )
