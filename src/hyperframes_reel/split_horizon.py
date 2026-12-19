"""Redesigned Split-Horizon 9:16 HyperFrames reel renderer.

Features:
- Rich multi-layer nocturnal-to-Fajr procedural Canvas 2D sky & audio-reactive horizon glow
- Deep parallax constellation starfield, Milky Way nebula band, bokeh motes, and mountain ridges
- 6 enclosed, intricately detailed animated beats with articulated walking/gesture choreography
- 5 natural, scene-motivated atmospheric transitions (light leaks, mist curtains, ember wash, horizon surges)
- Clean unobstructed bilingual Tajawal/Inter karaoke captions below the horizon line with golden word-sync
- Full procedural halal SFX cue integration synced to transitions, footsteps, hearth, and canopy breeze
"""

from __future__ import annotations

import html
import json
import logging
import math
import random
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Sequence

logger = logging.getLogger(__name__)

from src.hyperframes_reel.beats_early import (
    build_beat_1_markup_and_tweens,
    build_beat_2_markup_and_tweens,
    build_beat_3_markup_and_tweens,
)
from src.hyperframes_reel.beats_extra import (
    build_beat_7_markup_and_tweens,
    build_beat_8_markup_and_tweens,
    build_beat_9_markup_and_tweens,
    build_beat_10_markup_and_tweens,
    build_beat_11_markup_and_tweens,
    build_beat_12_markup_and_tweens,
)
from src.hyperframes_reel.beats_human import (
    build_beat_30_markup_and_tweens,
    build_beat_31_markup_and_tweens,
    build_beat_32_markup_and_tweens,
    build_beat_33_markup_and_tweens,
    build_beat_34_markup_and_tweens,
    build_beat_35_markup_and_tweens,
    build_beat_36_markup_and_tweens,
    build_beat_37_markup_and_tweens,
)
from src.hyperframes_reel.beats_late import (
    build_beat_4_markup_and_tweens,
    build_beat_5_markup_and_tweens,
    build_beat_6_markup_and_tweens,
)
from src.hyperframes_reel.beats_nature import (
    build_beat_13_markup_and_tweens,
    build_beat_14_markup_and_tweens,
    build_beat_15_markup_and_tweens,
    build_beat_16_markup_and_tweens,
    build_beat_17_markup_and_tweens,
    build_beat_18_markup_and_tweens,
    build_beat_19_markup_and_tweens,
    build_beat_20_markup_and_tweens,
    build_beat_21_markup_and_tweens,
)
from src.hyperframes_reel.beats_worship import (
    build_beat_22_markup_and_tweens,
    build_beat_23_markup_and_tweens,
    build_beat_24_markup_and_tweens,
    build_beat_25_markup_and_tweens,
    build_beat_26_markup_and_tweens,
    build_beat_27_markup_and_tweens,
    build_beat_28_markup_and_tweens,
    build_beat_29_markup_and_tweens,
)
from src.hyperframes_reel.beats_sacred_stories import (
    build_beat_38_markup_and_tweens,
    build_beat_39_markup_and_tweens,
    build_beat_40_markup_and_tweens,
    build_beat_41_markup_and_tweens,
    build_beat_42_markup_and_tweens,
    build_beat_43_markup_and_tweens,
    build_beat_44_markup_and_tweens,
    build_beat_45_markup_and_tweens,
)
from src.hyperframes_reel.beats_reflections import (
    build_beat_46_markup_and_tweens,
    build_beat_47_markup_and_tweens,
    build_beat_48_markup_and_tweens,
    build_beat_49_markup_and_tweens,
    build_beat_50_markup_and_tweens,
    build_beat_51_markup_and_tweens,
    build_beat_52_markup_and_tweens,
)
from src.hyperframes_reel.beats_sacred_places import (
    build_beat_53_markup_and_tweens,
    build_beat_54_markup_and_tweens,
    build_beat_55_markup_and_tweens,
    build_beat_56_markup_and_tweens,
    build_beat_57_markup_and_tweens,
    build_beat_58_markup_and_tweens,
    build_beat_59_markup_and_tweens,
    build_beat_60_markup_and_tweens,
    build_beat_61_markup_and_tweens,
    build_beat_62_markup_and_tweens,
)
from src.hyperframes_reel.beats_quran_parables import (
    build_beat_63_markup_and_tweens,
    build_beat_64_markup_and_tweens,
    build_beat_65_markup_and_tweens,
    build_beat_66_markup_and_tweens,
    build_beat_67_markup_and_tweens,
    build_beat_68_markup_and_tweens,
    build_beat_69_markup_and_tweens,
    build_beat_70_markup_and_tweens,
    build_beat_71_markup_and_tweens,
    build_beat_72_markup_and_tweens,
)
from src.hyperframes_reel.beats_heart_virtues import (
    build_beat_73_markup_and_tweens,
    build_beat_74_markup_and_tweens,
    build_beat_75_markup_and_tweens,
    build_beat_76_markup_and_tweens,
    build_beat_77_markup_and_tweens,
    build_beat_78_markup_and_tweens,
    build_beat_79_markup_and_tweens,
    build_beat_80_markup_and_tweens,
    build_beat_81_markup_and_tweens,
    build_beat_82_markup_and_tweens,
)
from src.hyperframes_reel.director import CLASSIC_SCENE_ORDER, SCENE_SPECS, ScenePlan
from src.hyperframes_reel.highlights import (
    elongate_andalusi_phrase,
    elongate_andalusi_word,
    highlight_keywords_en,
)
from src.hyperframes_reel.transitions import (
    build_transition_tweens,
    compute_beat_windows,
)
from src.sources.audio_mastering import compute_word_sync_timings

if TYPE_CHECKING:
    from src.hyperframes_reel.sfx import SfxCue

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?؟؛])\s+")
_CLAUSE_SPLIT_RE = re.compile(r"(?<=[،,;])\s+")
_ALL_BREAK_SPLIT_RE = re.compile(r"(?<=[.!?؟؛،,;])\s+")
_WORD_SPAN_RE = re.compile(r'(<span [^>]*class="sh-word"[^>]*>)([^<]+)(</span>)')

_SPRINT_KEYWORDS_EN: tuple[str, ...] = (
    "sprint",
    "urgent",
    "urgency",
    "hasten",
    "strive",
    "striving",
    "hijrah",
    "trial",
    "trials",
    "hardship",
    "struggle",
    "flee",
    "race",
)
_SPRINT_KEYWORDS_AR: tuple[str, ...] = (
    "اسع",
    "سابق",
    "فروا",
    "بادر",
    "جاهد",
    "هاجر",
    "كرب",
    "بلاء",
    "شدة",
)


@dataclass(frozen=True)
class WordTiming:
    """Voice-synced timing window for a single Arabic word inside a caption chunk."""

    span_id: str
    word: str
    start: float
    end: float


@dataclass(frozen=True)
class CaptionChunk:
    """A timed bilingual caption chunk positioned cleanly below the horizon divider."""

    index: int
    start: float
    duration: float
    arabic_html: str
    english_html: str
    word_timings: tuple[WordTiming, ...] = ()


def compute_voiceover_start(total_duration: float, voiceover_duration: float | None) -> float:
    """Return immediate 0.30s voiceover start when it fits inside total_duration."""
    if not voiceover_duration or voiceover_duration <= 0:
        return 0.0
    vo_dur = min(total_duration, round(voiceover_duration, 2))
    return 0.3 if round(vo_dur + 0.3, 2) <= round(total_duration, 2) else 0.0


def resolve_split_horizon_pace(
    pace: str = "auto",
    *,
    content_type: str = "",
    topic_tag: str = "",
    arabic_text: str = "",
    english_text: str = "",
) -> str:
    """Resolve character locomotion pace ('walk' vs 'sprint') from explicit mode or content context."""
    normalized = (pace or "auto").strip().lower()
    if normalized in {"walk", "sprint"}:
        return normalized

    haystack_en = f"{content_type} {topic_tag} {english_text}".lower()
    if any(kw in haystack_en for kw in _SPRINT_KEYWORDS_EN):
        return "sprint"

    ar_clean = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", arabic_text or "")
    if any(kw in ar_clean for kw in _SPRINT_KEYWORDS_AR):
        return "sprint"
    return "walk"


def _split_segments(text: str, pattern: re.Pattern[str]) -> list[str]:
    cleaned = " ".join((text or "").split())
    if not cleaned:
        return []
    return [seg.strip() for seg in pattern.split(cleaned) if seg.strip()]


