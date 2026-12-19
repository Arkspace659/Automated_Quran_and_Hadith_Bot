"""Deterministic procedural halal atmospheric SFX synthesizer and cue scheduler.

Generates studio-quality 44.1kHz stereo WAV sound effects purely via deterministic
seeded DSP (filtered pink/brown noise swells, gentle air/glass harmonics, soft
sand footsteps, cozy hearth crackle, canopy breeze, and morning wind) with zero
musical instruments and zero external network dependencies.
"""

from __future__ import annotations

import math
import random
import shutil
import struct
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from src.hyperframes_reel.director import CLASSIC_SCENE_ORDER, SCENE_SPECS
from src.hyperframes_reel.transitions import compute_beat_windows

SFX_SAMPLE_RATE = 44100
DEFAULT_SFX_CACHE_DIR = Path(__file__).resolve().parent.parent.parent / "assets" / "audio" / "sfx"


@dataclass(frozen=True)
class SfxCue:
    """A timed SFX <audio> clip placed on the HyperFrames composition timeline."""

    clip_id: str
    filename: str
    start: float
    duration: float
    volume: float
    fade_in: float = 0.05
    fade_out: float = 0.12
    track_index: int = 6


def _write_stereo_wav(path: Path, left: list[float], right: list[float], sample_rate: int = SFX_SAMPLE_RATE) -> Path:
    """Normalize safely with headroom and write a 16-bit stereo PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max((max(abs(x) for x in left) if left else 0.0), (max(abs(x) for x in right) if right else 0.0), 1e-6)
    scale = min(1.0, 0.84 / peak) * 32767.0
    frames = bytearray()
    for l_s, r_s in zip(left, right):
        li = max(-32767, min(32767, int(l_s * scale)))
        ri = max(-32767, min(32767, int(r_s * scale)))
        frames.extend(struct.pack("<hh", li, ri))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))
    return path


def _smooth_bell(u: float, peak_at: float = 0.48) -> float:
    """Asymmetric C1-smooth bell envelope over u in [0, 1]."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u < peak_at:
        x = u / max(1e-5, peak_at)
        return 0.5 * (1.0 - math.cos(math.pi * x))
    x = (u - peak_at) / max(1e-5, 1.0 - peak_at)
    return 0.5 * (1.0 + math.cos(math.pi * x))


def _synth_whoosh_mist(path: Path, duration: float = 1.35, seed: int = 701) -> Path:
    """Airy silk-and-desert-breeze sweep for natural scene transitions."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = lp2_l = lp2_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = _smooth_bell(u, peak_at=0.45) ** 1.35
        # Sweeping low-pass cutoff mimics air rushing gently past the listener
        cutoff = 260.0 + 1350.0 * (_smooth_bell(u, peak_at=0.50) ** 1.1)
        alpha = min(0.85, (2.0 * math.pi * cutoff) / (SFX_SAMPLE_RATE + 2.0 * math.pi * cutoff))
        w_l = rng.uniform(-1.0, 1.0)
        w_r = rng.uniform(-1.0, 1.0)
        lp_l += alpha * (w_l - lp_l)
        lp_r += alpha * (w_r - lp_r)
        lp2_l += alpha * 0.65 * (lp_l - lp2_l)
        lp2_r += alpha * 0.65 * (lp_r - lp2_r)
        # Subtle breath resonance (airy low-mid body, non-tonal)
        breath = 0.10 * math.sin(2.0 * math.pi * (118.0 + 42.0 * u) * t)
        pan = 0.5 + 0.24 * math.sin(math.pi * (u - 0.5))
        left[i] = (lp2_l * 1.65 + breath) * env * (1.0 - pan * 0.35)
        right[i] = (lp2_r * 1.65 + breath) * env * (0.65 + pan * 0.35)
    return _write_stereo_wav(path, left, right)


def _synth_ember_swell(path: Path, duration: float = 1.50, seed: int = 702) -> Path:
    """Warm thermal breeze + soft hearth ember crackle transition."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = 0.0
    crack_l = crack_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = _smooth_bell(u, peak_at=0.46) ** 1.25
        cutoff = 180.0 + 780.0 * _smooth_bell(u, peak_at=0.52)
        alpha = min(0.75, (2.0 * math.pi * cutoff) / (SFX_SAMPLE_RATE + 2.0 * math.pi * cutoff))
        lp_l += alpha * (rng.uniform(-1.0, 1.0) - lp_l)
        lp_r += alpha * (rng.uniform(-1.0, 1.0) - lp_r)
        # Gentle stochastic hearth pops
        if rng.random() < 0.0018:
            amp = rng.uniform(0.35, 0.90)
            if rng.random() < 0.5:
                crack_l += amp
            else:
                crack_r += amp
        crack_l *= 0.965
        crack_r *= 0.965
        sub = 0.14 * math.sin(2.0 * math.pi * (82.0 + 18.0 * math.sin(math.pi * u)) * t)
        left[i] = (lp_l * 1.45 + sub + crack_l * 0.45) * env
        right[i] = (lp_r * 1.45 + sub + crack_r * 0.45) * env
    return _write_stereo_wav(path, left, right)


