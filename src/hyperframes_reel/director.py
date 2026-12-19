"""Zero-quota local 82-scene Content-Aware Scene Director for Split-Horizon panoramic Reels.

Analyzes each Hadith, Quran Ayah, Dua, Adhkar, or Seerah post locally using deterministic
morphology-aware Arabic (MSA + Uthmani) and word-boundary English keyword scoring
(0 API calls, <1ms latency), scales scene count proportionally to audio duration (2-6 scenes),
and selects visually harmonious, keyword-matched panoramic scenes across 14 themes and
all 82 intricate modular worlds.
"""

from __future__ import annotations

import re
import zlib
from dataclasses import dataclass
from typing import Literal

__all__ = [
    "CLASSIC_SCENE_ORDER",
    "ALL_SCENE_IDS",
    "SceneSpec",
    "ScenePlan",
    "SCENE_SPECS",
    "direct_reel_scenes",
]

# Unicode cleanup: diacritics, Quranic annotation marks, tatweel, bidi/invisible controls
_INVISIBLE_RE = re.compile(r"[\u200c-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
_AR_DIACRITICS_NO_DAGGER_RE = re.compile(r"[\u064B-\u065F\u06D6-\u06ED\u0640]")
_AR_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_DAGGER_AFTER_WAW_RE = re.compile(r"و\u0670")
_DAGGER_AFTER_NON_YA_RE = re.compile(r"(?<![ىي])\u0670")
_ALEF_VARIANTS_RE = re.compile(r"[أإآٱٲٳٵ]")
_NON_WORD_AR_RE = re.compile(r"[^\u0621-\u064A\s،؛؟.,!?;:]+")
_CLAUSE_SPLIT_RE = re.compile(r"[،؛؟.,!?;:\n]+|\s+(?=(?:و|ف)?(?:قنا|قني|اغفر|ارحم|نجنا|نجني|اعوذ|نعوذ|اصرف|اجرنا|اجرني|عافنا|عافني|اهدنا|اهدني|سلمنا)\b)")
_EN_WORD_CLEAN_RE = re.compile(r"[^a-z0-9'\s.,!?;:\n-]+")
_EN_TOKEN_RE = re.compile(r"[a-z0-9']+")
_EN_CLAUSE_SPLIT_RE = re.compile(r"[.,!?;:\n]+")
_WHITESPACE_RE = re.compile(r"\s+")

# Common Islamic honorifics stripped prior to scoring so boilerplate like
# "عليه السلام" / "(peace be upon him)" / "رضي الله عنه" never skews themes.
_AR_HONORIFICS_RE = re.compile(
    r"(?:صلي\s+الله\s+عليه\s+(?:واله\s+)?وسلم|"
    r"علي(?:هما|هم|هن|ها|ه)\s+السلام|"
    r"رضي\s+الله\s+عن(?:هما|هم|هن|ها|ه)|"
    r"رحم(?:هما|هم|هن|ها|ه)\s+الله|"
    r"سبحانه\s+وتعالي|"
    r"تبارك\s+وتعالي|"
    r"عز\s+وجل|"
    r"جل\s+جلاله)",
)
_EN_HONORIFICS_RE = re.compile(
    r"\b(?:peace\s+(?:and\s+blessings\s+)?(?:of\s+allah\s+)?be\s+upon\s+(?:him|her|them)|"
    r"may\s+allah\s+be\s+pleased\s+with\s+(?:him|her|them)|"
    r"may\s+allah\s+have\s+mercy\s+on\s+(?:him|her|them)|"
    r"glory\s+be\s+to\s+him|"
    r"pbuh|saw)\b"
)

# Leading hadith narration attribution preambles (isnad / "قال النبي" / "The Prophet said")
# stripped before keyword scoring so hadiths route by their actual teaching while
# Seerah biographies keep their narrative references to the Prophet intact.
_AR_HADITH_PREAMBLE_RE = re.compile(
    r"^(?:(?:عن\s+[\u0621-\u064A]+(?:\s+[\u0621-\u064A]+){0,4}(?:[:،؛.,!?;:]\s*|\s+)(?:قال|قالت|عن|ان)(?:[:،؛.,!?;:]\s*|\s+)){0,2})"
    r"(?:(?:قال|قالت|سمعت|ان)\s+(?:لي\s+)?(?:النبي|رسول\s+الله)(?:[:،؛.,!?;:]\s*(?:يقول|قال)(?=[،:؛.,!?;:\s]|$)|\s+(?:يقول|قال)(?=[،:؛.,!?;:\s]|$))?)(?=[،:؛.,!?;:\s]|$)"
)
_EN_HADITH_PREAMBLE_RE = re.compile(
    r"^(?:(?:narrated\s+[a-z0-9'\s-]+?[:;,]\s*|[a-z0-9'\s-]+?\s+reported\s*[:;,]\s*|i\s+heard\s+){0,2})"
    r"(?:(?:the\s+)?(?:prophet|messenger\s+of\s+allah|allah'?s\s+messenger)\s+(?:said|say|told|asked|replied))\b"
)

# Refuge / protection clause markers: hazard terms inside these clauses
# ("وقنا عذاب النار", "أعوذ بك من النار", "protect us from the Fire") are
# down-weighted so protective duas don't get misrouted to trials_patience.
_AR_REFUGE_RE = re.compile(
    r"(?:^|\s)(?:(?:و|ف)?(?:اعوذ|نعوذ|قنا|قني|وقنا|وقهم|وقني|نجنا|نجني|اجرنا|اجرني|اصرف|عافني|عافنا|احفظني|احفظنا|امنا|اكفني|اكفنا)(?:\s|$)|لا\s+تجعلنا(?:\s|$))"
)
_EN_REFUGE_RE = re.compile(
    r"\b(?:seek\s+refuge|refuge\s+in\s+you|protect\s+(?:us|me|them)\s+from|"
    r"save\s+(?:us|me|them)\s+from|shield\s+(?:us|me|them)\s+from|"
    r"spare\s+(?:us|me|them)\s+from|avert\s+from\s+(?:us|me)|deliver\s+(?:us|me)\s+from|"
    r"make\s+(?:us|me)\s+not\b)\b"
)

# Uthmani orthographic word-level canonicalizations applied after diacritic/ta-marbuta folding.
# NOTE: 'احسن' (superlative "best") is intentionally NOT mapped here; Uthmani 'إِحْسَٰنًا'
# expands cleanly via dagger-alif handling into 'احسانا'.
_UTHMANI_TOKEN_MAP: dict[str, str] = {}
for _prefixes, _src, _dst in (
    (("", "ال", "وال", "بال", "فال", "لل", "و", "ف", "ب", "ل"), "صلوه", "صلاه"),
    (("", "ال", "وال", "بال", "فال", "لل", "و", "ف", "ب", "ل"), "زكوه", "زكاه"),
    (("", "ال", "وال", "بال", "فال", "لل", "و", "ف", "ب", "ل"), "حيوه", "حياه"),
    (("", "ال", "وال", "بال", "فال", "لل", "و", "ف", "ب", "ل", "ك"), "مشكوه", "مشكاه"),
    (("", "ال", "وال", "بال", "فال", "لل", "و", "ف", "ب", "ل"), "غدوه", "غداه"),
    (("", "و", "ف", "ب", "ل"), "رحمت", "رحمه"),
    (("", "و", "ف", "ب", "ل"), "نعمت", "نعمه"),
    (("", "و", "ف", "ب", "ل"), "جنت", "جنه"),
    (("", "و", "ف", "ب", "ل"), "سموت", "سماوات"),
    (("", "ال", "وال", "بال", "فال"), "ولدين", "والدين"),
):
    for _p in _prefixes:
        _UTHMANI_TOKEN_MAP[_p + _src] = _p + _dst

# Arabic proclitic / enclitic tuples for exact, O(T) token-base extraction.
_AR_PROC_STRICT: tuple[str, ...] = (
    "", "و", "ف", "ب", "ك", "ل", "ال", "وال", "فال", "بال", "كال", "لل", "ولل", "فلل", "وبال", "فبال", "وكال", "فكال",
)
_AR_PROC_VERB: tuple[str, ...] = (
    "", "و", "ف", "ب", "ك", "ل", "س", "وس", "فس", "ول", "فل", "لي", "ولي", "فلي",
    "ت", "ي", "ن", "ا", "ال", "وال", "فال", "بال", "كال", "لل", "ولل", "فلل", "وبال", "فبال", "وكال", "فكال",
)
_AR_ENC_NOUN: tuple[str, ...] = (
    "", "ه", "ها", "هم", "هما", "هن", "ك", "كم", "كما", "كن", "نا", "ي", "ني", "ون", "ين", "ان", "ات", "ا",
)
_AR_ENC_VERB: tuple[str, ...] = (
    "", "ه", "ها", "هم", "هما", "هن", "ك", "كم", "كما", "كن", "نا", "ي", "ني", "ون", "ين", "ان", "ات", "تم", "وا", "تن", "ت", "ا",
)


@dataclass(frozen=True)
class SceneSpec:
    """Visual, sky-palette, and SFX metadata for one modular panoramic scene."""

    scene_id: str
    beat_id: str
    sky_top: tuple[int, int, int]
    sky_bot: tuple[int, int, int]
    tint: tuple[int, int, int]
    seam_color: str
    leak_selector: str
    transition_sfx: str
    transition_sfx_dur: float
    ambient_sfx: str | None = None


@dataclass(frozen=True)
class ScenePlan:
    """Directed scene sequence, theme, and pace selected for a specific post."""

    theme_name: str
    scene_ids: tuple[str, ...]
    pace: Literal["walk", "sprint"]
    matched_keywords: tuple[str, ...] = ()


CLASSIC_SCENE_ORDER: tuple[str, ...] = (
    "sanctuary",
    "golden_path",
    "crucible",
    "sakinah_dome",
    "olive_tree",
    "fajr_summit",
)

SCENE_SPECS: dict[str, SceneSpec] = {
    # Beats 1-6 (original)
    "sanctuary": SceneSpec("sanctuary", "sh-beat-1", (7, 13, 28), (20, 34, 56), (244, 196, 101), "#f4c465", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.35),
    "golden_path": SceneSpec("golden_path", "sh-beat-2", (8, 16, 34), (18, 36, 58), (214, 168, 96), "#f4c465", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.35, "footstep_sand.wav"),
    "crucible": SceneSpec("crucible", "sh-beat-3", (18, 13, 24), (44, 24, 22), (242, 118, 38), "#f97316", "#sh-trans-ember", "ember_swell.wav", 1.50, "hearth_ambient.wav"),
    "sakinah_dome": SceneSpec("sakinah_dome", "sh-beat-4", (6, 20, 32), (14, 46, 56), (45, 212, 191), "#5eead4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "olive_tree": SceneSpec("olive_tree", "sh-beat-5", (9, 22, 30), (18, 42, 44), (116, 206, 152), "#a7f3d0", "#sh-trans-leak-gold", "organic_rise.wav", 1.65, "canopy_breeze.wav"),
    "fajr_summit": SceneSpec("fajr_summit", "sh-beat-6", (26, 24, 48), (74, 46, 52), (252, 204, 124), "#ffe5a3", "#sh-trans-leak-gold", "fajr_bloom.wav", 2.10),
    # Beats 7-12
    "crescent_oasis": SceneSpec("crescent_oasis", "sh-beat-7", (7, 17, 32), (16, 40, 52), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "organic_rise.wav", 1.65, "canopy_breeze.wav"),
    "mountain_cave": SceneSpec("mountain_cave", "sh-beat-8", (6, 12, 24), (16, 28, 46), (147, 197, 253), "#bae6fd", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "rain_garden": SceneSpec("rain_garden", "sh-beat-9", (8, 24, 34), (18, 52, 58), (94, 234, 212), "#99f6e4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75, "canopy_breeze.wav"),
    "ocean_horizon": SceneSpec("ocean_horizon", "sh-beat-10", (6, 15, 34), (14, 38, 66), (186, 230, 253), "#bae6fd", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.45),
    "mihrab_courtyard": SceneSpec("mihrab_courtyard", "sh-beat-11", (10, 14, 30), (28, 36, 58), (244, 196, 101), "#f4c465", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.90),
    "starlit_dunes": SceneSpec("starlit_dunes", "sh-beat-12", (9, 14, 30), (26, 34, 56), (253, 230, 138), "#fde68a", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.35, "footstep_sand.wav"),
    # Beats 13-21 (Nature & Cosmos)
    "flowing_rivers": SceneSpec("flowing_rivers", "sh-beat-13", (6, 22, 32), (16, 48, 52), (94, 234, 212), "#5eead4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75, "canopy_breeze.wav"),
    "storm_clearing": SceneSpec("storm_clearing", "sh-beat-14", (12, 16, 30), (34, 36, 46), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.90, "canopy_breeze.wav"),
    "cosmos_heavens": SceneSpec("cosmos_heavens", "sh-beat-15", (5, 10, 24), (14, 26, 52), (147, 197, 253), "#93c5fd", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "cloud_summits": SceneSpec("cloud_summits", "sh-beat-16", (16, 22, 42), (48, 46, 62), (252, 204, 124), "#ffe5a3", "#sh-trans-leak-gold", "fajr_bloom.wav", 2.00),
    "autumn_dusk": SceneSpec("autumn_dusk", "sh-beat-17", (22, 14, 26), (56, 28, 24), (251, 146, 60), "#fdba74", "#sh-trans-ember", "whoosh_mist.wav", 1.45, "canopy_breeze.wav"),
    "spring_meadow": SceneSpec("spring_meadow", "sh-beat-18", (10, 24, 32), (24, 48, 46), (253, 230, 138), "#fde68a", "#sh-trans-leak-gold", "organic_rise.wav", 1.65, "canopy_breeze.wav"),
    "waterfall_sanctuary": SceneSpec("waterfall_sanctuary", "sh-beat-19", (6, 18, 30), (14, 42, 54), (153, 246, 228), "#99f6e4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75, "canopy_breeze.wav"),
    "cedar_forest": SceneSpec("cedar_forest", "sh-beat-20", (8, 18, 28), (18, 36, 44), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "organic_rise.wav", 1.65, "footstep_sand.wav"),
    "rainbow_horizon": SceneSpec("rainbow_horizon", "sh-beat-21", (10, 22, 38), (28, 46, 64), (153, 246, 228), "#99f6e4", "#sh-trans-leak-cyan", "fajr_bloom.wav", 2.00),
    # Beats 22-29 (Sacred Worship & Architecture)
    "kaaba_dawn": SceneSpec("kaaba_dawn", "sh-beat-22", (14, 16, 34), (42, 34, 48), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "fajr_bloom.wav", 2.00),
    "mushaf_light": SceneSpec("mushaf_light", "sh-beat-23", (8, 14, 28), (24, 34, 52), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.75),
    "tahajjud_window": SceneSpec("tahajjud_window", "sh-beat-24", (6, 12, 26), (14, 28, 50), (186, 230, 253), "#bae6fd", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "sujood_sanctuary": SceneSpec("sujood_sanctuary", "sh-beat-25", (6, 18, 30), (16, 42, 54), (94, 234, 212), "#5eead4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "madinah_dome": SceneSpec("madinah_dome", "sh-beat-26", (8, 20, 32), (18, 46, 48), (167, 243, 208), "#a7f3d0", "#sh-trans-leak-cyan", "fajr_bloom.wav", 1.95),
    "lantern_archway": SceneSpec("lantern_archway", "sh-beat-27", (10, 14, 30), (28, 32, 52), (244, 196, 101), "#f4c465", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.45),
    "tasbih_courtyard": SceneSpec("tasbih_courtyard", "sh-beat-28", (7, 19, 32), (16, 42, 52), (153, 246, 228), "#99f6e4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "minaret_adhan": SceneSpec("minaret_adhan", "sh-beat-29", (20, 18, 40), (58, 40, 50), (252, 204, 124), "#ffe5a3", "#sh-trans-leak-gold", "fajr_bloom.wav", 2.10),
    # Beats 30-37 (Human Ethics, Seerah & Hereafter)
    "shared_lantern": SceneSpec("shared_lantern", "sh-beat-30", (8, 15, 30), (22, 34, 54), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.40, "footstep_sand.wav"),
    "charity_hand": SceneSpec("charity_hand", "sh-beat-31", (10, 16, 30), (28, 36, 50), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "organic_rise.wav", 1.65),
    "parents_shelter": SceneSpec("parents_shelter", "sh-beat-32", (10, 18, 30), (26, 38, 48), (253, 230, 138), "#fde68a", "#sh-trans-leak-gold", "organic_rise.wav", 1.65),
    "scales_horizon": SceneSpec("scales_horizon", "sh-beat-33", (10, 14, 32), (30, 32, 54), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.75),
    "caravan_hijrah": SceneSpec("caravan_hijrah", "sh-beat-34", (8, 15, 32), (22, 34, 56), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.35, "footstep_sand.wav"),
    "open_gates": SceneSpec("open_gates", "sh-beat-35", (10, 16, 32), (32, 40, 56), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 2.00),
    "quiet_library": SceneSpec("quiet_library", "sh-beat-36", (8, 14, 28), (22, 32, 48), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.70),
    "bridge_crossing": SceneSpec("bridge_crossing", "sh-beat-37", (12, 16, 30), (30, 34, 52), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.40, "footstep_sand.wav"),
    # Beats 38-45: Quranic & Prophetic Stories
    "parted_sea": SceneSpec("parted_sea", "sh-beat-38", (6, 16, 30), (14, 42, 62), (94, 234, 212), "#ccfbf1", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.50, "footstep_sand.wav"),
    "whales_depth": SceneSpec("whales_depth", "sh-beat-39", (4, 10, 24), (10, 26, 46), (94, 234, 212), "#99f6e4", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "ark_waves": SceneSpec("ark_waves", "sh-beat-40", (8, 14, 28), (20, 32, 50), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.55),
    "mount_sinai": SceneSpec("mount_sinai", "sh-beat-41", (10, 14, 28), (28, 36, 56), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85),
    "aqsa_dome": SceneSpec("aqsa_dome", "sh-beat-42", (10, 18, 34), (24, 38, 60), (255, 229, 163), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.80),
    "well_zamzam": SceneSpec("well_zamzam", "sh-beat-43", (8, 18, 32), (18, 42, 58), (153, 246, 228), "#ccfbf1", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "night_ascension": SceneSpec("night_ascension", "sh-beat-44", (6, 12, 28), (16, 28, 54), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.90),
    "cave_spiderweb": SceneSpec("cave_spiderweb", "sh-beat-45", (8, 12, 24), (20, 28, 44), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.70),
    # Beats 46-52: Heart, Sunnah & Creation Reflections
    "desert_blossom": SceneSpec("desert_blossom", "sh-beat-46", (8, 20, 30), (20, 44, 54), (153, 246, 228), "#ffe5a3", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.80),
    "pomegranate_orchard": SceneSpec("pomegranate_orchard", "sh-beat-47", (10, 22, 32), (24, 46, 54), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.50, "footstep_sand.wav"),
    "snow_peaks_silence": SceneSpec("snow_peaks_silence", "sh-beat-48", (10, 16, 32), (26, 36, 58), (226, 232, 240), "#f1f5f9", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.70),
    "compass_qiblah": SceneSpec("compass_qiblah", "sh-beat-49", (8, 14, 28), (20, 32, 52), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.65),
    "dawn_fisherman": SceneSpec("dawn_fisherman", "sh-beat-50", (14, 20, 36), (34, 42, 62), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85),
    "candle_darkness": SceneSpec("candle_darkness", "sh-beat-51", (6, 10, 22), (18, 24, 42), (255, 229, 163), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.65),
    "eternal_horizon": SceneSpec("eternal_horizon", "sh-beat-52", (14, 22, 38), (38, 48, 66), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 2.00, "footstep_sand.wav"),
    # Beats 53-62: Sacred Places, Seasons & Rituals
    "arafat_plain": SceneSpec("arafat_plain", "sh-beat-53", (12, 18, 34), (32, 42, 60), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85, "footstep_sand.wav"),
    "safa_marwa": SceneSpec("safa_marwa", "sh-beat-54", (8, 16, 30), (18, 36, 52), (94, 234, 212), "#ccfbf1", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.50, "footstep_sand.wav"),
    "ramadan_hilal": SceneSpec("ramadan_hilal", "sh-beat-55", (6, 10, 24), (18, 24, 44), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.75),
    "laylatul_qadr": SceneSpec("laylatul_qadr", "sh-beat-56", (5, 8, 22), (14, 20, 42), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.95),
    "eid_dawn": SceneSpec("eid_dawn", "sh-beat-57", (14, 20, 36), (34, 44, 62), (255, 229, 163), "#ffe5a3", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85),
    "muzdalifah_night": SceneSpec("muzdalifah_night", "sh-beat-58", (5, 9, 22), (14, 20, 38), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.70),
    "hira_summit": SceneSpec("hira_summit", "sh-beat-59", (7, 11, 24), (18, 26, 44), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.75),
    "quba_courtyard": SceneSpec("quba_courtyard", "sh-beat-60", (12, 18, 34), (28, 40, 58), (153, 246, 228), "#ccfbf1", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.75),
    "badr_horizon": SceneSpec("badr_horizon", "sh-beat-61", (10, 14, 28), (26, 34, 52), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.50, "footstep_sand.wav"),
    "uhud_valley": SceneSpec("uhud_valley", "sh-beat-62", (14, 14, 28), (34, 28, 44), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.55),
    # Beats 63-72: Quranic Parables & Metaphors
    "good_tree_roots": SceneSpec("good_tree_roots", "sh-beat-63", (8, 18, 30), (18, 40, 50), (94, 234, 212), "#ffe5a3", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.80),
    "niche_lamp": SceneSpec("niche_lamp", "sh-beat-64", (8, 12, 26), (24, 30, 48), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.90),
    "barren_rock_rain": SceneSpec("barren_rock_rain", "sh-beat-65", (8, 14, 26), (18, 30, 46), (153, 246, 228), "#ccfbf1", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.50),
    "seed_seven_ears": SceneSpec("seed_seven_ears", "sh-beat-66", (10, 16, 28), (26, 36, 48), (255, 229, 163), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.75),
    "two_seas_barrier": SceneSpec("two_seas_barrier", "sh-beat-67", (6, 16, 34), (14, 38, 60), (94, 234, 212), "#ccfbf1", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.60),
    "mountain_humility": SceneSpec("mountain_humility", "sh-beat-68", (8, 12, 26), (22, 28, 48), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85),
    "bee_meadow": SceneSpec("bee_meadow", "sh-beat-69", (10, 18, 30), (26, 38, 52), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.70),
    "ant_valley": SceneSpec("ant_valley", "sh-beat-70", (12, 16, 30), (30, 34, 52), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.45, "footstep_sand.wav"),
    "iron_anvil_sparks": SceneSpec("iron_anvil_sparks", "sh-beat-71", (14, 10, 22), (32, 22, 34), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "ember_swell.wav", 1.60),
    "ship_sailing_calm": SceneSpec("ship_sailing_calm", "sh-beat-72", (8, 16, 32), (18, 34, 56), (94, 234, 212), "#ffe5a3", "#sh-trans-leak-cyan", "whoosh_mist.wav", 1.55),
    # Beats 73-82: Heart States, Sunnah & Hereafter
    "tawbah_rain_window": SceneSpec("tawbah_rain_window", "sh-beat-73", (10, 14, 28), (26, 34, 52), (255, 229, 163), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.80),
    "sadaqah_well": SceneSpec("sadaqah_well", "sh-beat-74", (8, 18, 30), (20, 40, 52), (153, 246, 228), "#ccfbf1", "#sh-trans-leak-cyan", "sakinah_shimmer.wav", 1.70, "footstep_sand.wav"),
    "dhikr_dawn_birds": SceneSpec("dhikr_dawn_birds", "sh-beat-75", (12, 18, 34), (32, 40, 60), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85),
    "orphan_shelter": SceneSpec("orphan_shelter", "sh-beat-76", (10, 14, 28), (28, 32, 48), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.75),
    "humble_prostration": SceneSpec("humble_prostration", "sh-beat-77", (6, 10, 22), (18, 24, 42), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "sakinah_shimmer.wav", 1.80),
    "forgiving_bridge": SceneSpec("forgiving_bridge", "sh-beat-78", (10, 16, 30), (26, 34, 54), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.45, "footstep_sand.wav"),
    "hourglass_dunya": SceneSpec("hourglass_dunya", "sh-beat-79", (8, 12, 26), (22, 26, 46), (244, 196, 101), "#ffe5a3", "#sh-trans-leak-gold", "whoosh_mist.wav", 1.50),
    "book_of_deeds": SceneSpec("book_of_deeds", "sh-beat-80", (8, 14, 28), (24, 32, 52), (255, 243, 196), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.85),
    "kawthar_basin": SceneSpec("kawthar_basin", "sh-beat-81", (8, 20, 34), (18, 44, 62), (153, 246, 228), "#ccfbf1", "#sh-trans-leak-cyan", "fajr_bloom.wav", 1.90),
    "salam_meadow": SceneSpec("salam_meadow", "sh-beat-82", (10, 20, 32), (26, 44, 56), (255, 229, 163), "#fff3c4", "#sh-trans-leak-gold", "fajr_bloom.wav", 1.95, "footstep_sand.wav"),
}

ALL_SCENE_IDS: tuple[str, ...] = tuple(SCENE_SPECS.keys())

# Rule tuple: (normalized_term, weight, mode)
# Arabic modes:
#   "phrase": word-bounded phrase match (exact normalized words)
#   "exact":  strict nominal proclitics only, no suffix expansion (prevents "بر" matching "برحمتك"/"اكبر")
#   "noun":   strict proclitics + nominal enclitics
#   "verb":   verbal/nominal proclitics + enclitics (for unambiguous roots >= 3 letters)
# English modes:
#   "word":   exact \b...\b match (optional simple suffix handled explicitly with regex)
#   "prefix": \bterm[a-z]*\b for safe stems >= 5 letters (e.g. "forgiv", "repent", "prostrat")
_RuleSpec = tuple[str, float, str]
_AR_MODE_HAZARD_TERMS: frozenset[str] = frozenset({
    "نار", "جهنم", "جحيم", "عذاب", "بلاء", "ابتلاء", "كرب", "شده", "مصيبه", "عسر", "ضيق", "خوف", "حزن", "هم", "غم", "فتنه", "هلاك", "خسران",
})
_EN_MODE_HAZARD_TERMS: frozenset[str] = frozenset({
    "fire", "hell", "hellfire", "punishment", "torment", "affliction", "calamity", "hardship", "trial", "trials", "distress", "grief", "storm", "sorrow",
})


def _apply_uthmani_tokens(s: str) -> str:
    if not s:
        return ""
    tok_map = _UTHMANI_TOKEN_MAP
    return " ".join(tok_map.get(w, w) for w in s.split())


def _normalize_ar_simple(text: str) -> str:
    """Fold a keyword or short phrase into canonical stripped Arabic for rule compilation."""
    t = _INVISIBLE_RE.sub("", text or "")
    t = _DAGGER_AFTER_WAW_RE.sub("ا", t)
    t = _AR_DIACRITICS_RE.sub("", t)
    t = _ALEF_VARIANTS_RE.sub("ا", t)
    t = t.replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي").replace("ة", "ه")
    t = t.replace("ءا", "ا")
    t = _NON_WORD_AR_RE.sub(" ", t)
    return _apply_uthmani_tokens(_WHITESPACE_RE.sub(" ", t).strip())


def _prepare_arabic_forms(arabic_text: str) -> tuple[str, str, list[tuple[str, bool]]]:
    """Return (stripped_norm, expanded_norm, [(clause_text, is_refuge_clause), ...]).

    Dual normalization captures both standard Arabic spelling and Uthmani dagger-alif
    forms (e.g. 'وَبِٱلْوَٰلِدَيْنِ إِحْسَٰنًا' -> 'وبالوالدين احسانا').
    """
    raw = _INVISIBLE_RE.sub("", arabic_text or "")
    raw = raw.replace("ﷺ", " ").replace("ﷻ", " ").replace("ؑ", " ").replace("ؓ", " ").replace("ؒ", " ")
    raw = _DAGGER_AFTER_WAW_RE.sub("ا", raw)

    # Expanded form keeps dagger alif as full alif (fixes والدين / احسان / سماوات).
    has_dagger = "\u0670" in raw
    if has_dagger:
        expanded = _DAGGER_AFTER_NON_YA_RE.sub("ا", raw)
        expanded = _AR_DIACRITICS_NO_DAGGER_RE.sub("", expanded)
    else:
        expanded = ""

    # Stripped form drops dagger alif (keeps الرحمن / ذلك / هذا standard).
    stripped = _AR_DIACRITICS_RE.sub("", raw)

    def _finish(s: str) -> str:
        s = _ALEF_VARIANTS_RE.sub("ا", s)
        s = s.replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي").replace("ة", "ه")
        s = s.replace("ءا", "ا")
        s = _NON_WORD_AR_RE.sub(" ", s)
        s = _AR_HONORIFICS_RE.sub(" ", _WHITESPACE_RE.sub(" ", s).strip())
        return _apply_uthmani_tokens(s)

    s_norm = _finish(stripped)
    e_norm = _finish(expanded) if has_dagger else s_norm

    raw_clauses = [c.strip() for c in _CLAUSE_SPLIT_RE.split(s_norm) if c.strip()]
    clauses: list[tuple[str, bool]] = [
        (c, bool(_AR_REFUGE_RE.search(c))) for c in raw_clauses
    ]
    return s_norm, e_norm, clauses


def _prepare_english_forms(english_text: str) -> tuple[str, list[tuple[str, bool]]]:
    """Return (clean_text, [(clause_text, is_refuge_clause), ...]) with honorifics removed."""
    low = (english_text or "").lower()
    low = _EN_HONORIFICS_RE.sub(" ", low)
    low = _EN_WORD_CLEAN_RE.sub(" ", low)
    low = _WHITESPACE_RE.sub(" ", low).strip()
    clauses = [
        (c.strip(), bool(_EN_REFUGE_RE.search(c)))
        for c in _EN_CLAUSE_SPLIT_RE.split(low)
        if c.strip()
    ]
    return low, clauses


# Weighted, morphology-aware theme rules (Arabic + English).
_RAW_THEME_RULES: dict[str, tuple[tuple[_RuleSpec, ...], tuple[_RuleSpec, ...]]] = {
    "hajj_ramadan": (
        (
            ("ليلة القدر", 4.5, "phrase"),
            ("الصفا والمروة", 4.2, "phrase"),
            ("يوم عرفة", 4.0, "phrase"),
            ("عشر ذي الحجة", 4.0, "phrase"),
            ("شهر رمضان", 4.0, "phrase"),
            ("رمضان", 3.2, "noun"),
            ("هلال", 2.6, "noun"),
            ("حج", 2.8, "exact"),
            ("حاج", 2.4, "exact"),
            ("عرفة", 3.2, "exact"),
            ("عرفات", 3.2, "exact"),
            ("عمرة", 3.2, "exact"),
            ("معتمر", 2.6, "noun"),
            ("الصفا", 3.0, "exact"),
            ("المروة", 3.0, "exact"),
            ("مزدلفة", 3.2, "exact"),
            ("العيد", 2.6, "exact"),
            ("صيام", 2.8, "noun"),
            ("صوم", 2.6, "exact"),
            ("صائمين", 2.6, "exact"),
            ("صائم", 2.5, "noun"),
            ("عاشوراء", 3.0, "exact"),
            ("الايام البيض", 3.5, "phrase"),
            ("سحور", 2.6, "noun"),
            ("افطار", 2.6, "noun"),
            ("اعتكاف", 2.8, "noun"),
            ("تلبية", 2.8, "noun"),
            ("لبيك", 3.0, "exact"),
        ),
        (
            ("laylatul qadr", 4.2, "word"),
            ("night of decree", 4.0, "word"),
            ("ramadan", 3.2, "word"),
            ("fasting", 2.6, "word"),
            ("crescent", 2.0, "plural"),
            ("hajj", 3.0, "word"),
            ("umrah", 3.0, "word"),
            ("arafat", 3.0, "word"),
            ("arafah", 3.0, "word"),
            ("safa", 2.8, "word"),
            ("marwa", 2.8, "word"),
            ("muzdalifah", 3.0, "word"),
            ("eid", 2.5, "word"),
            ("ashura", 2.8, "word"),
            ("dhul hijjah", 3.2, "word"),
        ),
    ),
    "quran_parables": (
        (
            ("شجرة طيبة", 4.2, "phrase"),
            ("سبع سنابل", 4.5, "phrase"),
            ("مرج البحرين", 4.5, "phrase"),
            ("كمشكاة فيها مصباح", 4.8, "phrase"),
            ("مشكاة", 3.4, "noun"),
            ("زجاجة", 2.4, "noun"),
            ("مصباح", 2.2, "noun"),
            ("سنابل", 2.8, "noun"),
            ("البرزخ", 3.2, "exact"),
            ("النحل", 3.0, "exact"),
            ("النمل", 3.0, "exact"),
            ("نملة", 2.8, "noun"),
            ("الحديد", 2.6, "exact"),
            ("الفلك", 2.4, "exact"),
            ("خشوع الجبل", 4.0, "phrase"),
            ("مثله", 1.8, "exact"),
            ("كمثل", 2.4, "exact"),
            ("صفوان", 3.2, "exact"),
            ("وابل", 2.6, "exact"),
        ),
        (
            ("seven ears", 4.2, "word"),
            ("good tree", 3.8, "word"),
            ("two seas", 3.6, "word"),
            ("parable", 3.2, "plural"),
            ("mishkat", 3.5, "word"),
            ("niche", 2.8, "word"),
            ("barzakh", 3.2, "word"),
            ("honeybee", 3.0, "plural"),
            ("ant valley", 3.5, "word"),
            ("iron", 2.0, "word"),
            ("barren rock", 3.2, "word"),
        ),
    ),
    "prophetic_stories": (
        (
            ("لا تحزن", 3.8, "phrase"),
            ("ذو النون", 4.0, "phrase"),
            ("ذا النون", 4.0, "phrase"),
            ("غار ثور", 4.2, "phrase"),
            ("جبل الطور", 4.0, "phrase"),
            ("المسجد الاقصى", 4.2, "phrase"),
            ("سفينة نوح", 4.2, "phrase"),
            ("موسى", 3.2, "exact"),
            ("يونس", 3.4, "exact"),
            ("نوح", 3.0, "exact"),
            ("ابراهيم", 2.6, "exact"),
            ("يوسف", 2.8, "exact"),
            ("سليمان", 2.8, "exact"),
            ("داوود", 2.8, "exact"),
            ("عيسى", 2.6, "exact"),
            ("الطور", 2.8, "exact"),
            ("زمزم", 3.4, "exact"),
            ("الاقصى", 3.2, "exact"),
            ("معراج", 3.4, "noun"),
            ("الاسراء", 3.2, "exact"),
            ("الحوت", 3.0, "exact"),
            ("الظلمات", 2.0, "exact"),
            ("الكهف", 2.8, "exact"),
        ),
        (
            ("grieve not", 3.6, "word"),
            ("musa", 3.0, "word"),
            ("moses", 3.0, "word"),
            ("yunus", 3.2, "word"),
            ("jonah", 3.2, "word"),
            ("nuh", 3.0, "word"),
            ("noah", 3.0, "word"),
            ("sinai", 3.0, "word"),
            ("aqsa", 3.2, "word"),
            ("zamzam", 3.2, "word"),
            ("miraj", 3.2, "word"),
            ("isra", 2.8, "word"),
            ("yusuf", 2.8, "word"),
            ("joseph", 2.4, "word"),
            ("solomon", 2.6, "word"),
            ("ibrahim", 2.6, "word"),
            ("abraham", 2.4, "word"),
        ),
    ),
    "jannah_rivers": (
        (
            ("تجري من تحتها الانهار", 4.8, "phrase"),
            ("تجري من تحتها", 4.2, "phrase"),
            ("الفردوس الاعلى", 4.5, "phrase"),
            ("اسالك الجنة", 3.4, "phrase"),
            ("جنات عدن", 4.0, "phrase"),
            ("جنات النعيم", 4.0, "phrase"),
            ("جنات", 2.8, "noun"),
            ("انهار", 2.8, "exact"),
            ("نهر", 2.0, "noun"),
            ("فردوس", 3.4, "exact"),
            ("كوثر", 3.6, "exact"),
            ("النعيم", 2.4, "exact"),
            ("خلود", 2.4, "noun"),
            ("خالدين", 2.4, "exact"),
            ("سلسبيل", 3.0, "exact"),
            ("جنة", 1.9, "exact"),
        ),
        (
            ("beneath which rivers", 4.5, "word"),
            ("rivers flowing", 3.8, "word"),
            ("gardens of bliss", 4.0, "word"),
            ("gardens of eternity", 4.0, "word"),
            ("firdaus", 3.4, "word"),
            ("kawthar", 3.6, "word"),
            ("paradise", 2.4, "word"),
            ("eternal gardens", 3.6, "word"),
        ),
    ),
    "quran_knowledge": (
        (
            ("علما نافعا", 4.0, "phrase"),
            ("زدني علما", 4.2, "phrase"),
            ("يلتمس فيه علما", 4.5, "phrase"),
            ("طلب العلم", 4.0, "phrase"),
            ("كتاب الله", 3.8, "phrase"),
            ("تلاوة القران", 4.2, "phrase"),
            ("قران", 3.2, "exact"),
            ("مصحف", 3.2, "exact"),
            ("ايات", 2.2, "noun"),
            ("تلاوة", 2.8, "noun"),
            ("يتلو", 2.6, "exact"),
            ("تدبر", 2.8, "verb"),
            ("اقرا", 2.8, "exact"),
            ("قرا", 2.0, "exact"),
            ("علم", 2.4, "exact"),
            ("علما", 2.4, "exact"),
            ("العلوم", 2.4, "exact"),
            ("تعلم", 2.6, "verb"),
            ("تعليم", 2.6, "noun"),
            ("علماء", 2.8, "exact"),
            ("حكمة", 2.6, "exact"),
            ("فقه", 2.8, "exact"),
            ("فقيه", 2.8, "exact"),
            ("قلم", 2.6, "exact"),
            ("كتاب", 1.6, "exact"),
        ),
        (
            ("seek knowledge", 3.8, "word"),
            ("beneficial knowledge", 3.8, "word"),
            ("book of allah", 3.6, "word"),
            ("quran", 3.0, "word"),
            ("recite", 2.6, "word"),
            ("reciting", 2.6, "word"),
            ("recitation", 2.6, "word"),
            ("verses", 1.8, "word"),
            ("knowledge", 2.0, "word"),
            ("wisdom", 2.2, "word"),
            ("scholar", 2.6, "plural"),
            ("learn", 2.0, "word"),
            ("learning", 2.0, "word"),
            ("teach", 2.0, "word"),
            ("teaching", 2.0, "word"),
            ("jurisprudence", 2.8, "word"),
            ("pen", 1.8, "word"),
        ),
    ),
    "worship_night": (
        (
            ("قيام الليل", 4.2, "phrase"),
            ("صلاة الفجر", 3.8, "phrase"),
            ("صلاة الليل", 3.8, "phrase"),
            ("اقم الصلاة", 3.6, "phrase"),
            ("من صلى", 3.4, "phrase"),
            ("ذكر الله", 3.6, "phrase"),
            ("بذكر الله", 3.6, "phrase"),
            ("لذكر الله", 3.6, "phrase"),
            ("اذكروا الله", 3.6, "phrase"),
            ("سبحان الله", 3.2, "phrase"),
            ("الحمد لله", 2.6, "phrase"),
            ("لا اله الا الله", 3.0, "phrase"),
            ("الله اكبر", 3.0, "phrase"),
            ("اصبحنا واصبح الملك", 4.0, "phrase"),
            ("امسينا وامسي الملك", 4.0, "phrase"),
            ("سورة الكهف", 2.4, "phrase"),
            ("صلاة", 2.8, "noun"),
            ("صلى", 2.6, "wf_exact"),
            ("يصلي", 2.4, "exact"),
            ("تصلي", 2.2, "exact"),
            ("سجود", 3.0, "noun"),
            ("ساجد", 2.6, "noun"),
            ("اسجد", 2.8, "exact"),
            ("ركوع", 2.8, "noun"),
            ("تهجد", 3.4, "verb"),
            ("اذان", 3.0, "noun"),
            ("موذن", 2.8, "noun"),
            ("تسبيح", 3.0, "noun"),
            ("سبحان", 2.6, "exact"),
            ("سبح", 2.4, "exact"),
            ("مسبح", 2.4, "noun"),
            ("اذكار", 3.0, "noun"),
            ("ذكرك", 3.0, "exact"),
            ("الذكر", 2.4, "phrase"),
            ("ذاكرين", 2.6, "exact"),
            ("مسجد", 2.8, "noun"),
            ("مساجد", 2.8, "exact"),
            ("محراب", 3.0, "noun"),
            ("فانوس", 2.6, "noun"),
            ("مناجاة", 2.8, "noun"),
            ("دعاء", 1.8, "exact"),
            ("ادعوني", 2.2, "exact"),
            ("مصلي", 2.6, "noun"),
            ("خشوع", 2.6, "noun"),
            ("خاشعين", 2.6, "exact"),
            ("تقبل منا", 2.6, "phrase"),
        ),
        (
            ("night prayer", 3.8, "word"),
            ("tahajjud", 3.4, "word"),
            ("fajr prayer", 3.4, "word"),
            ("prayer", 2.4, "plural"),
            ("pray", 2.2, "word"),
            ("prays", 2.2, "word"),
            ("praying", 2.2, "word"),
            ("prostrat", 3.0, "stem"),
            ("sujood", 3.2, "word"),
            ("adhan", 3.0, "word"),
            ("tasbih", 3.0, "word"),
            ("dhikr", 3.0, "word"),
            ("remembrance", 2.4, "word"),
            ("glorify", 2.4, "word"),
            ("exalted", 1.8, "word"),
            ("mosque", 2.8, "plural"),
            ("masjid", 2.8, "plural"),
            ("worship", 2.0, "word"),
            ("supplication", 2.0, "plural"),
            ("accept from us", 2.4, "word"),
        ),
    ),
    "seerah_prophetic": (
        (
            ("غار حراء", 4.4, "phrase"),
            ("المدينة المنورة", 4.2, "phrase"),
            ("مكة المكرمة", 4.0, "phrase"),
            ("البيت الحرام", 4.0, "phrase"),
            ("المسجد الحرام", 4.0, "phrase"),
            ("مسجد قباء", 4.0, "phrase"),
            ("غزوة بدر", 4.0, "phrase"),
            ("يوم بدر", 3.8, "phrase"),
            ("جبل احد", 4.0, "phrase"),
            ("غزوة احد", 4.0, "phrase"),
            ("هجرة النبي", 4.2, "phrase"),
            ("رسول الله", 2.2, "phrase"),
            ("ام المؤمنين", 3.4, "phrase"),
            ("نبي", 1.9, "exact"),
            ("رسول", 1.9, "exact"),
            ("محمد", 2.4, "exact"),
            ("المدينة", 2.4, "exact"),
            ("هجرة", 3.2, "noun"),
            ("هاجر", 2.8, "verb"),
            ("مكة", 2.8, "exact"),
            ("كعبة", 3.4, "noun"),
            ("طائف", 3.0, "exact"),
            ("صحابي", 2.8, "exact"),
            ("صحابة", 2.8, "exact"),
            ("قريش", 3.0, "exact"),
            ("الانصار", 3.0, "exact"),
            ("المهاجرين", 3.0, "exact"),
            ("سيرة", 3.0, "noun"),
            ("حراء", 3.2, "exact"),
            ("قباء", 3.2, "exact"),
            ("بدر", 2.4, "exact"),
        ),
        (
            ("cave of hira", 4.4, "word"),
            ("masjid quba", 4.0, "word"),
            ("prophet muhammad", 3.4, "word"),
            ("prophet", 1.9, "plural"),
            ("messenger", 1.7, "plural"),
            ("muhammad", 2.4, "word"),
            ("madinah", 3.0, "word"),
            ("medina", 3.0, "word"),
            ("makkah", 3.0, "word"),
            ("mecca", 3.0, "word"),
            ("kaaba", 3.2, "word"),
            ("hijrah", 3.4, "word"),
            ("ta'if", 2.8, "word"),
            ("taif", 2.8, "word"),
            ("companion", 2.4, "plural"),
            ("quraysh", 3.0, "word"),
            ("seerah", 3.0, "word"),
            ("hira", 3.0, "word"),
        ),
    ),
    "brotherhood_ethics": (
        (
            ("بر الوالدين", 4.6, "phrase"),
            ("صلة الرحم", 4.5, "phrase"),
            ("صلوا ارحامكم", 4.5, "phrase"),
            ("قرة اعين", 4.0, "phrase"),
            ("قرة عين", 4.0, "phrase"),
            ("كما ربياني صغيرا", 4.4, "phrase"),
            ("ارحمهما", 3.6, "exact"),
            ("والدين", 3.4, "noun"),
            ("والديه", 3.4, "exact"),
            ("ابويك", 3.2, "exact"),
            ("ابوين", 3.2, "exact"),
            ("ازواجنا", 2.6, "exact"),
            ("ذرياتنا", 2.6, "exact"),
            ("ذرية", 2.4, "exact"),
            ("بر", 2.8, "exact"),
            ("بارا", 2.8, "exact"),
            ("ابرار", 2.6, "exact"),
            ("ارحام", 3.2, "noun"),
            ("صدقة", 3.4, "noun"),
            ("تصدق", 3.0, "verb"),
            ("انفق", 2.8, "verb"),
            ("انفاق", 2.8, "noun"),
            ("يتيم", 3.4, "noun"),
            ("ايتام", 3.4, "noun"),
            ("مسكين", 2.8, "noun"),
            ("مساكين", 2.8, "noun"),
            ("فقراء", 2.6, "exact"),
            ("اخ", 2.2, "exact"),
            ("اخوك", 2.6, "exact"),
            ("اخيك", 2.6, "exact"),
            ("اخاك", 2.6, "exact"),
            ("اخوان", 2.8, "exact"),
            ("اخوة", 2.8, "exact"),
            ("اخلاقه", 2.6, "exact"),
            ("خلق", 2.2, "exact"),
            ("اخلاق", 2.8, "exact"),
            ("احسان", 2.8, "noun"),
            ("محسنين", 2.6, "exact"),
            ("جار", 2.8, "exact"),
            ("جاره", 2.8, "exact"),
            ("جارك", 2.8, "exact"),
            ("جيران", 2.8, "exact"),
            ("امانة", 2.4, "noun"),
            ("امانتك", 2.4, "exact"),
            ("مظلوم", 2.6, "noun"),
            ("قسط", 2.4, "exact"),
            ("عدل", 2.4, "exact"),
        ),
        (
            ("kindness to parents", 4.2, "word"),
            ("parents", 3.2, "word"),
            ("mother", 2.6, "plural"),
            ("father", 2.6, "plural"),
            ("wives and offspring", 3.6, "word"),
            ("offspring", 2.6, "word"),
            ("charity", 3.2, "word"),
            ("sadaqah", 3.4, "word"),
            ("brotherhood", 3.2, "word"),
            ("brother", 2.2, "plural"),
            ("orphan", 3.2, "plural"),
            ("needy", 2.4, "word"),
            ("kindness", 2.6, "word"),
            ("character", 2.4, "word"),
            ("neighbor", 2.8, "plural"),
            ("neighbour", 2.8, "plural"),
            ("generous", 2.2, "word"),
            ("generosity", 2.4, "word"),
            ("justice", 2.4, "word"),
        ),
    ),
    "dunya_hereafter": (
        (
            ("يوم القيامة", 4.2, "phrase"),
            ("يوم الحساب", 4.2, "phrase"),
            ("يوم الدين", 3.8, "phrase"),
            ("اليوم الاخر", 3.8, "phrase"),
            ("واليوم الاخر", 3.8, "phrase"),
            ("ميزان", 3.4, "noun"),
            ("موازين", 3.2, "noun"),
            ("والعصر", 3.4, "phrase"),
            ("دنيا", 2.4, "exact"),
            ("اخرة", 3.0, "exact"),
            ("الصراط", 2.6, "exact"),
            ("حساب", 2.8, "exact"),
            ("موت", 2.6, "exact"),
            ("القبور", 2.8, "exact"),
            ("قبر", 2.6, "exact"),
            ("القيامة", 3.2, "exact"),
            ("النشور", 2.8, "exact"),
            ("البعث", 2.8, "exact"),
            ("المصير", 2.6, "exact"),
            ("الساعة", 2.2, "exact"),
            ("صحائف", 3.0, "noun"),
            ("خواتيم", 2.4, "exact"),
        ),
        (
            ("day of judgment", 4.0, "word"),
            ("day of resurrection", 4.0, "word"),
            ("last day", 3.4, "word"),
            ("by time", 3.4, "word"),
            ("scales", 3.2, "word"),
            ("scale", 2.6, "word"),
            ("mizan", 3.4, "word"),
            ("sirat", 3.0, "word"),
            ("hereafter", 3.0, "word"),
            ("dunya", 2.6, "word"),
            ("worldly", 2.2, "word"),
            ("accountability", 2.8, "word"),
            ("fleeting", 2.4, "word"),
            ("resurrection", 2.8, "word"),
            ("grave", 2.4, "plural"),
            ("destination", 2.0, "word"),
        ),
    ),
    "creation_cosmos": (
        (
            ("ما خلقت هذا باطلا", 4.5, "phrase"),
            ("سماوات والارض", 4.0, "phrase"),
            ("خلق السماوات", 4.0, "phrase"),
            ("سماوات", 2.8, "exact"),
            ("سماء", 2.2, "noun"),
            ("ارض", 0.6, "exact"),
            ("نجوم", 2.8, "noun"),
            ("كواكب", 3.0, "noun"),
            ("قمر", 2.4, "noun"),
            ("شمس", 2.4, "noun"),
            ("بحار", 2.8, "noun"),
            ("بحر", 2.6, "noun"),
            ("جبال", 2.6, "noun"),
            ("جبل", 2.2, "noun"),
            ("سحاب", 2.6, "noun"),
            ("غمام", 2.6, "noun"),
            ("شلال", 3.0, "noun"),
            ("العرش العظيم", 3.2, "phrase"),
            ("العرش", 2.2, "exact"),
            ("خلقت", 2.2, "exact"),
            ("خالق", 2.4, "exact"),
            ("مخلوقات", 2.6, "exact"),
            ("المشرق والمغرب", 3.2, "phrase"),
        ),
        (
            ("heavens and earth", 3.8, "word"),
            ("heavens", 2.6, "word"),
            ("cosmos", 3.2, "word"),
            ("stars", 2.6, "word"),
            ("planets", 2.8, "word"),
            ("galaxies", 3.0, "word"),
            ("oceans", 2.8, "word"),
            ("ocean", 2.6, "word"),
            ("seas", 2.4, "word"),
            ("mountains", 2.6, "word"),
            ("clouds", 2.4, "word"),
            ("creation", 2.2, "word"),
            ("created", 1.6, "word"),
            ("aimlessly", 2.6, "word"),
            ("throne", 2.2, "word"),
            ("east and west", 2.8, "word"),
        ),
    ),
    "trials_patience": (
        (
            ("مع العسر يسرا", 4.5, "phrase"),
            ("في سبيل الله", 2.4, "phrase"),
            ("صبر", 3.2, "verb"),
            ("صابرين", 3.2, "exact"),
            ("اصبر", 3.2, "exact"),
            ("بلاء", 3.0, "noun"),
            ("ابتلاء", 3.0, "noun"),
            ("ابتلى", 2.8, "exact"),
            ("كرب", 3.0, "noun"),
            ("شدة", 2.6, "noun"),
            ("الشدائد", 2.8, "exact"),
            ("جاهد", 3.0, "verb"),
            ("جهاد", 3.0, "noun"),
            ("عسر", 2.8, "exact"),
            ("يسرا", 2.2, "exact"),
            ("حزن", 2.6, "noun"),
            ("خوف", 2.0, "noun"),
            ("ضيق", 2.4, "noun"),
            ("مصيبة", 2.8, "noun"),
            ("ظلم", 1.8, "exact"),
            ("ظالمين", 1.9, "exact"),
            ("نار", 2.2, "exact"),
            ("جهنم", 2.6, "exact"),
            ("جحيم", 2.6, "exact"),
            ("عذاب", 2.2, "exact"),
            ("ثبت", 2.2, "exact"),
            ("ثبات", 2.6, "noun"),
            ("وعثاء", 2.8, "exact"),
            ("فتنة", 2.6, "noun"),
        ),
        (
            ("with hardship comes ease", 4.5, "word"),
            ("patience", 3.2, "word"),
            ("patient", 2.8, "word"),
            ("steadfast", 2.8, "word"),
            ("trial", 2.6, "plural"),
            ("hardship", 2.8, "word"),
            ("ease", 1.5, "word"),
            ("strive", 2.6, "word"),
            ("striving", 2.6, "word"),
            ("struggle", 2.6, "plural"),
            ("grief", 2.6, "word"),
            ("affliction", 2.8, "plural"),
            ("distress", 2.6, "word"),
            ("storm", 2.4, "plural"),
            ("fire", 2.0, "word"),
            ("calamity", 2.8, "word"),
        ),
    ),
    "mercy_paradise": (
        (
            ("لا تقنطوا من رحمة الله", 4.8, "phrase"),
            ("توبة نصوح", 4.2, "phrase"),
            ("حسبي الله", 2.8, "phrase"),
            ("توكلت على الله", 3.0, "phrase"),
            ("رحمة", 3.0, "noun"),
            ("رحمتك", 3.2, "exact"),
            ("ارحم", 2.8, "exact"),
            ("ارحمنا", 3.2, "exact"),
            ("ارحمني", 3.2, "exact"),
            ("ترحمنا", 3.0, "exact"),
            ("راحمين", 2.8, "exact"),
            ("الرحمن", 2.0, "exact"),
            ("الرحيم", 2.0, "exact"),
            ("مغفرة", 3.4, "noun"),
            ("غفران", 3.2, "noun"),
            ("اغفر", 3.2, "exact"),
            ("يغفر", 3.0, "exact"),
            ("تغفر", 3.0, "exact"),
            ("استغفر", 3.4, "verb"),
            ("استغفار", 3.4, "noun"),
            ("غفور", 2.8, "exact"),
            ("غفار", 2.8, "exact"),
            ("عفو", 3.0, "exact"),
            ("فاعف", 3.2, "exact"),
            ("واعف", 3.2, "exact"),
            ("يعفو", 2.8, "exact"),
            ("توبة", 3.2, "noun"),
            ("تاب", 2.8, "exact"),
            ("تابوا", 2.8, "exact"),
            ("يتوب", 2.8, "exact"),
            ("ذنوب", 2.6, "noun"),
            ("خطايا", 2.8, "noun"),
            ("نقني", 2.8, "exact"),
            ("رضوان", 2.8, "noun"),
            ("سكينة", 3.6, "noun"),
            ("اطمئنان", 2.8, "noun"),
            ("سلام", 1.8, "exact"),
            ("جنة", 2.0, "exact"),
            ("توكل", 2.4, "verb"),
            ("انبنا", 2.4, "exact"),
        ),
        (
            ("do not despair", 4.0, "word"),
            ("mercy", 2.8, "word"),
            ("merciful", 2.4, "word"),
            ("forgiv", 3.0, "stem"),
            ("compassion", 2.6, "word"),
            ("repent", 3.0, "stem"),
            ("pardon", 3.0, "stem"),
            ("sins", 2.2, "word"),
            ("tranquil", 3.0, "stem"),
            ("sakinah", 3.6, "word"),
            ("peace", 1.8, "word"),
            ("rely", 2.0, "word"),
            ("relied", 2.0, "word"),
            ("cleanse", 2.4, "word"),
        ),
    ),
    "guidance_light": (
        (
            ("الصراط المستقيم", 4.5, "phrase"),
            ("ثبت قلبي", 3.8, "phrase"),
            ("مقلب القلوب", 3.8, "phrase"),
            ("نور", 2.8, "exact"),
            ("انر", 2.8, "exact"),
            ("اضاء", 2.8, "exact"),
            ("ضياء", 2.8, "exact"),
            ("هدى", 2.8, "exact"),
            ("هداية", 3.2, "noun"),
            ("اهد", 2.8, "exact"),
            ("اهدنا", 3.4, "exact"),
            ("اهدني", 3.4, "exact"),
            ("رشد", 2.6, "exact"),
            ("رشدا", 2.6, "exact"),
            ("قبلة", 3.0, "exact"),
            ("فجر", 2.4, "exact"),
            ("قلب", 2.2, "noun"),
            ("قلوب", 2.4, "noun"),
            ("بصيرة", 2.8, "noun"),
            ("بصر", 1.6, "exact"),
            ("ليل", 1.3, "exact"),
            ("طريق", 1.8, "exact"),
            ("سبيل", 1.6, "exact"),
            ("سفر", 2.4, "noun"),
        ),
        (
            ("straight path", 4.2, "word"),
            ("right course", 3.0, "word"),
            ("right guidance", 3.6, "word"),
            ("light", 2.4, "word"),
            ("guidance", 3.0, "word"),
            ("guide", 2.4, "word"),
            ("guided", 2.4, "word"),
            ("illuminat", 3.0, "stem"),
            ("qiblah", 3.0, "word"),
            ("dawn", 2.2, "word"),
            ("heart", 2.0, "plural"),
            ("insight", 2.2, "word"),
            ("journey", 2.2, "word"),
            ("travel", 2.2, "word"),
        ),
    ),
    "gratitude_blessing": (
        (
            ("رزقا طيبا", 4.0, "phrase"),
            ("شكر", 3.0, "verb"),
            ("شاكرين", 3.0, "exact"),
            ("شكور", 3.0, "exact"),
            ("رزق", 3.0, "noun"),
            ("ارزقني", 3.2, "exact"),
            ("ارزقنا", 3.2, "exact"),
            ("بركة", 3.0, "noun"),
            ("بارك", 3.0, "exact"),
            ("مبارك", 2.8, "exact"),
            ("نعمة", 3.0, "noun"),
            ("نعمك", 3.2, "exact"),
            ("انعمت", 3.0, "exact"),
            ("غيث", 3.2, "exact"),
            ("مطر", 3.0, "noun"),
            ("ماء", 2.0, "exact"),
            ("سقانا", 2.8, "exact"),
            ("اطعمنا", 2.8, "exact"),
            ("شجر", 2.4, "noun"),
            ("زيتون", 3.0, "noun"),
            ("رمان", 3.0, "noun"),
            ("نخل", 2.8, "noun"),
            ("ربيع", 2.4, "exact"),
            ("خير", 0.9, "exact"),
            ("طيب", 0.9, "exact"),
            ("طيبا", 1.2, "exact"),
            ("حسنة", 1.6, "exact"),
        ),
        (
            ("gratitude", 3.2, "word"),
            ("grateful", 3.0, "word"),
            ("thankful", 3.0, "word"),
            ("thank", 2.0, "word"),
            ("blessing", 2.8, "plural"),
            ("provision", 3.0, "word"),
            ("bounty", 2.8, "word"),
            ("rain", 2.8, "word"),
            ("harvest", 2.8, "word"),
            ("olive", 3.0, "word"),
            ("pomegranate", 3.0, "plural"),
            ("tree", 1.8, "plural"),
            ("fed us", 2.6, "word"),
            ("sustenance", 2.8, "word"),
        ),
    ),
}

# Curated topic_tag / content_type nudges (tie-breakers & metadata support).
_TOPIC_TAG_BOOSTS: dict[str, tuple[tuple[str, float], ...]] = {
    "hajj": (("hajj_ramadan", 2.2),),
    "umrah": (("hajj_ramadan", 2.2),),
    "ramadan": (("hajj_ramadan", 2.2),),
    "eid": (("hajj_ramadan", 2.2),),
    "arafah": (("hajj_ramadan", 2.2),),
    "dhul_hijjah": (("hajj_ramadan", 2.0),),
    "ashura": (("hajj_ramadan", 1.6),),
    "white_days": (("hajj_ramadan", 1.6),),
    "quran_parables": (("quran_parables", 2.4),),
    "parable": (("quran_parables", 2.2),),
    "prophetic_stories": (("prophetic_stories", 2.0),),
    "jannah": (("jannah_rivers", 2.0),),
    "knowledge": (("quran_knowledge", 1.8),),
    "quran": (("quran_knowledge", 1.4),),
    "morning_adhkar": (("worship_night", 1.6), ("gratitude_blessing", 0.8)),
    "evening_adhkar": (("worship_night", 1.6),),
    "sleep_waking": (("worship_night", 1.4), ("mercy_paradise", 0.6)),
    "jumuah": (("worship_night", 1.6), ("guidance_light", 0.8)),
    "istighfar": (("mercy_paradise", 2.2),),
    "forgiveness": (("mercy_paradise", 2.0),),
    "mercy": (("mercy_paradise", 2.0),),
    "tawbah": (("mercy_paradise", 2.0),),
    "acceptance": (("worship_night", 1.5), ("mercy_paradise", 0.8)),
    "trust": (("mercy_paradise", 1.5), ("guidance_light", 0.8)),
    "protection": (("mercy_paradise", 1.4), ("trials_patience", 0.6)),
    "distress_relief": (("trials_patience", 1.8), ("mercy_paradise", 0.8)),
    "patience": (("trials_patience", 2.0),),
    "revelation": (("seerah_prophetic", 2.2),),
    "sacrifice": (("seerah_prophetic", 1.8),),
    "seerah": (("seerah_prophetic", 1.4),),
    "parents_family": (("brotherhood_ethics", 2.2),),
    "family": (("brotherhood_ethics", 2.0),),
    "justice": (("brotherhood_ethics", 1.8),),
    "charity": (("brotherhood_ethics", 2.0),),
    "hereafter": (("dunya_hereafter", 2.0),),
    "reflection": (("creation_cosmos", 2.0),),
    "guidance": (("guidance_light", 1.8),),
    "travel": (("guidance_light", 1.8),),
    "gratitude": (("gratitude_blessing", 1.8),),
}

# All 82 scenes are now represented across the 14 thematic arcs (zero orphaned scenes).
_THEME_ARCS: dict[str, tuple[tuple[str, ...], ...]] = {
    "hajj_ramadan": (
        ("ramadan_hilal", "laylatul_qadr", "arafat_plain", "safa_marwa", "muzdalifah_night", "eid_dawn"),
        ("kaaba_dawn", "safa_marwa", "arafat_plain", "well_zamzam", "quba_courtyard", "eid_dawn"),
    ),
    "quran_parables": (
        ("niche_lamp", "good_tree_roots", "seed_seven_ears", "two_seas_barrier", "mountain_humility", "fajr_summit"),
        ("good_tree_roots", "barren_rock_rain", "bee_meadow", "ant_valley", "iron_anvil_sparks", "ship_sailing_calm"),
    ),
    "prophetic_stories": (
        ("parted_sea", "whales_depth", "ark_waves", "mount_sinai", "aqsa_dome", "fajr_summit"),
        ("cave_spiderweb", "mountain_cave", "well_zamzam", "night_ascension", "aqsa_dome", "eternal_horizon"),
    ),
    "jannah_rivers": (
        ("open_gates", "flowing_rivers", "waterfall_sanctuary", "kawthar_basin", "salam_meadow", "fajr_summit"),
        ("flowing_rivers", "pomegranate_orchard", "kawthar_basin", "spring_meadow", "olive_tree", "eternal_horizon"),
    ),
    "quran_knowledge": (
        ("mushaf_light", "quiet_library", "niche_lamp", "mountain_humility", "compass_qiblah", "fajr_summit"),
        ("quiet_library", "mushaf_light", "candle_darkness", "good_tree_roots", "book_of_deeds", "eternal_horizon"),
    ),
    "worship_night": (
        ("tahajjud_window", "mihrab_courtyard", "sujood_sanctuary", "tasbih_courtyard", "minaret_adhan", "kaaba_dawn"),
        ("sanctuary", "lantern_archway", "laylatul_qadr", "humble_prostration", "dhikr_dawn_birds", "fajr_summit"),
    ),
    "seerah_prophetic": (
        ("madinah_dome", "hira_summit", "caravan_hijrah", "cave_spiderweb", "badr_horizon", "uhud_valley"),
        ("kaaba_dawn", "well_zamzam", "quba_courtyard", "madinah_dome", "night_ascension", "eternal_horizon"),
    ),
    "brotherhood_ethics": (
        ("shared_lantern", "sadaqah_well", "orphan_shelter", "forgiving_bridge", "seed_seven_ears", "fajr_summit"),
        ("parents_shelter", "shared_lantern", "charity_hand", "orphan_shelter", "salam_meadow", "eternal_horizon"),
    ),
    "dunya_hereafter": (
        ("hourglass_dunya", "scales_horizon", "book_of_deeds", "bridge_crossing", "kawthar_basin", "eternal_horizon"),
        ("scales_horizon", "hourglass_dunya", "autumn_dusk", "bridge_crossing", "open_gates", "fajr_summit"),
    ),
    "creation_cosmos": (
        ("cosmos_heavens", "two_seas_barrier", "cloud_summits", "snow_peaks_silence", "cedar_forest", "rainbow_horizon"),
        ("ocean_horizon", "cosmos_heavens", "ship_sailing_calm", "waterfall_sanctuary", "bee_meadow", "eternal_horizon"),
    ),
    "trials_patience": (
        ("storm_clearing", "crucible", "iron_anvil_sparks", "mountain_cave", "tawbah_rain_window", "fajr_summit"),
        ("crucible", "storm_clearing", "desert_blossom", "tawbah_rain_window", "forgiving_bridge", "eternal_horizon"),
    ),
    "mercy_paradise": (
        ("tawbah_rain_window", "desert_blossom", "kawthar_basin", "open_gates", "salam_meadow", "eternal_horizon"),
        ("open_gates", "flowing_rivers", "rain_garden", "salam_meadow", "sakinah_dome", "fajr_summit"),
    ),
    "guidance_light": (
        ("niche_lamp", "compass_qiblah", "candle_darkness", "mushaf_light", "cloud_summits", "fajr_summit"),
        ("sanctuary", "lantern_archway", "starlit_dunes", "golden_path", "dhikr_dawn_birds", "eternal_horizon"),
    ),
    "gratitude_blessing": (
        ("crescent_oasis", "seed_seven_ears", "sadaqah_well", "olive_tree", "cedar_forest", "fajr_summit"),
        ("desert_blossom", "pomegranate_orchard", "well_zamzam", "rain_garden", "salam_meadow", "dawn_fisherman"),
    ),
}

# Scene-level keyword affinities so specific words promote their exact visual world.
_RAW_SCENE_RULES: dict[str, tuple[tuple[_RuleSpec, ...], tuple[_RuleSpec, ...]]] = {
    "sanctuary": ((("محراب", 1.8, "noun"), ("عبادة", 1.6, "noun"), ("سكون", 1.6, "noun")), (("sanctuary", 2.0, "word"),)),
    "golden_path": ((("الصراط المستقيم", 3.0, "phrase"), ("طريق", 1.8, "exact"), ("سفر", 2.2, "exact")), (("straight path", 3.0, "word"), ("path", 1.8, "word"), ("travel", 2.0, "word"))),
    "crucible": ((("بلاء", 2.8, "noun"), ("شدة", 2.6, "noun"), ("كرب", 2.6, "noun"), ("عسر", 2.4, "exact")), (("trial", 2.6, "plural"), ("hardship", 2.8, "word"), ("crucible", 3.0, "word"))),
    "sakinah_dome": ((("سكينة", 3.6, "noun"), ("اطمئنان", 2.8, "noun"), ("مطمئن", 2.8, "noun")), (("sakinah", 3.6, "word"), ("tranquil", 3.0, "stem"))),
    "olive_tree": ((("زيتون", 3.4, "noun"), ("مباركة", 2.0, "exact"), ("شجر", 1.8, "noun")), (("olive", 3.4, "word"),)),
    "fajr_summit": ((("فجر", 2.8, "exact"), ("صبح", 2.2, "exact"), ("اصبحنا", 2.4, "exact")), (("dawn", 2.6, "word"), ("fajr", 2.8, "word"), ("morning", 2.0, "word"))),
    "crescent_oasis": ((("واحة", 3.0, "noun"), ("هلال", 2.2, "noun"), ("نعمك", 2.2, "exact"), ("نعمة", 2.2, "noun"), ("انعمت", 2.0, "exact")), (("oasis", 3.0, "word"),)),
    "mountain_cave": ((("كهف", 3.8, "noun"),), (("cave", 2.6, "word"), ("kahf", 3.4, "word"))),
    "rain_garden": ((("غيث", 3.2, "exact"), ("مطر", 3.0, "noun")), (("rain", 2.8, "word"),)),
    "ocean_horizon": ((("بحار", 2.8, "noun"), ("البحر", 2.2, "exact")), (("ocean", 2.8, "plural"), ("seas", 2.4, "word"))),
    "mihrab_courtyard": ((("محراب", 3.4, "noun"), ("قبل", 1.0, "exact"), ("تقبل", 2.0, "exact")), (("mihrab", 3.4, "word"),)),
    "starlit_dunes": ((("صحراء", 2.6, "noun"), ("سفر", 2.2, "exact"), ("نجوم", 2.2, "noun")), (("dunes", 2.8, "word"), ("desert", 2.4, "word"))),
    "flowing_rivers": ((("تجري من تحتها الانهار", 4.0, "phrase"), ("انهار", 3.2, "exact")), (("rivers flowing", 3.8, "word"), ("rivers", 2.8, "word"))),
    "storm_clearing": ((("يسرا", 2.6, "exact"), ("فرج", 3.0, "exact"), ("كشف", 2.0, "exact")), (("storm", 2.8, "plural"), ("ease", 2.0, "word"), ("relief", 2.6, "word"))),
    "cosmos_heavens": ((("السماوات", 3.2, "exact"), ("نجوم", 2.8, "noun"), ("كواكب", 3.0, "noun")), (("heavens", 3.0, "word"), ("cosmos", 3.2, "word"), ("stars", 2.6, "word"))),
    "cloud_summits": ((("سحاب", 3.2, "noun"), ("غمام", 3.2, "noun"), ("فوق", 1.0, "exact")), (("clouds", 3.0, "word"), ("cloud", 2.6, "word"))),
    "autumn_dusk": ((("امسينا", 2.6, "exact"), ("مساء", 2.4, "exact"), ("دنيانا", 2.2, "exact")), (("dusk", 2.8, "word"), ("evening", 2.4, "word"), ("autumn", 2.8, "word"))),
    "spring_meadow": ((("ربيع", 3.2, "exact"), ("حدائق", 2.8, "exact"), ("رياض", 2.8, "exact")), (("meadow", 2.8, "word"), ("spring", 2.4, "word"))),
    "waterfall_sanctuary": ((("شلال", 3.6, "noun"), ("عيون", 2.6, "exact"), ("عين", 1.6, "exact")), (("waterfall", 3.4, "word"), ("springs", 2.4, "word"))),
    "cedar_forest": ((("ارز", 3.0, "exact"), ("شجر", 2.0, "noun"), ("غابة", 3.0, "noun")), (("forest", 2.8, "word"), ("cedar", 3.0, "word"))),
    "rainbow_horizon": ((("الوان", 2.4, "noun"), ("وانظر", 1.8, "exact")), (("rainbow", 3.2, "word"),)),
    "kaaba_dawn": ((("كعبة", 3.8, "noun"), ("البيت الحرام", 3.8, "phrase"), ("المسجد الحرام", 3.8, "phrase"), ("مكة", 2.6, "exact")), (("kaaba", 3.6, "word"), ("makkah", 2.6, "word"), ("mecca", 2.6, "word"))),
    "mushaf_light": ((("مصحف", 3.6, "noun"), ("القران", 3.0, "exact"), ("تلاوة", 3.0, "noun"), ("اقرا", 2.8, "exact")), (("quran", 2.8, "word"), ("mushaf", 3.6, "word"), ("recite", 2.6, "word"))),
    "tahajjud_window": ((("تهجد", 3.8, "verb"), ("قيام الليل", 3.8, "phrase"), ("ثلث الليل", 3.6, "phrase")), (("tahajjud", 3.6, "word"), ("night prayer", 3.4, "word"))),
    "sujood_sanctuary": ((("سجود", 3.6, "noun"), ("اسجد", 3.4, "exact"), ("ساجد", 3.0, "noun")), (("sujood", 3.4, "word"), ("prostrat", 3.2, "stem"))),
    "madinah_dome": ((("المدينة", 3.4, "exact"), ("المدينة المنورة", 4.0, "phrase"), ("الانصار", 2.6, "exact")), (("madinah", 3.4, "word"), ("medina", 3.4, "word"))),
    "lantern_archway": ((("فانوس", 3.2, "noun"), ("سراج", 3.0, "noun"), ("مصباح", 2.4, "noun")), (("lantern", 2.8, "word"),)),
    "tasbih_courtyard": ((("تسبيح", 3.6, "noun"), ("سبحان الله", 3.6, "phrase"), ("سبحان", 3.0, "exact"), ("سبح", 2.8, "exact")), (("tasbih", 3.6, "word"), ("glorify", 2.6, "word"))),
    "minaret_adhan": ((("اذان", 3.6, "noun"), ("موذن", 3.4, "noun"), ("مئذنة", 3.4, "noun"), ("صلاة", 2.0, "noun")), (("adhan", 3.6, "word"), ("minaret", 3.4, "word"))),
    "shared_lantern": ((("اخ", 2.4, "exact"), ("اخوان", 3.0, "exact"), ("اخوة", 3.0, "exact"), ("جار", 2.8, "exact"), ("احسان", 2.4, "exact")), (("brotherhood", 3.0, "word"), ("brother", 2.2, "plural"), ("neighbor", 2.6, "plural"))),
    "charity_hand": ((("صدقة", 3.2, "noun"), ("انفق", 3.0, "verb"), ("انفاق", 3.0, "noun"), ("مسكين", 2.6, "noun")), (("charity", 3.0, "word"), ("generous", 2.4, "word"))),
    "parents_shelter": ((("بر الوالدين", 4.4, "phrase"), ("والدين", 3.8, "noun"), ("كما ربياني صغيرا", 4.2, "phrase"), ("ارحمهما", 3.6, "exact"), ("ذرياتنا", 2.6, "exact")), (("parents", 3.4, "word"), ("mother", 2.8, "word"), ("father", 2.8, "word"))),
    "scales_horizon": ((("ميزان", 4.0, "noun"), ("موازين", 3.6, "noun"), ("قسط", 2.8, "exact")), (("scales", 3.4, "word"), ("mizan", 3.8, "word"), ("justice", 2.4, "word"))),
    "caravan_hijrah": ((("هجرة", 3.6, "noun"), ("هاجر", 3.2, "verb"), ("المهاجرين", 3.2, "exact"), ("قافلة", 3.2, "noun")), (("hijrah", 3.6, "word"), ("caravan", 3.0, "word"))),
    "open_gates": ((("ابواب الجنة", 4.0, "phrase"), ("افتح", 2.6, "exact"), ("الفاتحين", 2.6, "exact"), ("باب", 2.0, "exact")), (("open gates", 3.2, "word"), ("gates", 2.4, "word"))),
    "quiet_library": ((("علماء", 3.0, "exact"), ("علم", 2.4, "exact"), ("علما", 2.8, "exact"), ("كتاب", 2.2, "exact"), ("فقه", 2.8, "exact"), ("قلم", 2.6, "exact")), (("library", 3.2, "word"), ("scholar", 2.8, "plural"), ("knowledge", 2.4, "word"), ("wisdom", 2.2, "word"))),
    "bridge_crossing": ((("الصراط", 3.6, "exact"), ("جسر", 3.2, "noun"), ("الاخرة", 2.2, "exact")), (("sirat", 3.6, "word"), ("bridge", 2.8, "word"))),
    "parted_sea": ((("موسى", 3.4, "exact"), ("فلق", 3.2, "exact"), ("انفلق", 3.2, "exact"), ("فرعون", 3.0, "exact")), (("musa", 3.2, "word"), ("moses", 3.2, "word"), ("parted sea", 3.8, "word"))),
    "whales_depth": ((("يونس", 4.0, "exact"), ("ذو النون", 4.2, "phrase"), ("ذا النون", 4.2, "phrase"), ("الحوت", 3.6, "exact")), (("yunus", 3.8, "word"), ("jonah", 3.8, "word"), ("whale", 3.4, "word"))),
    "ark_waves": ((("نوح", 3.8, "exact"), ("سفينة", 3.4, "noun"), ("الفلك", 2.8, "exact"), ("موج", 2.6, "noun")), (("nuh", 3.4, "word"), ("noah", 3.4, "word"), ("ark", 3.4, "word"))),
    "mount_sinai": ((("طور", 3.8, "exact"), ("سيناء", 3.6, "exact")), (("sinai", 3.6, "word"),)),
    "aqsa_dome": ((("الاقصى", 4.0, "exact"), ("المسجد الاقصى", 4.4, "phrase"), ("بيت المقدس", 4.0, "phrase")), (("aqsa", 3.8, "word"), ("jerusalem", 3.2, "word"))),
    "well_zamzam": ((("زمزم", 4.2, "exact"), ("بئر", 2.4, "noun")), (("zamzam", 4.0, "word"),)),
    "night_ascension": ((("معراج", 4.0, "noun"), ("الاسراء", 3.8, "exact"), ("سدرة المنتهى", 4.0, "phrase")), (("miraj", 3.8, "word"), ("isra", 3.6, "word"), ("ascension", 3.4, "word"))),
    "cave_spiderweb": ((("غار ثور", 4.4, "phrase"), ("ثور", 2.8, "exact"), ("لا تحزن", 3.4, "phrase"), ("عنكبوت", 3.6, "noun")), (("grieve not", 3.2, "word"), ("thawr", 3.8, "word"), ("spider", 3.4, "word"))),
    "desert_blossom": ((("توبوا", 2.2, "exact"), ("بشرى", 2.4, "exact"), ("زهرة", 2.8, "noun")), (("blossom", 3.0, "word"),)),
    "pomegranate_orchard": ((("رمان", 3.8, "noun"), ("نخل", 3.0, "noun"), ("بستان", 3.0, "noun")), (("pomegranate", 3.8, "plural"), ("orchard", 3.0, "word"))),
    "snow_peaks_silence": ((("ثلج", 3.4, "noun"), ("جبال", 2.4, "noun"), ("صمت", 2.8, "noun")), (("snow", 3.2, "word"), ("silence", 2.6, "word"))),
    "compass_qiblah": ((("قبلة", 3.8, "exact"), ("رشد", 2.6, "exact"), ("اهدنا", 2.4, "exact")), (("qiblah", 3.8, "word"), ("compass", 3.2, "word"))),
    "dawn_fisherman": ((("رزق", 2.6, "noun"), ("ارزقنا", 2.4, "exact"), ("غدوا", 2.4, "exact")), (("fisherman", 3.4, "word"),)),
    "candle_darkness": ((("ظلمات", 3.0, "exact"), ("مصباح", 2.4, "noun")), (("darkness", 2.8, "word"), ("candle", 3.0, "word"))),
    "eternal_horizon": ((("خلود", 3.2, "noun"), ("خالدين", 3.2, "exact"), ("المصير", 2.8, "exact"), ("النعيم", 2.4, "exact")), (("eternal", 2.8, "word"), ("eternity", 2.8, "word"))),
    "arafat_plain": ((("عرفة", 4.0, "exact"), ("عرفات", 4.0, "exact"), ("يوم عرفة", 4.4, "phrase")), (("arafat", 3.8, "word"), ("arafah", 3.8, "word"))),
    "safa_marwa": ((("الصفا", 3.8, "exact"), ("المروة", 3.8, "exact"), ("الصفا والمروة", 4.4, "phrase")), (("safa", 3.6, "word"), ("marwa", 3.6, "word"))),
    "ramadan_hilal": ((("رمضان", 4.0, "noun"), ("شهر رمضان", 4.4, "phrase"), ("هلال", 3.4, "noun"), ("صيام", 2.8, "noun")), (("ramadan", 3.8, "word"), ("crescent", 2.8, "word"), ("fasting", 2.6, "word"))),
    "laylatul_qadr": ((("ليلة القدر", 4.6, "phrase"), ("القدر", 2.2, "exact")), (("laylatul qadr", 4.4, "word"), ("night of decree", 4.2, "word"))),
    "eid_dawn": ((("عيد", 3.8, "exact"), ("فرح", 2.6, "noun")), (("eid", 3.8, "word"),)),
    "muzdalifah_night": ((("مزدلفة", 4.2, "exact"), ("المشعر الحرام", 4.2, "phrase")), (("muzdalifah", 4.0, "word"),)),
    "hira_summit": ((("غار حراء", 4.4, "phrase"), ("حراء", 4.0, "exact"), ("اقرا", 3.0, "exact"), ("سورة العلق", 4.0, "phrase")), (("hira", 4.0, "word"), ("cave of hira", 4.4, "word"))),
    "quba_courtyard": ((("قباء", 4.2, "exact"), ("مسجد قباء", 4.4, "phrase")), (("quba", 4.0, "word"),)),
    "badr_horizon": ((("غزوة بدر", 4.4, "phrase"), ("بدر", 3.4, "exact")), (("badr", 3.6, "word"),)),
    "uhud_valley": ((("جبل احد", 4.4, "phrase"), ("غزوة احد", 4.4, "phrase"), ("احد", 1.2, "exact")), (("uhud", 3.8, "word"),)),
    "good_tree_roots": ((("شجرة طيبة", 4.4, "phrase"), ("اصلها ثابت", 4.2, "phrase"), ("فرعها", 3.4, "noun")), (("good tree", 4.0, "word"),)),
    "niche_lamp": ((("مشكاة", 4.2, "noun"), ("زجاجة", 3.2, "noun"), ("نور على نور", 4.4, "phrase")), (("mishkat", 4.2, "word"), ("niche", 3.6, "word"))),
    "barren_rock_rain": ((("صفوان", 4.0, "exact"), ("وابل", 3.4, "exact")), (("barren rock", 4.0, "word"),)),
    "seed_seven_ears": ((("سبع سنابل", 4.6, "phrase"), ("سنابل", 3.6, "noun"), ("حبة", 2.8, "noun")), (("seven ears", 4.4, "word"),)),
    "two_seas_barrier": ((("مرج البحرين", 4.6, "phrase"), ("برزخ", 3.8, "exact")), (("two seas", 4.0, "word"), ("barzakh", 3.8, "word"))),
    "mountain_humility": ((("خشوع الجبل", 4.4, "phrase"), ("خاشعا متصدعا", 4.2, "phrase"), ("الجبال", 2.0, "exact")), (("mountain humility", 4.0, "word"),)),
    "bee_meadow": ((("نحل", 4.0, "noun"), ("عسل", 3.4, "noun")), (("honeybee", 4.0, "plural"), ("bee", 3.2, "plural"))),
    "ant_valley": ((("النمل", 4.0, "exact"), ("نملة", 3.6, "noun"), ("وادي النمل", 4.4, "phrase")), (("ant valley", 4.2, "word"), ("ant", 2.8, "plural"))),
    "iron_anvil_sparks": ((("حديد", 3.8, "noun"), ("درع", 2.8, "noun")), (("iron", 3.2, "word"), ("anvil", 3.4, "word"))),
    "ship_sailing_calm": ((("الفلك", 3.4, "exact"), ("سفينة", 3.0, "noun"), ("الجوار", 3.2, "exact")), (("ship", 2.8, "plural"), ("sailing", 2.6, "word"))),
    "tawbah_rain_window": ((("توبة", 3.4, "noun"), ("استغفر", 3.2, "verb"), ("استغفار", 3.2, "noun"), ("اغفر", 2.6, "exact"), ("ذنوب", 2.4, "noun")), (("repent", 3.2, "stem"), ("forgiv", 2.8, "stem"))),
    "sadaqah_well": ((("صدقة جارية", 4.4, "phrase"), ("سقي", 3.2, "exact"), ("سقانا", 2.6, "exact"), ("صدقة", 3.0, "noun")), (("sadaqah", 3.4, "word"), ("well", 1.0, "word"))),
    "dhikr_dawn_birds": ((("اذكار", 3.2, "noun"), ("ذكر الله", 3.6, "phrase"), ("طير", 3.0, "noun")), (("dhikr", 3.0, "word"), ("birds", 2.6, "word"))),
    "orphan_shelter": ((("يتيم", 4.0, "noun"), ("ايتام", 4.0, "noun")), (("orphan", 3.8, "plural"),)),
    "humble_prostration": ((("خشوع", 3.4, "noun"), ("خاشعين", 3.4, "exact"), ("سجود", 2.8, "noun")), (("humble", 2.8, "word"), ("prostration", 3.2, "word"))),
    "forgiving_bridge": ((("عفو", 3.2, "exact"), ("فاعف", 3.0, "exact"), ("واعف", 3.0, "exact"), ("اصفح", 3.2, "exact")), (("pardon", 3.2, "stem"), ("forgiving", 2.8, "word"))),
    "hourglass_dunya": ((("والعصر", 4.0, "phrase"), ("الدنيا", 2.6, "exact"), ("خواتيم", 2.6, "exact")), (("by time", 3.8, "word"), ("fleeting", 3.2, "word"), ("dunya", 2.8, "word"))),
    "book_of_deeds": ((("الحساب", 3.2, "exact"), ("صحائف", 3.8, "noun"), ("اعمال", 2.0, "noun"), ("عملك", 2.2, "exact")), (("book of deeds", 4.0, "word"), ("accountability", 3.0, "word"))),
    "kawthar_basin": ((("كوثر", 4.4, "exact"), ("حوض", 3.4, "noun")), (("kawthar", 4.2, "word"), ("basin", 2.8, "word"))),
    "salam_meadow": ((("دار السلام", 4.2, "phrase"), ("سلام", 2.4, "exact"), ("نعيم", 2.2, "exact")), (("abode of peace", 4.0, "word"),)),
}

_SPRINT_AR_SPECS: tuple[tuple[str, str, bool], ...] = tuple(
    (_normalize_ar_simple(t), m, _normalize_ar_simple(t) in _AR_MODE_HAZARD_TERMS)
    for t, m in (
        ("اسع", "verb"),
        ("سابق", "verb"),
        ("فروا", "wf_exact"),
        ("بادر", "verb"),
        ("جاهد", "verb"),
        ("هاجر", "verb"),
        ("كرب", "noun"),
        ("بلاء", "noun"),
        ("شدة", "noun"),
    )
)
_EN_SPRINT_HAZARD_PAT = re.compile(r"\b(?:trial|trials|hardship)\b")
_EN_SPRINT_ACTION_PAT = re.compile(r"\b(?:sprint|urgent|urgency|hasten|strive|striving|hijrah|struggle|flee|race)\b")
_EN_NEGATED_PREFIX_RE = re.compile(r"\b(?:do\s+not|don't|does\s+not|did\s+not|not|never)\s+$")


# ---------------------------------------------------------------------------
# Fast inverted-index compiler (O(T) token-base lookups + 1st-word phrases).
# Replaces ~1,080 per-rule linear re.search calls per post with exact hash hits.
# ---------------------------------------------------------------------------
# Posting tuple: (target_is_scene, target_id, raw_term, weight, is_hazard, order_idx)
_Posting = tuple[bool, str, str, float, bool, int]

_AR_WORD_INDEX: dict[tuple[str, str], list[_Posting]] = {}
_AR_PHRASE_INDEX: dict[str, list[tuple[tuple[str, ...], list[_Posting]]]] = {}
_EN_WORD_INDEX: dict[tuple[str, str], list[_Posting]] = {}
_EN_PHRASE_INDEX: dict[str, list[tuple[tuple[str, ...], list[_Posting]]]] = {}
_EN_STEM_LENGTHS: set[int] = set()
_EN_STEM_MAX_LEN = 0

# Helper dicts to build phrase index cleanly without duplicating tuples.
_ar_phrase_map: dict[tuple[str, ...], list[_Posting]] = {}
_en_phrase_map: dict[tuple[str, ...], list[_Posting]] = {}


def _index_rules(
    raw_dict: dict[str, tuple[tuple[_RuleSpec, ...], tuple[_RuleSpec, ...]]],
    is_scene: bool,
) -> None:
    global _EN_STEM_MAX_LEN
    for target_id, (ar_rules, en_rules) in raw_dict.items():
        for idx, (term, weight, mode) in enumerate(ar_rules):
            norm = _normalize_ar_simple(term)
            if not norm:
                continue
            posting: _Posting = (is_scene, target_id, term, weight, norm in _AR_MODE_HAZARD_TERMS, idx)
            if " " in norm:
                parts = tuple(norm.split())
                _ar_phrase_map.setdefault(parts, []).append(posting)
            else:
                _AR_WORD_INDEX.setdefault((mode, norm), []).append(posting)
        for idx, (term, weight, mode) in enumerate(en_rules):
            low = term.lower().strip()
            if not low:
                continue
            posting = (is_scene, target_id, term, weight, low in _EN_MODE_HAZARD_TERMS, idx)
            if " " in low or "-" in low:
                parts = tuple(_EN_TOKEN_RE.findall(low))
                if len(parts) > 1:
                    _en_phrase_map.setdefault(parts, []).append(posting)
                elif parts:
                    _EN_WORD_INDEX.setdefault((mode, parts[0]), []).append(posting)
            else:
                _EN_WORD_INDEX.setdefault((mode, low), []).append(posting)
                if mode == "stem":
                    _EN_STEM_LENGTHS.add(len(low))
                    if len(low) > _EN_STEM_MAX_LEN:
                        _EN_STEM_MAX_LEN = len(low)


_index_rules(_RAW_THEME_RULES, is_scene=False)
_index_rules(_RAW_SCENE_RULES, is_scene=True)

for _parts, _postings in _ar_phrase_map.items():
    _AR_PHRASE_INDEX.setdefault(_parts[0], []).append((_parts, _postings))
for _parts, _postings in _en_phrase_map.items():
    _EN_PHRASE_INDEX.setdefault(_parts[0], []).append((_parts, _postings))

_AR_KNOWN_STEMS: frozenset[str] = frozenset(norm for _, norm in _AR_WORD_INDEX) | frozenset(
    norm for norm, _, _ in _SPRINT_AR_SPECS
)
_EN_KNOWN_WORDS: frozenset[str] = frozenset(w for m, w in _EN_WORD_INDEX if m == "word")
_EN_KNOWN_PLURALS: frozenset[str] = frozenset(w for m, w in _EN_WORD_INDEX if m == "plural")
_EN_KNOWN_STEMS: frozenset[str] = frozenset(w for m, w in _EN_WORD_INDEX if m == "stem")
_EN_STEM_LENS_TUPLE: tuple[int, ...] = tuple(sorted(_EN_STEM_LENGTHS))


_AR_PROC_STRICT_BY_C0: dict[str, tuple[str, ...]] = {}
for _p in _AR_PROC_STRICT[1:]:
    _AR_PROC_STRICT_BY_C0.setdefault(_p[0], ())
    _AR_PROC_STRICT_BY_C0[_p[0]] = (*_AR_PROC_STRICT_BY_C0[_p[0]], _p)

_AR_PROC_VERB_EXTRA: tuple[str, ...] = tuple(p for p in _AR_PROC_VERB if p not in _AR_PROC_STRICT)
_AR_PROC_VERB_BY_C0: dict[str, tuple[str, ...]] = {}
for _p in _AR_PROC_VERB_EXTRA:
    _AR_PROC_VERB_BY_C0.setdefault(_p[0], ())
    _AR_PROC_VERB_BY_C0[_p[0]] = (*_AR_PROC_VERB_BY_C0[_p[0]], _p)

_AR_ENC_NOUN_NONEMPTY: tuple[str, ...] = _AR_ENC_NOUN[1:]
_AR_ENC_VERB_NONEMPTY: tuple[str, ...] = _AR_ENC_VERB[1:]
_AR_ENC_VERB_EXTRA: tuple[str, ...] = ("تم", "وا", "تن", "ت")
_AR_ENC_NOUN_BY_LAST: dict[str, tuple[str, ...]] = {}
for _e in _AR_ENC_NOUN_NONEMPTY:
    _AR_ENC_NOUN_BY_LAST.setdefault(_e[-1], ())
    _AR_ENC_NOUN_BY_LAST[_e[-1]] = (*_AR_ENC_NOUN_BY_LAST[_e[-1]], _e)
_AR_ENC_VERB_BY_LAST: dict[str, tuple[str, ...]] = {}
for _e in _AR_ENC_VERB_NONEMPTY:
    _AR_ENC_VERB_BY_LAST.setdefault(_e[-1], ())
    _AR_ENC_VERB_BY_LAST[_e[-1]] = (*_AR_ENC_VERB_BY_LAST[_e[-1]], _e)
_AR_ENC_VERB_EXTRA_BY_LAST: dict[str, tuple[str, ...]] = {}
for _e in _AR_ENC_VERB_EXTRA:
    _AR_ENC_VERB_EXTRA_BY_LAST.setdefault(_e[-1], ())
    _AR_ENC_VERB_EXTRA_BY_LAST[_e[-1]] = (*_AR_ENC_VERB_EXTRA_BY_LAST[_e[-1]], _e)


def _extract_ar_mode_sets(
    tokens: list[str],
    phrase_set: set[str],
    wf_exact_set: set[str],
    exact_set: set[str],
    noun_set: set[str],
    verb_set: set[str],
) -> None:
    """Populate exact morphology-bounded candidate stem sets from Arabic tokens in O(T)."""
    known = _AR_KNOWN_STEMS
    ps_c0 = _AR_PROC_STRICT_BY_C0
    pv_c0 = _AR_PROC_VERB_BY_C0
    en_last = _AR_ENC_NOUN_BY_LAST
    ev_last = _AR_ENC_VERB_BY_LAST
    eve_last = _AR_ENC_VERB_EXTRA_BY_LAST
    for tok in tokens:
        phrase_set.add(tok)
        if tok in known:
            wf_exact_set.add(tok)
            exact_set.add(tok)
            noun_set.add(tok)
            verb_set.add(tok)
        tlen = len(tok)
        if tlen < 3:
            continue
        c0 = tok[0]
        if c0 == "و" or c0 == "ف":
            rest = tok[1:]
            if rest in known:
                wf_exact_set.add(rest)
        last_ch = tok[-1]
        en_cands = en_last.get(last_ch)
        eve_cands = eve_last.get(last_ch)
        ev_cands = ev_last.get(last_ch)

        # Bare stem (empty proclitic) suffix checks
        if en_cands:
            for e in en_cands:
                elen = len(e)
                if elen < tlen - 1 and tok.endswith(e):
                    base = tok[:-elen]
                    if base in known:
                        noun_set.add(base)
                        verb_set.add(base)
        if eve_cands:
            for e in eve_cands:
                elen = len(e)
                if elen < tlen - 1 and tok.endswith(e):
                    base = tok[:-elen]
                    if base in known:
                        verb_set.add(base)

        # Strict proclitics matching first char
        sc_prefs = ps_c0.get(c0)
        if sc_prefs:
            for p in sc_prefs:
                plen = len(p)
                if plen >= tlen - 1 or not tok.startswith(p):
                    continue
                stem = tok[plen:]
                if stem in known:
                    exact_set.add(stem)
                    noun_set.add(stem)
                    verb_set.add(stem)
                slen = len(stem)
                if slen < 3:
                    continue
                if en_cands:
                    for e in en_cands:
                        elen = len(e)
                        if elen < slen - 1 and stem.endswith(e):
                            base = stem[:-elen]
                            if base in known:
                                noun_set.add(base)
                                verb_set.add(base)
                if eve_cands:
                    for e in eve_cands:
                        elen = len(e)
                        if elen < slen - 1 and stem.endswith(e):
                            base = stem[:-elen]
                            if base in known:
                                verb_set.add(base)

        # Verb-only extra proclitics matching first char
        vc_prefs = pv_c0.get(c0)
        if vc_prefs:
            for p in vc_prefs:
                plen = len(p)
                if plen >= tlen - 1 or not tok.startswith(p):
                    continue
                stem = tok[plen:]
                if stem in known:
                    verb_set.add(stem)
                slen = len(stem)
                if slen < 3 or not ev_cands:
                    continue
                for e in ev_cands:
                    elen = len(e)
                    if elen < slen - 1 and stem.endswith(e):
                        base = stem[:-elen]
                        if base in known:
                            verb_set.add(base)


def _strip_hadith_preamble_ar(norm_ar: str) -> str:
    """Strip a leading hadith narration attribution prefix (e.g. 'قال النبي' / 'عن ... عن النبي قال')."""
    if not norm_ar or not norm_ar.startswith(("عن ", "قال ", "قالت ", "سمعت ", "ان ")):
        return norm_ar
    stripped = _AR_HADITH_PREAMBLE_RE.sub("", norm_ar, count=1).strip()
    return stripped if stripped else norm_ar


def _strip_hadith_preamble_en(clean_en: str) -> str:
    """Strip a leading English hadith narration attribution prefix ('The Prophet said', etc.)."""
    if not clean_en or not clean_en.startswith(("narrated ", "the prophet ", "the messenger ", "allah's messenger ", "i heard ")):
        return clean_en
    stripped = _EN_HADITH_PREAMBLE_RE.sub("", clean_en, count=1).strip()
    return stripped if stripped else clean_en


def _extract_en_mode_sets(
    tokens: list[str],
    word_set: set[str],
    plural_set: set[str],
    stem_set: set[str],
) -> None:
    """Populate exact English candidate word/plural/stem sets from tokens in O(T)."""
    kw = _EN_KNOWN_WORDS
    kp = _EN_KNOWN_PLURALS
    ks = _EN_KNOWN_STEMS
    slens = _EN_STEM_LENS_TUPLE
    for tok in tokens:
        if tok in kw:
            word_set.add(tok)
        if tok in kp:
            plural_set.add(tok)
        elif tok.endswith("es") and len(tok) > 3 and tok[:-2] in kp:
            plural_set.add(tok[:-2])
        elif tok.endswith("s") and len(tok) > 2 and tok[:-1] in kp:
            plural_set.add(tok[:-1])
        tlen = len(tok)
        if tlen >= 6:
            for sl in slens:
                if tlen >= sl and tlen - sl <= 5:
                    pref = tok[:sl]
                    if pref in ks:
                        stem_set.add(pref)


def _has_non_refuge_ar_hit(mode: str, norm: str, ar_clauses: list[tuple[str, bool]]) -> bool:
    """Check whether a hazard term appears in any non-refuge Arabic clause."""
    for cl, is_ref in ar_clauses:
        if is_ref:
            continue
        toks = cl.split()
        if mode == "phrase":
            if " " in norm:
                parts = tuple(norm.split())
                n = len(parts)
                for i in range(len(toks) - n + 1):
                    if tuple(toks[i : i + n]) == parts:
                        return True
            elif norm in toks:
                return True
        else:
            p_set: set[str] = set()
            wf_set: set[str] = set()
            e_set: set[str] = set()
            n_set: set[str] = set()
            v_set: set[str] = set()
            _extract_ar_mode_sets(toks, p_set, wf_set, e_set, n_set, v_set)
            bucket = {
                "wf_exact": wf_set,
                "exact": e_set,
                "noun": n_set,
                "verb": v_set,
            }[mode]
            if norm in bucket:
                return True
    return False


def _has_non_refuge_en_hit(mode: str, low: str, en_clauses: list[tuple[str, bool]]) -> bool:
    """Check whether a hazard term appears in any non-refuge English clause."""
    for cl, is_ref in en_clauses:
        if is_ref:
            continue
        toks = _EN_TOKEN_RE.findall(cl)
        if mode == "word" and " " not in low:
            if low in toks:
                return True
        elif mode == "plural":
            for tok in toks:
                if tok == low or tok == low + "s" or tok == low + "es":
                    return True
        elif mode == "stem":
            llen = len(low)
            for tok in toks:
                if tok.startswith(low) and len(tok) - llen <= 5:
                    return True
        else:
            if low in cl:
                return True
    return False


def _resolve_pace_fast(
    pace_override: str,
    ar_mode_sets: tuple[set[str], set[str], set[str], set[str], set[str]],
    ar_clauses: list[tuple[str, bool]],
    en_clean: str,
    en_clauses: list[tuple[str, bool]],
) -> Literal["walk", "sprint"]:
    norm = (pace_override or "auto").strip().lower()
    if norm == "sprint":
        return "sprint"
    if norm == "walk":
        return "walk"

    for m in _EN_SPRINT_ACTION_PAT.finditer(en_clean):
        prefix = en_clean[max(0, m.start() - 16) : m.start()]
        if _EN_NEGATED_PREFIX_RE.search(prefix):
            continue
        return "sprint"

    if _EN_SPRINT_HAZARD_PAT.search(en_clean):
        if any((not is_ref) and _EN_SPRINT_HAZARD_PAT.search(cl) for cl, is_ref in en_clauses):
            return "sprint"

    p_set, wf_set, e_set, n_set, v_set = ar_mode_sets
    buckets = {"phrase": p_set, "wf_exact": wf_set, "exact": e_set, "noun": n_set, "verb": v_set}
    for term_norm, mode, is_hazard in _SPRINT_AR_SPECS:
        if term_norm not in buckets[mode]:
            continue
        if is_hazard and ar_clauses:
            if not _has_non_refuge_ar_hit(mode, term_norm, ar_clauses):
                continue
        return "sprint"
    return "walk"


def _scene_count_for_duration(total_duration: float) -> int:
    """Scale panoramic scene count naturally to match recitation length (2-6 scenes)."""
    dur = max(4.0, float(total_duration))
    if dur < 13.0:
        return 2
    if dur < 21.0:
        return 3
    if dur < 31.0:
        return 4
    if dur < 42.0:
        return 5
    return 6


def _pick_scenes_from_arc(
    arc: tuple[str, ...],
    count: int,
    *,
    required_scene: str | None = None,
    scene_scores: dict[str, float] | None = None,
    theme_name: str = "",
    disallow_crucible: bool = False,
) -> tuple[str, ...]:
    """Select ``count`` ordered scenes from an arc, promoting high-affinity keyword matches.

    Preserves opening and resolution emotional framing while swapping unmatched middle
    slots with exact keyword-matched scenes (including strong cross-theme matches like
    ``mountain_cave`` for Surah Al-Kahf or ``parents_shelter`` for Birr al-Walidayn).
    """
    k = max(2, min(len(arc), int(count)))
    scores = scene_scores or {}

    if not scores and k == len(arc):
        return arc

    # Build base ordered selection preserving opening (0), required_scene, and closing (-1).
    if k == 2:
        first = arc[0]
        second = (
            required_scene
            if (required_scene and required_scene in arc and required_scene != first)
            else arc[-1]
        )
        selected = [first, second]
    else:
        indices: list[int] = [0]
        if required_scene and required_scene in arc:
            req_idx = arc.index(required_scene)
            if req_idx not in (0, len(arc) - 1):
                indices.append(req_idx)
        indices.append(len(arc) - 1)
        for candidate_idx in range(1, len(arc) - 1):
            if len(indices) >= k:
                break
            if candidate_idx not in indices:
                indices.append(candidate_idx)
        selected = [arc[i] for i in sorted(indices[:k])]

    if not scores:
        return tuple(selected)

    # Identify matched scenes not yet in `selected`, sorted by affinity strength.
    # For mercy_paradise (or protective refuge fallback), strictly never inject `crucible`.
    arc_set = set(arc)
    disallowed = {"crucible"} if (theme_name == "mercy_paradise" or disallow_crucible) else set()
    candidates = [
        (sid, sc)
        for sid, sc in scores.items()
        if sid not in selected
        and sid not in disallowed
        and sid in SCENE_SPECS
        and (sc >= 1.8 if sid in arc_set else sc >= 2.6)
    ]
    candidates.sort(key=lambda pair: (pair[1], 1 if pair[0] in arc_set else 0), reverse=True)
    if not candidates:
        return tuple(selected)

    # Replace lowest-scoring interior slots (never replacing required_scene, opening, or closing
    # unless k == 2 where we leave slot 0/1 carefully guarded).
    protected: set[str] = set()
    if required_scene:
        protected.add(required_scene)
    if k >= 3:
        protected.add(selected[0])
        protected.add(selected[-1])
        replaceable_positions = list(range(1, k - 1))
    else:
        # On 2-scene reels, allow promoting only the single strongest matched scene into slot 0.
        replaceable_positions = [0] if selected[0] not in protected else []

    max_swaps = min(len(replaceable_positions), 2 if k <= 4 else 3)
    # Sort replaceable slots by current score ascending so unmatched fillers are replaced first.
    replaceable_positions.sort(key=lambda pos: scores.get(selected[pos], 0.0))

    swaps = 0
    for cand_sid, cand_score in candidates:
        if swaps >= max_swaps or not replaceable_positions:
            break
        target_pos = replaceable_positions[0]
        if scores.get(selected[target_pos], 0.0) >= cand_score:
            continue
        selected[target_pos] = cand_sid
        replaceable_positions.pop(0)
        swaps += 1

    return tuple(selected)


def _compute_topic_boosts(content_type: str, topic_tag: str) -> dict[str, float]:
    """Compute gentle curated-metadata boosts for theme disambiguation & fallback."""
    boosts: dict[str, float] = {}
    raw_tokens = f"{topic_tag} {content_type}".lower().replace("-", "_").split()
    seen: set[str] = set()
    for tok in raw_tokens:
        if tok in seen:
            continue
        seen.add(tok)
        for theme_name, val in _TOPIC_TAG_BOOSTS.get(tok, ()):
            # Topic tag is primary signal; content_type is a lighter nudge.
            mult = 1.0 if tok == (topic_tag or "").lower().replace("-", "_").strip() else 0.65
            boosts[theme_name] = boosts.get(theme_name, 0.0) + val * mult
    return boosts


def direct_reel_scenes(
    arabic_text: str,
    english_text: str,
    *,
    content_type: str = "dua",
    topic_tag: str = "",
    total_duration: float = 40.0,
    pace_override: str = "auto",
) -> ScenePlan:
    """Select panoramic scenes, order, count (2-6), and pace locally with zero API calls."""
    ar_stripped, ar_expanded, ar_clauses = _prepare_arabic_forms(arabic_text)
    en_clean, en_clauses = _prepare_english_forms(english_text)

    # Strip leading hadith narration attribution preambles ("قال النبي", "The Prophet said")
    # so hadiths route by their actual teaching while Seerah biographies stay unaffected.
    ar_stripped_body = _strip_hadith_preamble_ar(ar_stripped)
    ar_expanded_body = _strip_hadith_preamble_ar(ar_expanded) if ar_expanded != ar_stripped else ar_stripped_body
    en_clean_body = _strip_hadith_preamble_en(en_clean)

    ar_tokens = [t.strip("،؛؟.,!?;:") for t in ar_stripped_body.split()]
    ar_tokens = [t for t in ar_tokens if t]
    ar_exp_tokens = [t.strip("،؛؟.,!?;:") for t in ar_expanded_body.split()] if ar_expanded_body != ar_stripped_body else ar_tokens
    if ar_exp_tokens is not ar_tokens:
        ar_exp_tokens = [t for t in ar_exp_tokens if t]
    en_tokens = _EN_TOKEN_RE.findall(en_clean_body)

    ar_phrase_set: set[str] = set()
    ar_wf_set: set[str] = set()
    ar_exact_set: set[str] = set()
    ar_noun_set: set[str] = set()
    ar_verb_set: set[str] = set()
    _extract_ar_mode_sets(ar_tokens, ar_phrase_set, ar_wf_set, ar_exact_set, ar_noun_set, ar_verb_set)
    if ar_exp_tokens is not ar_tokens:
        ar_tok_set = set(ar_tokens)
        diff_tokens = [t for t in ar_exp_tokens if t not in ar_tok_set]
        if diff_tokens:
            _extract_ar_mode_sets(diff_tokens, ar_phrase_set, ar_wf_set, ar_exact_set, ar_noun_set, ar_verb_set)

    pace = _resolve_pace_fast(
        pace_override,
        (ar_phrase_set, ar_wf_set, ar_exact_set, ar_noun_set, ar_verb_set),
        ar_clauses,
        en_clean,
        en_clauses,
    )
    target_count = _scene_count_for_duration(total_duration)
    topic_boosts = _compute_topic_boosts(content_type, topic_tag)

    theme_ar_scores: dict[str, float] = {}
    theme_en_scores: dict[str, float] = {}
    theme_ar_hits: dict[str, list[tuple[int, str]]] = {}
    theme_en_hits: dict[str, list[tuple[int, str]]] = {}
    scene_ar_scores: dict[str, float] = {}
    scene_en_scores: dict[str, float] = {}

    hazard_cache_ar: dict[tuple[str, str], bool] = {}
    hazard_cache_en: dict[tuple[str, str], bool] = {}

    def _apply_ar_postings(postings: list[_Posting], mode: str, norm: str) -> None:
        for is_scene, target_id, raw_term, weight, is_hazard, order_idx in postings:
            eff_weight = weight
            if is_hazard and ar_clauses:
                ck = (mode, norm)
                non_ref = hazard_cache_ar.get(ck)
                if non_ref is None:
                    non_ref = _has_non_refuge_ar_hit(mode, norm, ar_clauses)
                    hazard_cache_ar[ck] = non_ref
                if not non_ref:
                    eff_weight = weight * 0.15
            if is_scene:
                scene_ar_scores[target_id] = scene_ar_scores.get(target_id, 0.0) + eff_weight
            else:
                theme_ar_scores[target_id] = theme_ar_scores.get(target_id, 0.0) + eff_weight
                if eff_weight >= weight * 0.5:
                    theme_ar_hits.setdefault(target_id, []).append((order_idx, raw_term))

    def _apply_en_postings(postings: list[_Posting], mode: str, low: str) -> None:
        for is_scene, target_id, raw_term, weight, is_hazard, order_idx in postings:
            eff_weight = weight
            if is_hazard and en_clauses:
                ck = (mode, low)
                non_ref = hazard_cache_en.get(ck)
                if non_ref is None:
                    non_ref = _has_non_refuge_en_hit(mode, low, en_clauses)
                    hazard_cache_en[ck] = non_ref
                if not non_ref:
                    eff_weight = weight * 0.15
            if is_scene:
                scene_en_scores[target_id] = scene_en_scores.get(target_id, 0.0) + eff_weight
            else:
                theme_en_scores[target_id] = theme_en_scores.get(target_id, 0.0) + eff_weight
                if eff_weight >= weight * 0.5:
                    theme_en_hits.setdefault(target_id, []).append((order_idx, raw_term))

    # Single-word Arabic inverted-index hits
    wi_ar = _AR_WORD_INDEX
    for mode, bucket in (
        ("phrase", ar_phrase_set),
        ("wf_exact", ar_wf_set),
        ("exact", ar_exact_set),
        ("noun", ar_noun_set),
        ("verb", ar_verb_set),
    ):
        for norm in bucket:
            postings = wi_ar.get((mode, norm))
            if postings:
                _apply_ar_postings(postings, mode, norm)

    # Multi-word Arabic phrases (1st-word index, supports overlaps)
    matched_ar_phrases: set[tuple[str, ...]] = set()
    pi_ar = _AR_PHRASE_INDEX
    tok_lists = (ar_tokens,) if ar_exp_tokens is ar_tokens else (ar_tokens, ar_exp_tokens)
    for tlist in tok_lists:
        n_toks = len(tlist)
        for i, tok in enumerate(tlist):
            cands = pi_ar.get(tok)
            if not cands:
                continue
            for parts, postings in cands:
                if parts in matched_ar_phrases:
                    continue
                plen = len(parts)
                if i + plen <= n_toks and tuple(tlist[i : i + plen]) == parts:
                    matched_ar_phrases.add(parts)
                    _apply_ar_postings(postings, "phrase", " ".join(parts))

    # Single-word English inverted-index hits
    en_word_set: set[str] = set()
    en_plural_set: set[str] = set()
    en_stem_set: set[str] = set()
    _extract_en_mode_sets(en_tokens, en_word_set, en_plural_set, en_stem_set)
    wi_en = _EN_WORD_INDEX
    for mode, bucket in (
        ("word", en_word_set),
        ("plural", en_plural_set),
        ("stem", en_stem_set),
    ):
        for low in bucket:
            postings = wi_en.get((mode, low))
            if postings:
                _apply_en_postings(postings, mode, low)

    # Multi-word English phrases (1st-word index, supports overlaps)
    matched_en_phrases: set[tuple[str, ...]] = set()
    pi_en = _EN_PHRASE_INDEX
    n_en = len(en_tokens)
    for i, tok in enumerate(en_tokens):
        cands = pi_en.get(tok)
        if not cands:
            continue
        for parts, postings in cands:
            if parts in matched_en_phrases:
                continue
            plen = len(parts)
            if i + plen <= n_en and tuple(en_tokens[i : i + plen]) == parts:
                matched_en_phrases.add(parts)
                _apply_en_postings(postings, "word", " ".join(parts))

    # Combine theme scores (Arabic 1.0x + English 0.65x + metadata boost) in deterministic order
    best_theme: str | None = None
    best_score = 0.0
    best_hits: list[str] = []
    for theme_name in _RAW_THEME_RULES:
        ar_score = theme_ar_scores.get(theme_name, 0.0)
        en_score = theme_en_scores.get(theme_name, 0.0)
        boost = topic_boosts.get(theme_name, 0.0)
        if ar_score == 0.0 and en_score == 0.0 and boost == 0.0:
            continue
        total_score = ar_score + (en_score * 0.65) + boost
        ar_h = theme_ar_hits.get(theme_name)
        en_h = theme_en_hits.get(theme_name)
        if total_score > best_score and (ar_h or en_h or boost >= 1.4):
            best_score = total_score
            best_theme = theme_name
            ordered_ar = [t for _, t in sorted(ar_h)] if ar_h else []
            ordered_en = [t for _, t in sorted(en_h)] if en_h else []
            best_hits = [*ordered_ar, *ordered_en]

    # Combine scene scores across all 82 modular worlds
    scene_scores: dict[str, float] = {}
    if scene_ar_scores or scene_en_scores:
        for sid in scene_ar_scores.keys() | scene_en_scores.keys():
            sc = scene_ar_scores.get(sid, 0.0) + (scene_en_scores.get(sid, 0.0) * 0.65)
            if sc > 0.0:
                scene_scores[sid] = sc

    if best_theme is None or best_score < 1.0:
        has_refuge = any(is_ref for _, is_ref in ar_clauses) or any(is_ref for _, is_ref in en_clauses)
        if has_refuge:
            fallback_arc = tuple(s for s in CLASSIC_SCENE_ORDER if s != "crucible") + ("salam_meadow",)
        else:
            fallback_arc = CLASSIC_SCENE_ORDER
        scene_ids = _pick_scenes_from_arc(
            fallback_arc,
            target_count,
            scene_scores=scene_scores,
            theme_name="classic_journey",
            disallow_crucible=has_refuge,
        )
        return ScenePlan(
            theme_name="classic_journey",
            scene_ids=scene_ids,
            pace=pace,
            matched_keywords=(),
        )

    variants = _THEME_ARCS[best_theme]
    # Keep battle scenes (badr_horizon / uhud_valley) out of generic seerah_prophetic
    # personal adhkar/duas unless Badr or Uhud actually matched in the post.
    if (
        best_theme == "seerah_prophetic"
        and scene_scores.get("badr_horizon", 0.0) <= 0.0
        and scene_scores.get("uhud_valley", 0.0) <= 0.0
    ):
        chosen_arc = variants[1]
    else:
        seed_val = zlib.crc32((arabic_text or english_text or best_theme).encode("utf-8"))
        default_idx = seed_val % len(variants)
        chosen_arc = max(
            enumerate(variants),
            key=lambda item: (
                round(sum(scene_scores.get(sid, 0.0) for sid in item[1]), 4),
                1 if item[0] == default_idx else 0,
            ),
        )[1]

    required = "crucible" if best_theme == "trials_patience" else None
    scene_ids = _pick_scenes_from_arc(
        chosen_arc,
        target_count,
        required_scene=required,
        scene_scores=scene_scores,
        theme_name=best_theme,
    )
    return ScenePlan(
        theme_name=best_theme,
        scene_ids=scene_ids,
        pace=pace,
        matched_keywords=tuple(best_hits[:6]),
    )