def _pair_bilingual_clauses(arabic_text: str, english_text: str) -> list[tuple[str, str]]:
    """Pair Arabic and English text by matching sentences and clauses before word chunking."""
    ar_clean = " ".join((arabic_text or "").split())
    en_clean = " ".join((english_text or "").split())
    if not ar_clean:
        return []
    if not en_clean:
        return [(ar_clean, "")]

    ar_sents = _split_segments(ar_clean, _SENTENCE_SPLIT_RE)
    en_sents = _split_segments(en_clean, _SENTENCE_SPLIT_RE)
    if len(ar_sents) == len(en_sents) and len(ar_sents) > 1:
        paired: list[tuple[str, str]] = []
        for ar_s, en_s in zip(ar_sents, en_sents):
            ar_clauses = _split_segments(ar_s, _CLAUSE_SPLIT_RE)
            en_clauses = _split_segments(en_s, _CLAUSE_SPLIT_RE)
            if len(ar_clauses) == len(en_clauses) and len(ar_clauses) > 1:
                paired.extend(zip(ar_clauses, en_clauses))
            else:
                paired.append((ar_s, en_s))
        return paired

    ar_all = _split_segments(ar_clean, _ALL_BREAK_SPLIT_RE)
    en_all = _split_segments(en_clean, _ALL_BREAK_SPLIT_RE)
    if len(ar_all) == len(en_all) and len(ar_all) > 1:
        return list(zip(ar_all, en_all))

    if len(ar_sents) > 1 and len(en_sents) > 1:
        k = min(len(ar_sents), len(en_sents))
        paired_buckets: list[tuple[str, str]] = []
        for idx in range(k):
            a0 = int(round(idx * len(ar_sents) / k))
            a1 = len(ar_sents) if idx == k - 1 else int(round((idx + 1) * len(ar_sents) / k))
            e0 = int(round(idx * len(en_sents) / k))
            e1 = len(en_sents) if idx == k - 1 else int(round((idx + 1) * len(en_sents) / k))
            paired_buckets.append((" ".join(ar_sents[a0:a1]), " ".join(en_sents[e0:e1])))
        return paired_buckets

    return [(ar_clean, en_clean)]


def _split_balanced_ar_words(words: list[str], words_per_chunk: int) -> list[list[str]]:
    """Group Arabic words into balanced 3-4 word chunks without tiny trailing orphans."""
    if not words:
        return []
    step = max(1, words_per_chunk)
    n_chunks = max(1, math.ceil(len(words) / step))
    base, rem = divmod(len(words), n_chunks)
    groups: list[list[str]] = []
    cursor = 0
    for idx in range(n_chunks):
        size = base + (1 if idx < rem else 0)
        groups.append(words[cursor : cursor + size])
        cursor += size
    return groups


def _render_word_spans_html(chunk_idx: int, words: Sequence[str]) -> str:
    return " ".join(
        f'<span id="sh-w-{chunk_idx}-{word_idx}" class="sh-word">{html.escape(word)}</span>'
        for word_idx, word in enumerate(words)
    )


def chunk_bilingual_captions(
    arabic_text: str,
    english_text: str,
    total_duration: float,
    words_per_chunk: int = 4,
    *,
    speech_bounds: Sequence[tuple[float, float]] | None = None,
    word_timestamps: Sequence[tuple[str, float, float]] | None = None,
    voiceover_start: float = 0.0,
) -> list[CaptionChunk]:
    """Split Arabic (3-4 words/chunk) and English aligned clause-by-clause with voice-synced word timings."""
    paired_units = _pair_bilingual_clauses(arabic_text, english_text)
    if not paired_units:
        return []

    subchunks: list[tuple[list[str], str]] = []
    flat_words: list[str] = []
    for ar_unit, en_unit in paired_units:
        ar_words = ar_unit.split()
        en_words = en_unit.split()
        if not ar_words:
            continue
        ar_groups = _split_balanced_ar_words(ar_words, words_per_chunk)
        m = len(ar_groups)
        for j, ar_group in enumerate(ar_groups):
            en_start = int(round(j * len(en_words) / m)) if en_words else 0
            en_end = len(en_words) if j == m - 1 else int(round((j + 1) * len(en_words) / m))
            en_slice = " ".join(en_words[en_start:en_end]) if en_words else ""
            subchunks.append((ar_group, en_slice))
            flat_words.extend(ar_group)

    if not subchunks:
        return []

    n = len(subchunks)
    total = round(max(1.0, float(total_duration)), 2)

    if word_timestamps and len(word_timestamps) == len(flat_words):
        word_sync = [
            (
                w,
                round(max(0.0, min(total - 0.05, float(ws) + voiceover_start)), 4),
                round(max(0.05, min(total, float(we) + voiceover_start)), 4),
            )
            for w, ws, we in word_timestamps
        ]
    else:
        if word_timestamps:
            logger.warning(
                "Dropping Whisper word timestamps due to length mismatch (got %d, expected %d); "
                "falling back to proportional timing",
                len(word_timestamps),
                len(flat_words),
            )
        shifted_bounds: list[tuple[float, float]] | None = None
        if speech_bounds:
            clipped: list[tuple[float, float]] = []
            for s, e in speech_bounds:
                s_abs = round(max(0.0, min(total, float(s) + voiceover_start)), 4)
                e_abs = round(max(0.0, min(total, float(e) + voiceover_start)), 4)
                if e_abs - s_abs > 0.02:
                    clipped.append((s_abs, e_abs))
            if clipped:
                shifted_bounds = clipped

        word_sync = compute_word_sync_timings(
            flat_words,
            shifted_bounds,
            total_duration=total,
        )

    chunks: list[CaptionChunk] = []
    word_cursor = 0
    chunk_word_spans: list[list[tuple[str, float, float]]] = []
    for idx, (ar_group, _) in enumerate(subchunks):
        count = len(ar_group)
        slice_sync = word_sync[word_cursor : word_cursor + count]
        word_cursor += count
        spans = [
            (f"sh-w-{idx}-{j}", round(ws, 2), round(max(ws + 0.05, we), 2))
            for j, (_, ws, we) in enumerate(slice_sync)
        ]
        chunk_word_spans.append(spans)

    prev_end = 0.0
    for idx, ((ar_group, en_slice), spans) in enumerate(zip(subchunks, chunk_word_spans)):
        start = 0.0 if idx == 0 else prev_end
        if idx == n - 1:
            end = total
        else:
            cur_last_end = spans[-1][2] if spans else total * (idx + 1) / n
            next_first_start = chunk_word_spans[idx + 1][0][1] if chunk_word_spans[idx + 1] else cur_last_end
            if word_timestamps is not None:
                boundary = round(max(cur_last_end, next_first_start - 0.04), 2)
            else:
                boundary = round((cur_last_end + next_first_start) * 0.5, 2)
            min_end = round(start + 0.1, 2)
            max_end = round(total - (n - 1 - idx) * 0.1, 2)
            end = round(max(min_end, min(max_end, boundary)), 2)
        dur = round(max(0.05, end - start), 2)
        prev_end = round(start + dur, 2)

        clamped_timings = tuple(
            WordTiming(
                span_id=sid,
                word=w,
                start=round(max(start, min(end - 0.06, ws)), 2),
                end=round(max(start + 0.05, min(end, we)), 2),
            )
            for (sid, ws, we), w in zip(spans, ar_group)
        )

        chunks.append(
            CaptionChunk(
                index=idx,
                start=start,
                duration=dur,
                arabic_html=_render_word_spans_html(idx, ar_group),
                english_html=highlight_keywords_en(en_slice, max_highlights=1) if en_slice else "",
                word_timings=clamped_timings,
            )
        )
    return chunks


def _finite_repeat(window_dur: float, half_cycle_dur: float) -> int:
    """Compute a deterministic finite repeat count that never overshoots window_dur."""
    if half_cycle_dur <= 0 or window_dur <= half_cycle_dur:
        return 0
    return max(0, math.floor(window_dur / half_cycle_dur) - 1)