def _synth_sakinah_shimmer(path: Path, duration: float = 1.75, seed: int = 703) -> Path:
    """Serene airy mist-and-water shimmer bloom for the protective Sakinah Dome."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = 0.0
    # Soft water-surface air shimmer + very gentle crystalline glass overtones
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = _smooth_bell(u, peak_at=0.40) ** 1.3
        cutoff = 420.0 + 1600.0 * (1.0 - abs(u - 0.42))
        alpha = min(0.8, (2.0 * math.pi * cutoff) / (SFX_SAMPLE_RATE + 2.0 * math.pi * cutoff))
        w_l = rng.uniform(-1.0, 1.0)
        w_r = rng.uniform(-1.0, 1.0)
        lp_l += alpha * (w_l - lp_l)
        lp_r += alpha * (w_r - lp_r)
        # Delicate high-register breath shimmer (no melodic notes, pure airy halo)
        halo_l = 0.14 * math.sin(2.0 * math.pi * 587.33 * t) * math.exp(-t * 1.35)
        halo_r = 0.14 * math.sin(2.0 * math.pi * 589.10 * t) * math.exp(-t * 1.35)
        halo2 = 0.08 * math.sin(2.0 * math.pi * 880.0 * t) * math.exp(-t * 1.8)
        left[i] = (lp_l * 0.85 + halo_l + halo2) * env
        right[i] = (lp_r * 0.85 + halo_r + halo2) * env
    return _write_stereo_wav(path, left, right)


def _synth_organic_rise(path: Path, duration: float = 1.65, seed: int = 704) -> Path:
    """Earthy rising breeze + gentle canopy leaf rustle for the Living Tree beat."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = hp_l = hp_r = prev_l = prev_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = _smooth_bell(u, peak_at=0.52) ** 1.2
        w_l = rng.uniform(-1.0, 1.0)
        w_r = rng.uniform(-1.0, 1.0)
        # Rising warm air bed
        cutoff = 160.0 + 1100.0 * (u ** 0.9)
        alpha = min(0.8, (2.0 * math.pi * cutoff) / (SFX_SAMPLE_RATE + 2.0 * math.pi * cutoff))
        lp_l += alpha * (w_l - lp_l)
        lp_r += alpha * (w_r - lp_r)
        # Soft leaf flutter shimmer (bandpassed noise modulated slowly)
        hp_l = 0.92 * (hp_l + w_l - prev_l)
        hp_r = 0.92 * (hp_r + w_r - prev_r)
        prev_l, prev_r = w_l, w_r
        flutter = 0.55 + 0.45 * math.sin(2.0 * math.pi * 3.4 * t)
        earth = 0.16 * math.sin(2.0 * math.pi * (96.0 + 34.0 * u) * t)
        left[i] = (lp_l * 1.15 + hp_l * 0.12 * flutter + earth) * env
        right[i] = (lp_r * 1.15 + hp_r * 0.12 * flutter + earth) * env
    return _write_stereo_wav(path, left, right)


def _synth_fajr_bloom(path: Path, duration: float = 2.10, seed: int = 705) -> Path:
    """Radiant Fajr sunrise breeze + ethereal airy dawn breath swell."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = _smooth_bell(u, peak_at=0.44) ** 1.2
        cutoff = 300.0 + 1850.0 * (_smooth_bell(u, peak_at=0.50) ** 0.85)
        alpha = min(0.85, (2.0 * math.pi * cutoff) / (SFX_SAMPLE_RATE + 2.0 * math.pi * cutoff))
        lp_l += alpha * (rng.uniform(-1.0, 1.0) - lp_l)
        lp_r += alpha * (rng.uniform(-1.0, 1.0) - lp_r)
        # Warm airy open-breath shimmer (D4 + A4 soft sine decay, choral-like halo)
        glow_l = (
            0.16 * math.sin(2.0 * math.pi * 293.66 * t)
            + 0.11 * math.sin(2.0 * math.pi * 440.0 * t)
            + 0.05 * math.sin(2.0 * math.pi * 880.0 * t)
        ) * math.exp(-max(0.0, t - 0.35) * 0.95)
        glow_r = (
            0.16 * math.sin(2.0 * math.pi * 294.4 * t)
            + 0.11 * math.sin(2.0 * math.pi * 439.1 * t)
            + 0.05 * math.sin(2.0 * math.pi * 882.0 * t)
        ) * math.exp(-max(0.0, t - 0.35) * 0.95)
        left[i] = (lp_l * 1.05 + glow_l) * env
        right[i] = (lp_r * 1.05 + glow_r) * env
    return _write_stereo_wav(path, left, right)


def _synth_footstep_sand(path: Path, duration: float = 0.36, seed: int = 706) -> Path:
    """Soft, natural desert-sand / stone trail footstep thud + subtle grit brush."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        # Soft muffled heel-strike thud (fast decay low sine + warm filtered noise)
        thud_env = math.exp(-t * 28.0) * min(1.0, t / 0.008)
        thud = math.sin(2.0 * math.pi * (105.0 - 45.0 * min(1.0, t / 0.08)) * t) * thud_env
        # Fine sand grain scuff slightly after heel strike
        scuff_env = math.exp(-max(0.0, t - 0.025) * 14.0) * min(1.0, max(0.0, t - 0.01) / 0.03)
        alpha = 0.18
        lp_l += alpha * (rng.uniform(-1.0, 1.0) - lp_l)
        lp_r += alpha * (rng.uniform(-1.0, 1.0) - lp_r)
        left[i] = thud * 0.72 + lp_l * scuff_env * 0.65
        right[i] = thud * 0.72 + lp_r * scuff_env * 0.65
    return _write_stereo_wav(path, left, right)