def _seeded_starfield_svg() -> str:
    """Generate wide parallax star layers and celestial constellations for the full 6-scene pan."""
    rng = random.Random(109)
    # Camera moves 5400px; far stars move ~756px (0.14x), near stars move ~1512px (0.28x).
    far_stars: list[str] = []
    for _ in range(135):
        cx = rng.randint(-120, 2240)
        cy = rng.randint(18, 860)
        r = round(rng.uniform(0.8, 1.8), 1)
        op = round(rng.uniform(0.18, 0.56), 2)
        far_stars.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#cbd5e1" opacity="{op}"/>')

    near_stars: list[str] = []
    twinkle_a: list[str] = []
    twinkle_b: list[str] = []
    for idx in range(96):
        cx = rng.randint(-120, 2900)
        cy = rng.randint(24, 810)
        r = round(rng.uniform(1.3, 2.7), 1)
        op = round(rng.uniform(0.42, 0.90), 2)
        fill = "#ffe5a3" if idx % 5 == 0 else ("#bae6fd" if idx % 7 == 0 else "#f8fafc")
        tag = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="{op}"/>'
        if idx % 3 == 0:
            twinkle_a.append(tag)
        elif idx % 3 == 1:
            twinkle_b.append(tag)
        else:
            near_stars.append(tag)

    # Repeating celestial constellation filaments spanning the entire parallax sky
    constellation_segments = [
        "120,240 215,195 310,235 385,175",
        "725,180 810,225 915,190 985,250",
        "1180,210 1275,165 1370,220 1465,185",
        "1620,245 1705,195 1790,230 1890,170",
    ]
    constellation = (
        '<g id="sh-constellations" stroke="#94a3b8" stroke-width="0.7" opacity="0.16" fill="none">'
        + "".join(f'<polyline points="{pts}"/>' for pts in constellation_segments)
        + "</g>"
    )

    return (
        f'            <g id="sh-stars-far">{constellation}{"".join(far_stars)}</g>\n'
        f'            <g id="sh-stars-near">\n'
        f'              {"".join(near_stars)}\n'
        f'              <g id="sh-stars-twinkle-a">{"".join(twinkle_a)}</g>\n'
        f'              <g id="sh-stars-twinkle-b">{"".join(twinkle_b)}</g>\n'
        f"            </g>"
    )


def _seeded_bokeh_svg() -> str:
    """Generate 14 floating diagonal golden bokeh dust motes across the sky viewport."""
    rng = random.Random(207)
    motes: list[str] = []
    for i in range(14):
        cx = rng.randint(75, 1005)
        cy = rng.randint(120, 910)
        r = round(rng.uniform(4.2, 11.2), 1)
        op = round(rng.uniform(0.11, 0.28), 2)
        fill = "#ffe5a3" if i % 3 == 0 else "#f4c465"
        motes.append(
            f'<circle id="sh-sky-bokeh-{i}" cx="{cx}" cy="{cy}" r="{r}" '
            f'fill="{fill}" opacity="{op}" filter="url(#sh-bokeh-blur)"/>'
        )
    return "\n            ".join(motes)


def _build_continuous_ridge_path(
    x_start: int,
    x_end: int,
    step: int,
    base_y: float,
    amp1: float,
    amp2: float,
    freq1: float,
    freq2: float,
    phase: float,
) -> str:
    """Generate a smooth continuous panoramic mountain ridge SVG path."""
    pts: list[str] = [f"M{x_start} 1094"]
    x = x_start
    while x <= x_end:
        y = (
            base_y
            + math.sin(x * freq1 + phase) * amp1
            + math.cos(x * freq2 - phase * 0.7) * amp2
        )
        pts.append(f"L{x} {y:.1f}")
        x += step
    pts.append(f"L{x_end} 1094 Z")
    return " ".join(pts)


def _build_continuous_landscape_svg(scene_ids: Sequence[str]) -> tuple[str, str, str]:
    """Build shared panoramic mountain ridges, continuous horizon path, and seam mist bridges."""
    n_beats = max(1, len(scene_ids))
    world_w = n_beats * 1080
    back_ridge = _build_continuous_ridge_path(
        -240, max(2400, int(world_w * 0.65)), 120, base_y=928.0, amp1=44.0, amp2=22.0, freq1=0.0029, freq2=0.0068, phase=0.4
    )
    front_ridge = _build_continuous_ridge_path(
        -240, max(3200, int(world_w * 0.88)), 110, base_y=990.0, amp1=28.0, amp2=16.0, freq1=0.0036, freq2=0.0085, phase=1.7
    )

    # Continuous winding golden horizon trail linking all selected scenes
    path_pts: list[str] = []
    for x in range(0, world_w + 1, 120):
        y = 1072.0 + math.sin(x * 0.0028) * 6.5
        cmd = "M" if x == 0 else "L"
        path_pts.append(f"{cmd}{x} {y:.1f}")
    trail_d = " ".join(path_pts)

    ground_and_trail = (
        f'<rect x="-240" y="1062" width="{world_w + 480}" height="32" fill="#060c18" opacity="0.90"/>'
        f'<path d="{trail_d}" fill="none" stroke="#f4c465" stroke-width="4.5" opacity="0.16" filter="url(#sh-bokeh-blur)"/>'
        f'<path id="sh-panorama-trail" d="{trail_d}" fill="none" stroke="#ffe5a3" stroke-width="1.6" stroke-dasharray="18 26" opacity="0.34"/>'
    )

    # Soft atmospheric seam-bridge mist plumes centered on each inter-scene junction
    seams: list[str] = []
    for idx in range(1, n_beats):
        incoming_id = scene_ids[idx]
        spec = SCENE_SPECS.get(incoming_id)
        color = spec.seam_color if spec else "#f4c465"
        cx = idx * 1080
        seams.append(
            f'<ellipse cx="{cx}" cy="940" rx="220" ry="185" fill="{color}" opacity="0.065" filter="url(#sh-canopy-blur)"/>'
            f'<ellipse cx="{cx}" cy="1078" rx="260" ry="42" fill="#07101f" opacity="0.62" filter="url(#sh-soft-blur)"/>'
        )
    return back_ridge, front_ridge, ground_and_trail + "".join(seams)


def _strip_initial_hidden_opacity(svg_markup: str) -> str:
    """Remove initial ``opacity="0"`` from a beat root group so it stays visible during pans."""
    return svg_markup.replace('opacity="0"', 'opacity="1"', 1)


def _seeded_grain_pattern_svg() -> str:
    """Build a lightweight deterministic film-grain pattern for the sky stage."""
    rng = random.Random(404)
    dots: list[str] = []
    for _ in range(90):
        x = rng.randint(2, 158)
        y = rng.randint(2, 158)
        r = round(rng.uniform(0.6, 1.3), 1)
        op = round(rng.uniform(0.16, 0.52), 2)
        dots.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e2e8f0" opacity="{op}"/>')
    return (
        '<pattern id="sh-grain-pat" width="160" height="160" patternUnits="userSpaceOnUse">'
        f'{"".join(dots)}'
        "</pattern>"
    )