def _synth_hearth_ambient(path: Path, duration: float = 4.2, seed: int = 707) -> Path:
    """Subtle cozy fire crackle & warm low hearth airflow for Beat 3."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = crack_l = crack_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = min(1.0, u / 0.14) * min(1.0, (1.0 - u) / 0.16)
        lp_l += 0.028 * (rng.uniform(-1.0, 1.0) - lp_l)
        lp_r += 0.028 * (rng.uniform(-1.0, 1.0) - lp_r)
        if rng.random() < 0.0014:
            pop = rng.uniform(0.30, 0.95)
            if rng.random() < 0.5:
                crack_l += pop
            else:
                crack_r += pop
        crack_l *= 0.955
        crack_r *= 0.955
        flicker = 0.8 + 0.2 * math.sin(2.0 * math.pi * 1.9 * t)
        left[i] = (lp_l * 1.8 * flicker + crack_l * 0.42) * env
        right[i] = (lp_r * 1.8 * flicker + crack_r * 0.42) * env
    return _write_stereo_wav(path, left, right)


def _synth_canopy_breeze(path: Path, duration: float = 4.2, seed: int = 708) -> Path:
    """Gentle wind rustling softly through olive/sidr leaves for Beat 5."""
    rng = random.Random(seed)
    n = int(duration * SFX_SAMPLE_RATE)
    left: list[float] = [0.0] * n
    right: list[float] = [0.0] * n
    lp_l = lp_r = hp_l = hp_r = prev_l = prev_r = 0.0
    for i in range(n):
        t = i / SFX_SAMPLE_RATE
        u = i / max(1, n - 1)
        env = min(1.0, u / 0.15) * min(1.0, (1.0 - u) / 0.18)
        gust = 0.55 + 0.45 * math.sin(2.0 * math.pi * 0.45 * t + 0.4)
        w_l = rng.uniform(-1.0, 1.0)
        w_r = rng.uniform(-1.0, 1.0)
        lp_l += 0.06 * (w_l - lp_l)
        lp_r += 0.06 * (w_r - lp_r)
        hp_l = 0.88 * (hp_l + w_l - prev_l)
        hp_r = 0.88 * (hp_r + w_r - prev_r)
        prev_l, prev_r = w_l, w_r
        left[i] = (lp_l * 1.2 + hp_l * 0.14) * gust * env
        right[i] = (lp_r * 1.2 + hp_r * 0.14) * gust * env
    return _write_stereo_wav(path, left, right)


_SFX_BUILDERS = {
    "whoosh_mist.wav": _synth_whoosh_mist,
    "ember_swell.wav": _synth_ember_swell,
    "sakinah_shimmer.wav": _synth_sakinah_shimmer,
    "organic_rise.wav": _synth_organic_rise,
    "fajr_bloom.wav": _synth_fajr_bloom,
    "footstep_sand.wav": _synth_footstep_sand,
    "hearth_ambient.wav": _synth_hearth_ambient,
    "canopy_breeze.wav": _synth_canopy_breeze,
}


def ensure_sfx_library(dest_dir: Path, cache_dir: Path = DEFAULT_SFX_CACHE_DIR) -> dict[str, Path]:
    """Ensure all procedural halal SFX WAVs exist in cache_dir and copy them into dest_dir."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    dest_dir.mkdir(parents=True, exist_ok=True)
    resolved: dict[str, Path] = {}
    for filename, builder in _SFX_BUILDERS.items():
        cached = cache_dir / filename
        if not cached.is_file() or cached.stat().st_size < 1024:
            builder(cached)
        target = dest_dir / filename
        if cached.resolve() != target.resolve():
            shutil.copy2(cached, target)
        resolved[filename] = target
    return resolved


def build_sfx_schedule(
    total_duration: float,
    pace: str = "walk",
    *,
    scene_ids: Sequence[str] | None = None,
) -> list[SfxCue]:
    """Compute a complete, balanced timeline of SFX cues synced to the directed scenes & transitions."""
    active_scenes = tuple(scene_ids) if scene_ids else CLASSIC_SCENE_ORDER
    n_beats = len(active_scenes)
    total = max(2.0, float(total_duration))
    beat_dur, trans_dur, beat_windows = compute_beat_windows(total, n_beats=n_beats)
    half_trans = round(trans_dur * 0.5, 2)

    def _clamp_cue(
        clip_id: str,
        filename: str,
        start: float,
        nominal_dur: float,
        volume: float,
        fade_in: float = 0.06,
        fade_out: float = 0.15,
        track_index: int = 6,
    ) -> SfxCue | None:
        s = round(max(0.0, start), 2)
        rem = round(total - s, 2)
        if rem < 0.25:
            return None
        d = round(min(nominal_dur, rem), 2)
        return SfxCue(
            clip_id=clip_id,
            filename=filename,
            start=s,
            duration=d,
            volume=volume,
            fade_in=min(fade_in, round(d * 0.35, 2)),
            fade_out=min(fade_out, round(d * 0.40, 2)),
            track_index=track_index,
        )

    cues: list[SfxCue] = []

    def _add(cue: SfxCue | None) -> None:
        if cue is not None:
            cues.append(cue)

    # Opening atmospheric breath swell on initial scene arrival
    _add(_clamp_cue("sfx-open-light", "fajr_bloom.wav", 0.05, 1.95, 0.22, fade_in=0.12, fade_out=0.35, track_index=6))

    # Mood-matched transition swells centered on each scene handoff
    for b_idx in range(1, n_beats):
        incoming_id = active_scenes[b_idx]
        spec = SCENE_SPECS.get(incoming_id)
        fname = spec.transition_sfx if spec else "whoosh_mist.wav"
        ndur = spec.transition_sfx_dur if spec else 1.50
        vol = 0.24 if incoming_id == "sakinah_dome" else 0.26
        t_start = max(0.0, round(b_idx * beat_dur - half_trans - 0.10, 2))
        _add(_clamp_cue(f"sfx-trans-{b_idx}{b_idx + 1}", fname, t_start, ndur, vol, fade_in=0.08, fade_out=0.22, track_index=6))

    # Scene-specific ambient & gesture SFX synced to whichever slot each scene occupies
    for idx, sid in enumerate(active_scenes):
        s_start, s_dur = beat_windows[idx]
        if sid in ("golden_path", "starlit_dunes", "caravan_hijrah", "bridge_crossing", "shared_lantern", "cedar_forest", "parted_sea", "pomegranate_orchard", "eternal_horizon", "arafat_plain", "safa_marwa", "badr_horizon", "ant_valley", "sadaqah_well", "forgiving_bridge", "salam_meadow"):
            step_interval = 0.45 if pace == "sprint" else 0.74
            step_vol = 0.24 if pace == "sprint" else 0.20
            t_step = s_start + 0.42
            step_idx = 0
            s_end = s_start + s_dur - 0.45
            while t_step < s_end and step_idx < 10:
                _add(
                    _clamp_cue(
                        f"sfx-step-{idx}-{step_idx}",
                        "footstep_sand.wav",
                        t_step,
                        0.34,
                        step_vol,
                        fade_in=0.02,
                        fade_out=0.08,
                        track_index=7,
                    )
                )
                t_step = round(t_step + step_interval, 2)
                step_idx += 1
        elif sid in ("crucible", "iron_anvil_sparks"):
            _add(
                _clamp_cue(
                    "sfx-b3-hearth",
                    "hearth_ambient.wav",
                    s_start + 0.35,
                    min(4.2, max(0.6, s_dur - 0.55)),
                    0.22,
                    fade_in=0.35,
                    fade_out=0.45,
                    track_index=8,
                )
            )
        elif sid in ("olive_tree", "crescent_oasis", "rain_garden", "flowing_rivers", "waterfall_sanctuary", "spring_meadow", "autumn_dusk", "storm_clearing", "parted_sea", "whales_depth", "ark_waves", "well_zamzam", "snow_peaks_silence", "dawn_fisherman", "desert_blossom", "barren_rock_rain", "two_seas_barrier", "ship_sailing_calm", "tawbah_rain_window", "quba_courtyard", "dhikr_dawn_birds", "kawthar_basin", "good_tree_roots", "seed_seven_ears", "bee_meadow", "salam_meadow"):
            _add(
                _clamp_cue(
                    f"sfx-breeze-{idx}",
                    "canopy_breeze.wav",
                    s_start + 0.35,
                    min(4.2, max(0.6, s_dur - 0.55)),
                    0.20,
                    fade_in=0.35,
                    fade_out=0.45,
                    track_index=9,
                )
            )

    return cues