_SIMPLE_SCENE_BUILDERS = {
    "sanctuary": build_beat_1_markup_and_tweens,
    "crucible": build_beat_3_markup_and_tweens,
    "sakinah_dome": build_beat_4_markup_and_tweens,
    "fajr_summit": build_beat_6_markup_and_tweens,
    "crescent_oasis": build_beat_7_markup_and_tweens,
    "mountain_cave": build_beat_8_markup_and_tweens,
    "rain_garden": build_beat_9_markup_and_tweens,
    "ocean_horizon": build_beat_10_markup_and_tweens,
    "mihrab_courtyard": build_beat_11_markup_and_tweens,
    "flowing_rivers": build_beat_13_markup_and_tweens,
    "storm_clearing": build_beat_14_markup_and_tweens,
    "cosmos_heavens": build_beat_15_markup_and_tweens,
    "cloud_summits": build_beat_16_markup_and_tweens,
    "autumn_dusk": build_beat_17_markup_and_tweens,
    "spring_meadow": build_beat_18_markup_and_tweens,
    "waterfall_sanctuary": build_beat_19_markup_and_tweens,
    "rainbow_horizon": build_beat_21_markup_and_tweens,
    "kaaba_dawn": build_beat_22_markup_and_tweens,
    "mushaf_light": build_beat_23_markup_and_tweens,
    "tahajjud_window": build_beat_24_markup_and_tweens,
    "sujood_sanctuary": build_beat_25_markup_and_tweens,
    "madinah_dome": build_beat_26_markup_and_tweens,
    "lantern_archway": build_beat_27_markup_and_tweens,
    "tasbih_courtyard": build_beat_28_markup_and_tweens,
    "minaret_adhan": build_beat_29_markup_and_tweens,
    "charity_hand": build_beat_31_markup_and_tweens,
    "parents_shelter": build_beat_32_markup_and_tweens,
    "scales_horizon": build_beat_33_markup_and_tweens,
    "open_gates": build_beat_35_markup_and_tweens,
    "quiet_library": build_beat_36_markup_and_tweens,
    "whales_depth": build_beat_39_markup_and_tweens,
    "ark_waves": build_beat_40_markup_and_tweens,
    "mount_sinai": build_beat_41_markup_and_tweens,
    "aqsa_dome": build_beat_42_markup_and_tweens,
    "well_zamzam": build_beat_43_markup_and_tweens,
    "night_ascension": build_beat_44_markup_and_tweens,
    "cave_spiderweb": build_beat_45_markup_and_tweens,
    "desert_blossom": build_beat_46_markup_and_tweens,
    "snow_peaks_silence": build_beat_48_markup_and_tweens,
    "compass_qiblah": build_beat_49_markup_and_tweens,
    "dawn_fisherman": build_beat_50_markup_and_tweens,
    "candle_darkness": build_beat_51_markup_and_tweens,
    "ramadan_hilal": build_beat_55_markup_and_tweens,
    "laylatul_qadr": build_beat_56_markup_and_tweens,
    "eid_dawn": build_beat_57_markup_and_tweens,
    "muzdalifah_night": build_beat_58_markup_and_tweens,
    "hira_summit": build_beat_59_markup_and_tweens,
    "quba_courtyard": build_beat_60_markup_and_tweens,
    "uhud_valley": build_beat_62_markup_and_tweens,
    "good_tree_roots": build_beat_63_markup_and_tweens,
    "niche_lamp": build_beat_64_markup_and_tweens,
    "barren_rock_rain": build_beat_65_markup_and_tweens,
    "seed_seven_ears": build_beat_66_markup_and_tweens,
    "two_seas_barrier": build_beat_67_markup_and_tweens,
    "mountain_humility": build_beat_68_markup_and_tweens,
    "bee_meadow": build_beat_69_markup_and_tweens,
    "iron_anvil_sparks": build_beat_71_markup_and_tweens,
    "ship_sailing_calm": build_beat_72_markup_and_tweens,
    "tawbah_rain_window": build_beat_73_markup_and_tweens,
    "dhikr_dawn_birds": build_beat_75_markup_and_tweens,
    "orphan_shelter": build_beat_76_markup_and_tweens,
    "humble_prostration": build_beat_77_markup_and_tweens,
    "hourglass_dunya": build_beat_79_markup_and_tweens,
    "book_of_deeds": build_beat_80_markup_and_tweens,
    "kawthar_basin": build_beat_81_markup_and_tweens,
}

_PACED_SCENE_BUILDERS = {
    "golden_path": build_beat_2_markup_and_tweens,
    "starlit_dunes": build_beat_12_markup_and_tweens,
    "cedar_forest": build_beat_20_markup_and_tweens,
    "shared_lantern": build_beat_30_markup_and_tweens,
    "caravan_hijrah": build_beat_34_markup_and_tweens,
    "bridge_crossing": build_beat_37_markup_and_tweens,
    "parted_sea": build_beat_38_markup_and_tweens,
    "pomegranate_orchard": build_beat_47_markup_and_tweens,
    "eternal_horizon": build_beat_52_markup_and_tweens,
    "arafat_plain": build_beat_53_markup_and_tweens,
    "safa_marwa": build_beat_54_markup_and_tweens,
    "badr_horizon": build_beat_61_markup_and_tweens,
    "ant_valley": build_beat_70_markup_and_tweens,
    "sadaqah_well": build_beat_74_markup_and_tweens,
    "forgiving_bridge": build_beat_78_markup_and_tweens,
    "salam_meadow": build_beat_82_markup_and_tweens,
}


def _build_scene_markup_and_tweens(
    scene_id: str,
    t0: float,
    dur: float,
    *,
    pace: str = "walk",
) -> tuple[str, str | None, str]:
    """Dispatch any of the 37 modular scene_ids to its beat builder."""
    if scene_id == "olive_tree":
        svg, roots, tw = build_beat_5_markup_and_tweens(t0, dur)
        return svg, roots, tw
    if scene_id in _PACED_SCENE_BUILDERS:
        svg, tw = _PACED_SCENE_BUILDERS[scene_id](t0, dur, pace=pace)
        return svg, None, tw
    builder = _SIMPLE_SCENE_BUILDERS.get(scene_id, build_beat_6_markup_and_tweens)
    svg, tw = builder(t0, dur)
    return svg, None, tw


def _build_6_beats_svg_and_tweens(
    total_duration: float,
    pace: str = "walk",
    *,
    scene_plan: ScenePlan | None = None,
) -> tuple[str, str, str]:
    """Build the unified panoramic sky stage with directed side-by-side scenes and smooth camera pans."""
    active_scenes = scene_plan.scene_ids if scene_plan else CLASSIC_SCENE_ORDER
    theme_name = scene_plan.theme_name if scene_plan else "classic_journey"
    n_beats = len(active_scenes)
    beat_dur, trans_dur, beat_windows = compute_beat_windows(total_duration, n_beats=n_beats)

    panoramic_groups: list[str] = []
    beat_tweens_list: list[str] = []
    roots_group_markup = ""

    for idx, sid in enumerate(active_scenes):
        s_svg, s_roots, s_tw = _build_scene_markup_and_tweens(
            sid, *beat_windows[idx], pace=pace
        )
        panoramic_groups.append(
            f'            <g data-scene-id="{sid}" transform="translate({idx * 1080}, 0)" mask="url(#sh-beat-edge-mask)">\n'
            f"{_strip_initial_hidden_opacity(s_svg)}\n"
            f"            </g>"
        )
        beat_tweens_list.append(s_tw)
        if s_roots is not None:
            roots_group_markup = (
                f'            <g transform="translate({idx * 1080}, 0)">\n'
                f"{_strip_initial_hidden_opacity(s_roots)}\n"
                f"            </g>"
            )

    back_ridge, front_ridge, shared_ground_and_seams = _build_continuous_landscape_svg(active_scenes)
    panoramic_beats_markup = "\n".join(panoramic_groups)
    scene_order_attr = ",".join(active_scenes)

    svg = f"""
        <svg id="sh-sky-svg" viewBox="0 0 1080 1094" width="1080" height="1094" xmlns="http://www.w3.org/2000/svg">
          <defs>
            {_seeded_grain_pattern_svg()}
            <linearGradient id="sh-edge-fade-grad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="#000000"/>
              <stop offset="9%" stop-color="#ffffff"/>
              <stop offset="91%" stop-color="#ffffff"/>
              <stop offset="100%" stop-color="#000000"/>
            </linearGradient>
            <mask id="sh-beat-edge-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1094">
              <rect x="0" y="0" width="1080" height="1094" fill="url(#sh-edge-fade-grad)"/>
            </mask>
            <filter id="sh-soft-blur" x="-35%" y="-35%" width="170%" height="170%">
              <feGaussianBlur stdDeviation="12"/>
            </filter>
            <filter id="sh-bokeh-blur" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="5"/>
            </filter>
            <filter id="sh-canopy-blur" x="-45%" y="-45%" width="190%" height="190%">
              <feGaussianBlur stdDeviation="24"/>
            </filter>
            <linearGradient id="sh-beam-grad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#fff3c4" stop-opacity="0.54"/>
              <stop offset="52%" stop-color="#e5c27a" stop-opacity="0.28"/>
              <stop offset="100%" stop-color="#f4c465" stop-opacity="0.58"/>
            </linearGradient>
            <linearGradient id="sh-comet-grad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="#fffbeb" stop-opacity="0.96"/>
              <stop offset="35%" stop-color="#ffe5a3" stop-opacity="0.65"/>
              <stop offset="100%" stop-color="#f4c465" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="sh-diag-ray" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#fde68a" stop-opacity="0"/>
              <stop offset="100%" stop-color="#e2e8f0" stop-opacity="0.42"/>
            </linearGradient>
            <linearGradient id="sh-hill-lit" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#364659" stop-opacity="0.92"/>
              <stop offset="48%" stop-color="#192536" stop-opacity="0.96"/>
              <stop offset="100%" stop-color="#070c16" stop-opacity="0.99"/>
            </linearGradient>
            <radialGradient id="sh-gold-aura" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#f4c465" stop-opacity="0.66"/>
              <stop offset="52%" stop-color="#d4a24a" stop-opacity="0.22"/>
              <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="sh-ember-glow" cx="50%" cy="55%" r="52%">
              <stop offset="0%" stop-color="#f97316" stop-opacity="0.56"/>
              <stop offset="52%" stop-color="#c2410c" stop-opacity="0.22"/>
              <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="sh-dome-glow" cx="50%" cy="62%" r="52%">
              <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0.50"/>
              <stop offset="55%" stop-color="#0f5c63" stop-opacity="0.22"/>
              <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="sh-vignette-grad" cx="50%" cy="48%" r="72%">
              <stop offset="54%" stop-color="#050912" stop-opacity="0"/>
              <stop offset="100%" stop-color="#03060c" stop-opacity="0.64"/>
            </radialGradient>
            <linearGradient id="sh-ray-soft-gold" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#fff3c4" stop-opacity="0"/>
              <stop offset="14%" stop-color="#fff3c4" stop-opacity="0.40"/>
              <stop offset="54%" stop-color="#f4c465" stop-opacity="0.16"/>
              <stop offset="100%" stop-color="#f4c465" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="sh-ray-soft-teal" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#ccfbf1" stop-opacity="0"/>
              <stop offset="14%" stop-color="#ccfbf1" stop-opacity="0.42"/>
              <stop offset="54%" stop-color="#2dd4bf" stop-opacity="0.14"/>
              <stop offset="100%" stop-color="#0f5c63" stop-opacity="0"/>
            </linearGradient>
            <radialGradient id="sh-shadow-ao" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#02050c" stop-opacity="0.78"/>
              <stop offset="58%" stop-color="#02050c" stop-opacity="0.34"/>
              <stop offset="100%" stop-color="#02050c" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="sh-reflection-fade" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#ffe5a3" stop-opacity="0.36"/>
              <stop offset="55%" stop-color="#99f6e4" stop-opacity="0.10"/>
              <stop offset="100%" stop-color="#061224" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="sh-sea-sapphire" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#1e4976" stop-opacity="0.96"/>
              <stop offset="32%" stop-color="#0d2544" stop-opacity="0.98"/>
              <stop offset="100%" stop-color="#040b18" stop-opacity="1"/>
            </linearGradient>
            <linearGradient id="sh-sea-emerald" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#155e63" stop-opacity="0.96"/>
              <stop offset="36%" stop-color="#0b313a" stop-opacity="0.98"/>
              <stop offset="100%" stop-color="#040f16" stop-opacity="1"/>
            </linearGradient>
            <linearGradient id="sh-barzakh-veil" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="#fef3c7" stop-opacity="0"/>
              <stop offset="28%" stop-color="#fde68a" stop-opacity="0.42"/>
              <stop offset="50%" stop-color="#fffbeb" stop-opacity="0.72"/>
              <stop offset="72%" stop-color="#ccfbf1" stop-opacity="0.42"/>
              <stop offset="100%" stop-color="#99f6e4" stop-opacity="0"/>
            </linearGradient>
          </defs>

          <g id="sh-sky-world">
{_seeded_starfield_svg()}
            {_seeded_bokeh_svg()}
            <!-- Continuous multi-layer panoramic mountain ridges spanning all 6 stations -->
            <path id="sh-hills-back" d="{back_ridge}" fill="#0d1a2e" opacity="0.80"/>
            <path id="sh-hills-front" d="{front_ridge}" fill="#08101c" opacity="0.92"/>
            <!-- Single unified horizontal panoramic camera layer -->
            <g id="sh-panorama-cam" data-scene-theme="{theme_name}" data-scene-order="{scene_order_attr}">
              {shared_ground_and_seams}
{panoramic_beats_markup}
            </g>
          </g>
          <rect id="sh-grain-rect" x="-80" y="-80" width="1240" height="1254" fill="url(#sh-grain-pat)" opacity="0.055"/>
          <rect x="0" y="0" width="1080" height="1094" fill="url(#sh-vignette-grad)"/>
        </svg>"""

    roots_svg = f"""
        <svg id="sh-roots-svg" viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="sh-root-orb" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#fff3c4" stop-opacity="0.78"/>
              <stop offset="55%" stop-color="#f4c465" stop-opacity="0.24"/>
              <stop offset="100%" stop-color="#0A0D12" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <g id="sh-roots-world">
{roots_group_markup}
          </g>
        </svg>"""

    twinkle_reps = _finite_repeat(total_duration, 1.4)
    grain_reps = _finite_repeat(total_duration, 0.4)
    bokeh_tweens = [
        f'      tl.fromTo("#sh-sky-bokeh-{i}", {{ x: 0, y: 22 }}, {{ x: {45 + (i % 4) * 18}, y: -{125 + (i % 5) * 32}, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0);'
        for i in range(14)
    ]
    tweens: list[str] = [
        f'      tl.fromTo("#sh-stars-twinkle-a", {{ opacity: 0.44 }}, {{ opacity: 1, duration: 1.40, repeat: {twinkle_reps}, yoyo: true, ease: "sine.inOut" }}, 0);',
        f'      tl.fromTo("#sh-stars-twinkle-b", {{ opacity: 0.94 }}, {{ opacity: 0.34, duration: 1.40, repeat: {twinkle_reps}, yoyo: true, ease: "sine.inOut" }}, 0.45);',
        f'      tl.fromTo("#sh-grain-rect", {{ x: 0, y: 0, opacity: 0.042 }}, {{ x: -45, y: 30, opacity: 0.078, duration: 0.40, repeat: {grain_reps}, yoyo: true, ease: "steps(3)" }}, 0);',
        *bokeh_tweens,
    ]

    # Seamless continuous panoramic camera pans across all directed stations with parallax layers
    tweens.extend(build_transition_tweens(total_duration, beat_dur, trans_dur, scene_ids=active_scenes))
    tweens.extend(beat_tweens_list)
    return svg, roots_svg, "\n".join(tweens)


def render_split_horizon_index_html(
    *,
    width: int,
    height: int,
    fps: int,
    total_duration: float,
    arabic_text: str,
    english_text: str,
    reference_ar: str,
    reference_en: str,
    creator_handle: str,
    outro_cta: str,
    has_voiceover: bool,
    voiceover_duration: float | None,
    bgm_rel_src: str | None,
    pace: str = "walk",
    voiceover_start: float | None = None,
    speech_bounds: Sequence[tuple[float, float]] | None = None,
    word_timestamps: Sequence[tuple[str, float, float]] | None = None,
    content_type: str = "dua",
    audio_envelope: Sequence[float] | None = None,
    sfx_cues: Sequence[SfxCue] | None = None,
    scene_plan: ScenePlan | None = None,
) -> str:
    """Render a complete, richly detailed split_horizon 9:16 HyperFrames index.html composition."""
    vo_start = (
        round(max(0.0, voiceover_start), 2)
        if voiceover_start is not None
        else compute_voiceover_start(total_duration, voiceover_duration)
    )
    chunks = chunk_bilingual_captions(
        arabic_text,
        english_text,
        total_duration=total_duration,
        speech_bounds=speech_bounds,
        word_timestamps=word_timestamps,
        voiceover_start=vo_start,
    )
    active_scenes = scene_plan.scene_ids if scene_plan else CLASSIC_SCENE_ORDER
    beats_svg, roots_svg, beats_tweens = _build_6_beats_svg_and_tweens(
        total_duration=total_duration,
        pace=pace,
        scene_plan=scene_plan,
    )
    beat_tints_json = json.dumps([list(SCENE_SPECS[sid].tint) for sid in active_scenes])
    sky_top_json = json.dumps([list(SCENE_SPECS[sid].sky_top) for sid in active_scenes])
    sky_bot_json = json.dumps([list(SCENE_SPECS[sid].sky_bot) for sid in active_scenes])
    num_sky_segs = max(1, len(active_scenes) - 1)

    caption_clips: list[str] = []
    caption_tweens: list[str] = []
    for ch in chunks:
        andalusi_ar_html = _WORD_SPAN_RE.sub(
            lambda m: f"{m.group(1)}{html.escape(elongate_andalusi_word(html.unescape(m.group(2))))}{m.group(3)}",
            ch.arabic_html,
        )
        caption_clips.append(
            f'      <div id="sh-cap-{ch.index}" class="clip sh-caption-clip" '
            f'data-start="{ch.start:.2f}" data-duration="{ch.duration:.2f}" '
            f'data-track-index="2" data-layout-allow-safe-zone="true">\n'
            f'        <p class="sh-cap-ar">{andalusi_ar_html}</p>\n'
            f'        <p class="sh-cap-en">{ch.english_html}</p>\n'
            f"      </div>"
        )
        if ch.index == 0:
            caption_tweens.append(
                f'      tl.fromTo("#sh-cap-{ch.index} p", {{ opacity: 0.72, y: 6 }}, '
                f'{{ opacity: 1, y: 0, duration: 0.10, stagger: 0.02, ease: "power2.out" }}, {ch.start:.2f});'
            )
        else:
            caption_tweens.append(
                f'      tl.fromTo("#sh-cap-{ch.index} p", {{ opacity: 0.35, y: 8 }}, '
                f'{{ opacity: 1, y: 0, duration: 0.10, stagger: 0.02, ease: "power2.out", immediateRender: false }}, {ch.start:.2f});'
            )
        for w_idx, wt in enumerate(ch.word_timings):
            w_dur = max(0.06, round(wt.end - wt.start, 2))
            in_dur = round(min(0.08, max(0.04, w_dur * 0.28)), 2)
            caption_tweens.append(
                f'      tl.to("#{wt.span_id}", {{ color: "#f4c465", scale: 1.07, y: -3, '
                f'textShadow: "0 0 26px rgba(244, 196, 101, 0.90), 0 4px 16px rgba(0, 0, 0, 0.94)", '
                f'duration: {in_dur:.2f}, ease: "power2.out", immediateRender: false }}, {wt.start:.2f});'
            )
            if w_idx < len(ch.word_timings) - 1:
                off_t = round(max(wt.start + in_dur, wt.end - 0.03), 2)
                caption_tweens.append(
                    f'      tl.to("#{wt.span_id}", {{ color: "#ffffff", scale: 1.0, y: 0, '
                    f'textShadow: "0 3px 18px rgba(0, 0, 0, 0.92)", '
                    f'duration: 0.09, ease: "power1.out", immediateRender: false }}, {off_t:.2f});'
                )
        if ch.duration > 0.35:
            exit_t = round(ch.start + ch.duration - 0.09, 2)
            caption_tweens.append(
                f'      tl.to("#sh-cap-{ch.index} p", {{ opacity: 0, y: -6, duration: 0.08, ease: "power2.in", immediateRender: false }}, {exit_t:.2f});'
            )

    voiceover_tag = ""
    if has_voiceover and voiceover_duration:
        vo_dur = min(total_duration, round(voiceover_duration, 2))
        voiceover_tag = (
            f'\n      <audio id="voiceover" class="clip" src="assets/audio/voiceover.wav" '
            f'data-start="{vo_start:.2f}" data-duration="{vo_dur:.2f}" data-track-index="4" data-volume="1"></audio>'
        )

    bgm_tag = ""
    if bgm_rel_src:
        bgm_tag = (
            f'\n      <audio id="bgm" class="clip" src="{html.escape(bgm_rel_src, quote=True)}" '
            f'data-start="0" data-duration="{total_duration:.2f}" data-track-index="5" '
            f'data-volume="0.34" data-fade-in="0.2" data-fade-out="1.2"></audio>'
        )

    sfx_tags_parts: list[str] = []
    for cue in sfx_cues or ():
        sfx_tags_parts.append(
            f'\n      <audio id="{html.escape(cue.clip_id, quote=True)}" class="clip" '
            f'src="assets/audio/sfx/{html.escape(cue.filename, quote=True)}" '
            f'data-start="{cue.start:.2f}" data-duration="{cue.duration:.2f}" '
            f'data-track-index="{cue.track_index}" data-volume="{cue.volume:.2f}" '
            f'data-fade-in="{cue.fade_in:.2f}" data-fade-out="{cue.fade_out:.2f}"></audio>'
        )
    sfx_tags = "".join(sfx_tags_parts)

    ref_line_parts = [p for p in (reference_ar.strip(), reference_en.strip()) if p and p != "•  •"]
    ref_display = "  |  ".join(ref_line_parts)

    env_list = [round(min(1.0, max(0.0, float(v))), 2) for v in (audio_envelope or ())]
    env_json = json.dumps(env_list, separators=(",", ":"))

    variables = [
        {"id": "outro_cta", "type": "string", "label": "Ground Dua", "default": outro_cta},
        {"id": "creator_handle", "type": "string", "label": "Watermark", "default": creator_handle},
        {"id": "reference_ar", "type": "string", "label": "Reference Arabic", "default": reference_ar},
        {"id": "reference_en", "type": "string", "label": "Reference English", "default": reference_en},
    ]
    vars_attr = html.escape(json.dumps(variables, ensure_ascii=False), quote=True)
    star_rot_dur = round(max(4.0, total_duration), 2)

    return f"""<!DOCTYPE html>
<html lang="en" data-composition-variables="{vars_attr}">
  <head>
    <meta charset="utf-8" />
    <title>Split Horizon Reel</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
    <style>
      @font-face {{
        font-family: 'Thmanyah Sans';
        font-style: normal;
        font-weight: 700;
        font-display: swap;
        src: url('assets/fonts/thmanyah-sans-700.woff2') format('woff2');
      }}
      @font-face {{
        font-family: 'Reem Kufi';
        font-style: normal;
        font-weight: 700;
        font-display: swap;
        src: url('assets/fonts/reem-kufi-arabic-700.woff2') format('woff2');
      }}
      @font-face {{
        font-family: 'Tajawal';
        font-style: normal;
        font-weight: 700;
        font-display: swap;
        src: url('assets/fonts/tajawal-arabic-700.woff2') format('woff2');
      }}
      @font-face {{
        font-family: 'Tajawal';
        font-style: normal;
        font-weight: 800;
        font-display: swap;
        src: url('assets/fonts/tajawal-arabic-800.woff2') format('woff2');
      }}
      @font-face {{
        font-family: 'Amiri';
        font-style: normal;
        font-weight: 700;
        font-display: swap;
        src: url('assets/fonts/amiri-arabic-700.woff2') format('woff2');
      }}
      @font-face {{
        font-family: 'Inter';
        font-style: normal;
        font-weight: 400;
        font-display: swap;
        src: url('assets/fonts/inter-latin-400.woff2') format('woff2');
      }}
      @font-face {{
        font-family: 'Inter';
        font-style: normal;
        font-weight: 500;
        font-display: swap;
        src: url('assets/fonts/inter-latin-500.woff2') format('woff2');
      }}
      html, body {{
        margin: 0;
        padding: 0;
        width: 100%;
        height: 100%;
        background: #08101e;
        overflow: hidden;
      }}
      #root {{
        position: relative;
        width: {width}px;
        height: {height}px;
        overflow: hidden;
      }}
      #sh-sky {{
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1094px;
        background: linear-gradient(180deg, #070e1c 0%, #101e34 62%, #172840 100%);
        z-index: 1;
        overflow: hidden;
      }}
      #sh-atmo-canvas {{
        position: absolute;
        top: 0;
        left: 0;
        width: 1080px;
        height: 1094px;
        z-index: 0;
        pointer-events: none;
      }}
      #sh-sky-svg {{
        position: relative;
        z-index: 1;
        display: block;
      }}
      .sh-trans-leak {{
        position: absolute;
        top: -260px;
        left: -360px;
        width: 1800px;
        height: 1620px;
        pointer-events: none;
        opacity: 0;
        z-index: 2;
      }}
      #sh-trans-veil {{
        background: radial-gradient(ellipse at 50% 58%, rgba(10, 18, 36, 0.84) 0%, rgba(8, 15, 30, 0.56) 52%, rgba(7, 13, 24, 0) 82%);
      }}
      #sh-trans-mist {{
        background: linear-gradient(90deg, rgba(203, 213, 225, 0) 0%, rgba(226, 232, 240, 0.14) 36%, rgba(254, 243, 199, 0.18) 54%, rgba(203, 213, 225, 0) 100%);
      }}
      #sh-trans-leak-gold {{
        background: radial-gradient(ellipse at 50% 62%, rgba(244, 196, 101, 0.58) 0%, rgba(217, 144, 62, 0.20) 38%, rgba(10, 19, 34, 0) 72%);
      }}
      #sh-trans-ember {{
        background: radial-gradient(ellipse at 50% 66%, rgba(249, 115, 22, 0.56) 0%, rgba(234, 88, 12, 0.22) 38%, rgba(10, 19, 34, 0) 72%);
      }}
      #sh-trans-leak-cyan {{
        background: radial-gradient(ellipse at 50% 62%, rgba(94, 234, 212, 0.54) 0%, rgba(45, 212, 191, 0.18) 40%, rgba(10, 19, 34, 0) 72%);
      }}
      #sh-horizon-line {{
        position: absolute;
        top: 1093px;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, rgba(244, 196, 101, 0.08) 0%, rgba(255, 243, 196, 0.42) 50%, rgba(244, 196, 101, 0.08) 100%);
        z-index: 4;
      }}
      #sh-horizon-glow {{
        position: absolute;
        top: 1086px;
        left: 90px;
        right: 90px;
        height: 14px;
        background: radial-gradient(ellipse at center, rgba(244, 196, 101, 0.78) 0%, rgba(244, 196, 101, 0.18) 48%, rgba(244, 196, 101, 0) 78%);
        opacity: 0.44;
        z-index: 4;
        pointer-events: none;
        transform-origin: center center;
      }}
      #sh-horizon-burst {{
        position: absolute;
        top: 1076px;
        left: 140px;
        right: 140px;
        height: 34px;
        background: radial-gradient(ellipse at center, rgba(255, 243, 196, 0.82) 0%, rgba(244, 196, 101, 0.22) 45%, rgba(10, 13, 18, 0) 76%);
        opacity: 0;
        z-index: 4;
        pointer-events: none;
        transform-origin: center center;
      }}
      #sh-ground {{
        position: absolute;
        top: 1094px;
        left: 0;
        right: 0;
        bottom: 0;
        background:
          radial-gradient(ellipse at 50% 0%, rgba(18, 30, 48, 0.48) 0%, rgba(8, 11, 17, 0.94) 46%, #06090f 100%),
          repeating-linear-gradient(0deg, rgba(255, 255, 255, 0.01) 0px, rgba(255, 255, 255, 0.01) 1px, transparent 1px, transparent 4px),
          #080b11;
        z-index: 1;
        overflow: hidden;
      }}
      #sh-ground-reflection {{
        position: absolute;
        top: 0;
        left: 110px;
        right: 110px;
        height: 230px;
        background: radial-gradient(ellipse at 50% 0%, rgba(244, 196, 101, 0.18) 0%, rgba(45, 212, 191, 0.07) 44%, rgba(8, 11, 17, 0) 78%);
        opacity: 0.48;
        pointer-events: none;
        transform-origin: 50% 0%;
      }}
      #sh-caption-backdrop {{
        position: absolute;
        top: 1120px;
        left: 72px;
        right: 72px;
        height: 248px;
        background: radial-gradient(ellipse at center, rgba(6, 9, 15, 0.72) 0%, rgba(6, 9, 15, 0.32) 62%, rgba(6, 9, 15, 0) 86%);
        z-index: 3;
        pointer-events: none;
      }}
      #sh-b5-roots-overlay {{
        position: absolute;
        inset: 0;
        z-index: 2;
        pointer-events: none;
        overflow: hidden;
      }}
      .sh-caption-clip {{
        position: absolute;
        top: 1126px;
        left: 84px;
        right: 84px;
        min-height: 230px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 5;
        text-align: center;
      }}
      .sh-cap-ar {{
        direction: rtl;
        font-family: 'Thmanyah Sans', 'Amiri', 'Tajawal', sans-serif;
        font-weight: 700;
        font-size: 62px;
        line-height: 1.48;
        letter-spacing: 0;
        color: #ffffff;
        text-shadow: 0 4px 20px rgba(0, 0, 0, 0.96), 0 1px 6px rgba(0, 0, 0, 0.95);
        margin: 0 0 14px 0;
        max-width: 900px;
      }}
      .sh-word {{
        display: inline-block;
        color: #ffffff;
        transform-origin: center center;
        margin: 0 4px;
      }}
      .sh-cap-en {{
        font-family: 'Inter', sans-serif;
        font-weight: 400;
        font-size: 30px;
        line-height: 1.38;
        color: #d8e2ef;
        text-shadow: 0 2px 14px rgba(0, 0, 0, 0.96);
        margin: 0;
        max-width: 890px;
      }}
      .gold-hl {{
        color: #f4c465;
        text-shadow: 0 0 18px rgba(244, 196, 101, 0.70), 0 2px 10px rgba(0, 0, 0, 0.92);
      }}
      #sh-ground-divider {{
        position: absolute;
        top: 1404px;
        left: 0;
        right: 0;
        height: 36px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 18px;
        z-index: 4;
        pointer-events: none;
      }}
      .sh-div-line {{
        width: 170px;
        height: 1px;
        background: linear-gradient(90deg, rgba(244, 196, 101, 0), rgba(244, 196, 101, 0.55), rgba(244, 196, 101, 0));
      }}
      #sh-ameen {{
        position: absolute;
        top: 1468px;
        left: 96px;
        right: 96px;
        height: auto;
        direction: rtl;
        font-family: 'Thmanyah Sans', 'Amiri', 'Tajawal', sans-serif;
        font-weight: 700;
        font-size: 56px;
        line-height: 1.42;
        color: #ffffff;
        text-shadow: 0 4px 18px rgba(0, 0, 0, 0.88), 0 0 28px rgba(244, 196, 101, 0.16);
        text-align: center;
        z-index: 4;
        margin: 0;
      }}
      #sh-ref-badge {{
        position: absolute;
        top: 1594px;
        left: 96px;
        right: 96px;
        height: auto;
        font-family: 'Tajawal', 'Inter', sans-serif;
        font-weight: 700;
        font-size: 25px;
        line-height: 1.4;
        color: #d8e2ef;
        letter-spacing: 0.03em;
        text-align: center;
        z-index: 4;
        margin: 0;
      }}
      #sh-watermark {{
        position: absolute;
        top: 1720px;
        left: 96px;
        right: 96px;
        height: auto;
        font-family: 'Inter', sans-serif;
        font-weight: 400;
        font-size: 22px;
        color: #9FB1C8;
        letter-spacing: 0.06em;
        text-align: center;
        z-index: 4;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total_duration:.2f}"
      data-width="{width}"
      data-height="{height}"
      data-fps="{fps}"
    >
      <div id="sh-sky" data-layout-allow-overflow="true">
        <canvas id="sh-atmo-canvas" width="1080" height="1094"></canvas>
{beats_svg}
        <div id="sh-trans-veil" class="sh-trans-leak" data-layout-ignore="true"></div>
        <div id="sh-trans-mist" class="sh-trans-leak" data-layout-ignore="true"></div>
        <div id="sh-trans-leak-gold" class="sh-trans-leak" data-layout-ignore="true"></div>
        <div id="sh-trans-ember" class="sh-trans-leak" data-layout-ignore="true"></div>
        <div id="sh-trans-leak-cyan" class="sh-trans-leak" data-layout-ignore="true"></div>
      </div>
      <div id="sh-b5-roots-overlay" data-layout-ignore="true">
{roots_svg}
      </div>
      <div id="sh-horizon-line" data-layout-ignore="true"></div>
      <div id="sh-horizon-glow" data-layout-ignore="true"></div>
      <div id="sh-horizon-burst" data-layout-ignore="true"></div>
      <div id="sh-ground" data-layout-ignore="true">
        <div id="sh-ground-reflection" data-layout-ignore="true"></div>
      </div>
      <div id="sh-caption-backdrop" data-layout-ignore="true"></div>

{chr(10).join(caption_clips)}

      <div id="sh-ground-divider" data-layout-ignore="true">
        <div class="sh-div-line"></div>
        <svg id="sh-div-star" width="26" height="26" viewBox="-14 -14 28 28" xmlns="http://www.w3.org/2000/svg">
          <rect x="-7.5" y="-7.5" width="15" height="15" fill="none" stroke="#f4c465" stroke-width="1.3" opacity="0.72"/>
          <rect x="-7.5" y="-7.5" width="15" height="15" transform="rotate(45)" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.72"/>
          <circle cx="0" cy="0" r="2.4" fill="#fff3c4"/>
        </svg>
        <div class="sh-div-line"></div>
      </div>

      <p id="sh-ameen" class="clip" data-start="0" data-duration="{total_duration:.2f}" data-track-index="3" data-var-text="outro_cta" data-layout-allow-safe-zone="true">{html.escape(elongate_andalusi_phrase(outro_cta, stretch=3))}</p>

      <p id="sh-ref-badge" class="clip" data-start="0" data-duration="{total_duration:.2f}" data-track-index="3" data-layout-allow-safe-zone="true" data-layout-ignore="true">{html.escape(ref_display)}</p>

      <div id="sh-watermark" class="clip" data-start="0" data-duration="{total_duration:.2f}" data-track-index="3" data-var-text="creator_handle" data-layout-allow-safe-zone="true" data-layout-ignore="true">{html.escape(creator_handle)}</div>{voiceover_tag}{bgm_tag}{sfx_tags}
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});

      function shLocalOrigin(sel, lx, ly) {{
        const el = document.querySelector(sel);
        if (!el || !el.getBBox) return "50% 50%";
        const b = el.getBBox();
        return (lx - b.x).toFixed(2) + "px " + (ly - b.y).toFixed(2) + "px";
      }}

      (function () {{
        const canvas = document.getElementById("sh-atmo-canvas");
        const ctx = canvas ? canvas.getContext("2d") : null;
        const AUDIO_ENV = {env_json};
        const VO_START = {vo_start:.2f};
        const TOTAL_DUR = {total_duration:.2f};
        const FPS = {fps};
        const horizonGlow = document.getElementById("sh-horizon-glow");
        const groundRefl = document.getElementById("sh-ground-reflection");

        // Dynamic per-scene atmospheric palette progression matched to directed scene order
        const BEAT_TINTS = {beat_tints_json};
        const SKY_TOP = {sky_top_json};
        const SKY_BOT = {sky_bot_json};
        const SKY_SEGS = {num_sky_segs};

        function detHash(x, y) {{
          let n = (x * 374761393 + y * 668265263) | 0;
          n = Math.imul(n ^ (n >>> 13), 1274126177);
          return ((n ^ (n >>> 16)) >>> 0) / 4294967295;
        }}

        function sampleEnv(t) {{
          if (!AUDIO_ENV.length) {{
            return 0.28 + 0.16 * Math.sin(t * 1.4);
          }}
          const rel = t - VO_START;
          if (rel < 0) return 0.16;
          const idx = Math.min(AUDIO_ENV.length - 1, Math.max(0, Math.floor(rel * FPS)));
          return AUDIO_ENV[idx];
        }}

        function lerpColor(c1, c2, f) {{
          return [
            Math.round(c1[0] + (c2[0] - c1[0]) * f),
            Math.round(c1[1] + (c2[1] - c1[1]) * f),
            Math.round(c1[2] + (c2[2] - c1[2]) * f)
          ];
        }}

        function drawAtmo(t) {{
          const env = sampleEnv(t);
          const progress = TOTAL_DUR > 0 ? Math.min(0.9999, Math.max(0, t / TOTAL_DUR)) : 0;
          const scaled = progress * SKY_SEGS;
          const bIdx = Math.min(SKY_SEGS - 1, Math.floor(scaled));
          const frac = scaled - bIdx;
          const tint = lerpColor(BEAT_TINTS[bIdx], BEAT_TINTS[bIdx + 1], frac);
          const sTop = lerpColor(SKY_TOP[bIdx], SKY_TOP[bIdx + 1], frac);
          const sBot = lerpColor(SKY_BOT[bIdx], SKY_BOT[bIdx + 1], frac);

          if (horizonGlow) {{
            horizonGlow.style.opacity = (0.34 + env * 0.54).toFixed(3);
            horizonGlow.style.transform = "scaleX(" + (0.92 + env * 0.15).toFixed(3) + ")";
          }}
          if (groundRefl) {{
            groundRefl.style.opacity = (0.32 + env * 0.44).toFixed(3);
          }}

          if (!ctx) return;

          // Smooth mood-morphing sky backdrop gradient
          const skyGrad = ctx.createLinearGradient(0, 0, 0, 1094);
          skyGrad.addColorStop(0, "rgb(" + sTop[0] + "," + sTop[1] + "," + sTop[2] + ")");
          skyGrad.addColorStop(1, "rgb(" + sBot[0] + "," + sBot[1] + "," + sBot[2] + ")");
          ctx.fillStyle = skyGrad;
          ctx.fillRect(0, 0, 1080, 1094);

          // Soft atmospheric horizon mist glow
          const gx = 540 + Math.sin(t * 0.24) * 95;
          const gy = 875 - Math.cos(t * 0.17) * 42;
          const rad = 560 + env * 85;
          const grad = ctx.createRadialGradient(gx, gy, 24, gx, gy, rad);
          grad.addColorStop(0, "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + "," + (0.16 + env * 0.12).toFixed(3) + ")");
          grad.addColorStop(0.55, "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + "," + (0.06 + env * 0.04).toFixed(3) + ")");
          grad.addColorStop(1, "rgba(10,19,34,0)");
          ctx.fillStyle = grad;
          ctx.fillRect(0, 0, 1080, 1094);

          // Diagonal Milky Way subtle starlight nebula wash
          ctx.save();
          ctx.globalCompositeOperation = "lighter";
          const mwGrad = ctx.createLinearGradient(120, 80, 960, 620);
          mwGrad.addColorStop(0, "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + ",0)");
          mwGrad.addColorStop(0.5, "rgba(186,214,248,0.038)");
          mwGrad.addColorStop(1, "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + ",0)");
          ctx.fillStyle = mwGrad;
          ctx.fillRect(0, 0, 1080, 740);

          // Procedural volumetric aurora & mist curtains
          for (let w = 0; w < 3; w++) {{
            ctx.beginPath();
            const baseY = 280 + w * 145;
            ctx.moveTo(0, baseY);
            for (let x = 0; x <= 1080; x += 80) {{
              const wave = Math.sin(x * 0.0042 + t * (0.28 + w * 0.13) + w * 2.1) * (36 + w * 8);
              ctx.lineTo(x, baseY + wave);
            }}
            ctx.lineTo(1080, baseY + 190);
            ctx.lineTo(0, baseY + 190);
            ctx.closePath();
            const aGrad = ctx.createLinearGradient(0, baseY - 50, 0, baseY + 190);
            aGrad.addColorStop(0, "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + ",0)");
            aGrad.addColorStop(0.45, "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + "," + (0.042 + env * 0.032).toFixed(3) + ")");
            aGrad.addColorStop(1, "rgba(10,19,34,0)");
            ctx.fillStyle = aGrad;
            ctx.fill();
          }}

          // 52 deterministic depth-layered rising celestial dust motes
          for (let i = 0; i < 52; i++) {{
            const bx = detHash(i, 1) * 1080;
            const by = detHash(i, 2) * 1045;
            const spd = 10 + detHash(i, 3) * 28;
            const drift = Math.sin(t * (0.45 + detHash(i, 6) * 0.45) + i) * 20;
            const x = ((bx + drift) % 1080 + 1080) % 1080;
            const y = ((by - t * spd) % 1060 + 1060) % 1060;
            const r = 1.0 + detHash(i, 4) * 2.6;
            const tw = 0.24 + 0.62 * (0.5 + 0.5 * Math.sin(t * (1.3 + detHash(i, 5) * 2.3) + i));
            ctx.fillStyle = "rgba(" + tint[0] + "," + tint[1] + "," + tint[2] + "," + (tw * (0.42 + env * 0.48)).toFixed(3) + ")";
            ctx.beginPath();
            ctx.arc(x, y, r, 0, Math.PI * 2);
            ctx.fill();
          }}
          ctx.restore();
        }}

        const atmoProxy = {{ t: 0 }};
        drawAtmo(0);
        tl.to(atmoProxy, {{
          t: TOTAL_DUR,
          duration: TOTAL_DUR,
          ease: "none",
          onUpdate: function () {{ drawAtmo(atmoProxy.t); }}
        }}, 0);
      }})();

      tl.fromTo("#sh-div-star", {{ rotation: 0, transformOrigin: "50% 50%" }}, {{ rotation: 180, transformOrigin: "50% 50%", duration: {star_rot_dur:.2f}, ease: "none" }}, 0);
      tl.fromTo("#sh-ameen", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.75, ease: "power2.out" }}, 0.25);
      tl.fromTo("#sh-ref-badge", {{ opacity: 0, y: 10 }}, {{ opacity: 0.94, y: 0, duration: 0.70, ease: "power2.out" }}, 0.35);
{beats_tweens}
{chr(10).join(caption_tweens)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
