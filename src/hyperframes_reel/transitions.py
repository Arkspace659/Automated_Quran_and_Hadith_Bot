"""Seamless continuous panoramic camera pan choreography for Split-Horizon beats.

Places all 6 beats (``#sh-beat-1`` through ``#sh-beat-6``) side-by-side in a
single unified 6480×1094 2D illustrated landscape (``#sh-panorama-cam``) with
synced subterranean roots (``#sh-roots-world``) and multi-layer parallax:
  - ``#sh-stars-far`` — celestial starfield drifting at 0.14× camera speed
  - ``#sh-stars-near`` — foreground stars & constellations at 0.28× speed
  - ``#sh-hills-back`` — distant continuous mountain ridge at 0.50× speed
  - ``#sh-hills-front`` — mid continuous mountain ridge at 0.74× speed
  - ``#sh-panorama-cam`` — unified 6-station illustrated landscape at 1.00× speed
  - ``#sh-roots-world`` — golden roots beneath Beat 5 synced at 1.00× speed

Subtle atmospheric light-leak, mist, and horizon-pulse accents soften each
ease-in/ease-out pan without obscuring the continuous sliding landscape.

All emitted GSAP statements are deterministic, seek-safe, use zero ``repeat: -1``,
and set ``immediateRender: false`` on chained tweens.
"""

from __future__ import annotations

from typing import Sequence

from src.hyperframes_reel.director import CLASSIC_SCENE_ORDER, SCENE_SPECS

__all__ = [
    "PANORAMA_STATION_WIDTH",
    "PANORAMA_BEATS",
    "compute_beat_windows",
    "build_transition_tweens",
]

PANORAMA_STATION_WIDTH = 1080
PANORAMA_BEATS = 6

# Continuous ease-in/ease-out pan timing & parallax speed multipliers
_HOLD_DRIFT_PX = 22.0
_MAX_TRANS_DUR = 1.65
_TRANS_BEAT_FRACTION = 0.34
_PARALLAX_LAYERS: tuple[tuple[str, float], ...] = (
    ("#sh-stars-far", 0.14),
    ("#sh-stars-near", 0.28),
    ("#sh-hills-back", 0.50),
    ("#sh-hills-front", 0.74),
)

_WINDOW_LEAD_IN_RATIO = 0.22
_WINDOW_TAIL_OUT_RATIO = 0.72


def compute_beat_windows(
    total_duration: float,
    n_beats: int = 6,
) -> tuple[float, float, list[tuple[float, float]]]:
    """Compute per-beat duration, pan transition duration, and active ``(t_start, dur)`` windows."""
    beats = max(1, int(n_beats))
    total = max(0.4, float(total_duration))
    beat_dur = round(total / beats, 2)
    trans_dur = round(min(_MAX_TRANS_DUR, max(0.24, beat_dur * _TRANS_BEAT_FRACTION)), 2)
    half_trans = round(trans_dur * 0.5, 2)

    beat_windows: list[tuple[float, float]] = []
    for idx in range(beats):
        if idx == 0:
            t_start = 0.0
        else:
            t_trans_in = max(0.0, idx * beat_dur - half_trans)
            t_start = round(min(total, t_trans_in + trans_dur * _WINDOW_LEAD_IN_RATIO), 2)

        if idx == beats - 1:
            t_end = round(total, 2)
        else:
            t_trans_out = max(0.0, (idx + 1) * beat_dur - half_trans)
            t_end = round(min(total, t_trans_out + trans_dur * _WINDOW_TAIL_OUT_RATIO), 2)

        beat_windows.append((t_start, round(max(0.4, t_end - t_start), 2)))

    return beat_dur, trans_dur, beat_windows


def _veil_bell_tweens(
    selector: str,
    t_start: float,
    up_dur: float,
    down_dur: float,
    peak_opacity: float,
    *,
    x_from: float | None = None,
    x_mid: float | None = None,
    x_to: float | None = None,
    y_from: float | None = None,
    y_mid: float | None = None,
    y_to: float | None = None,
    scale_from: float | None = None,
    scale_mid: float | None = None,
    scale_to: float | None = None,
) -> list[str]:
    """Emit a symmetric, seek-safe ``sine.inOut`` bell-curve overlay tween pair."""
    t_mid = round(t_start + up_dur, 2)

    def _props(
        x_val: float | None,
        y_val: float | None,
        scale_val: float | None,
        opacity: float,
        extra: str = "",
    ) -> str:
        parts: list[str] = []
        if x_val is not None:
            parts.append(f"x: {x_val:.0f}")
        if y_val is not None:
            parts.append(f"y: {y_val:.0f}")
        if scale_val is not None:
            parts.append(f"scale: {scale_val:.2f}")
        parts.append(f"opacity: {opacity:.2f}")
        if extra:
            parts.append(extra)
        return "{ " + ", ".join(parts) + " }"

    start_obj = _props(x_from, y_from, scale_from, 0.0)
    mid_from_obj = _props(x_mid, y_mid, scale_mid, peak_opacity)
    mid_to_obj = _props(
        x_mid,
        y_mid,
        scale_mid,
        peak_opacity,
        f'duration: {up_dur:.2f}, ease: "sine.inOut", immediateRender: false',
    )
    end_to_obj = _props(
        x_to,
        y_to,
        scale_to,
        0.0,
        f'duration: {down_dur:.2f}, ease: "sine.inOut", immediateRender: false',
    )

    return [
        f'      tl.fromTo("{selector}", {start_obj}, {mid_to_obj}, {t_start:.2f});',
        f'      tl.fromTo("{selector}", {mid_from_obj}, {end_to_obj}, {t_mid:.2f});',
    ]


def _build_camera_segments(
    total_duration: float,
    beat_dur: float,
    eff_trans: float,
    n_beats: int = PANORAMA_BEATS,
) -> list[tuple[float, float, float, float, str]]:
    """Build C0-continuous ``(t_start, dur, x_from, x_to, ease)`` camera pan segments.

    Each station holds smoothly with a subtle horizontal drift (``±_HOLD_DRIFT_PX``)
    and glides into the next station over ``eff_trans`` using ``power2.inOut``.
    """
    total = max(0.4, float(total_duration))
    half_trans = eff_trans * 0.5
    trans_starts = [
        round(min(max(0.0, idx * beat_dur - half_trans), max(0.0, total - eff_trans)), 2)
        for idx in range(1, n_beats)
    ]

    segments: list[tuple[float, float, float, float, str]] = []
    cur_x = 0.0
    t_cursor = 0.0

    for idx in range(n_beats):
        center_x = -float(idx * PANORAMA_STATION_WIDTH)
        if idx < n_beats - 1:
            t_pan_start = trans_starts[idx]
            hold_end_x = center_x - _HOLD_DRIFT_PX
            hold_dur = round(max(0.05, t_pan_start - t_cursor), 2)
            segments.append((round(t_cursor, 2), hold_dur, round(cur_x, 1), round(hold_end_x, 1), "sine.inOut"))

            next_center_x = -float((idx + 1) * PANORAMA_STATION_WIDTH)
            pan_end_x = next_center_x + _HOLD_DRIFT_PX
            pan_dur = round(max(0.16, eff_trans), 2)
            segments.append((t_pan_start, pan_dur, round(hold_end_x, 1), round(pan_end_x, 1), "power2.inOut"))

            t_cursor = round(t_pan_start + pan_dur, 2)
            cur_x = pan_end_x
        else:
            hold_dur = round(max(0.05, total - t_cursor), 2)
            segments.append((round(t_cursor, 2), hold_dur, round(cur_x, 1), round(center_x, 1), "sine.inOut"))

    return segments


def build_transition_tweens(
    total_duration: float,
    beat_dur: float,
    trans_dur: float,
    *,
    n_beats: int = PANORAMA_BEATS,
    scene_ids: Sequence[str] | None = None,
) -> list[str]:
    """Build deterministic GSAP panoramic camera pan tweens across all unified scenes."""
    active_scenes = tuple(scene_ids) if scene_ids else CLASSIC_SCENE_ORDER[: max(1, int(n_beats))]
    num_beats = len(active_scenes)
    total = max(0.4, float(total_duration))
    b_dur = max(0.4, float(beat_dur))
    eff_trans = round(
        max(0.24, min(float(trans_dur), _MAX_TRANS_DUR, b_dur * _TRANS_BEAT_FRACTION)),
        2,
    )
    half_trans = round(eff_trans * 0.5, 2)
    veil_up = round(max(0.10, eff_trans * 0.50), 2)
    veil_down = round(max(0.10, eff_trans - veil_up), 2)

    segments = _build_camera_segments(total, b_dur, eff_trans, n_beats=num_beats)

    visible_selectors = [f"#{SCENE_SPECS[sid].beat_id}" for sid in active_scenes if sid in SCENE_SPECS]
    if "olive_tree" in active_scenes:
        visible_selectors.append("#sh-beat-5-roots")

    tweens: list[str] = [
        # Ensure all active panoramic beats (and Beat 5 roots when present) stay continuously visible
        f'      tl.set("{", ".join(visible_selectors)}", {{ opacity: 1 }}, 0);',
    ]

    # Gentle opening breath on Beat 1
    intro_dur = round(min(0.85, max(0.20, b_dur * 0.22)), 2)
    tweens.append(
        f'      tl.fromTo("#sh-sky-world", '
        f'{{ scale: 1.03, transformOrigin: "50% 78%" }}, '
        f'{{ scale: 1.0, transformOrigin: "50% 78%", duration: {intro_dur:.2f}, ease: "power2.out" }}, 0);'
    )

    # Seamless C0-continuous horizontal pan for #sh-panorama-cam, #sh-roots-world, and parallax layers
    for seg_idx, (t_s, dur_s, x_from, x_to, ease) in enumerate(segments):
        imm = "" if seg_idx == 0 else ", immediateRender: false"
        tweens.append(
            f'      tl.fromTo("#sh-panorama-cam", '
            f'{{ x: {x_from:.1f} }}, '
            f'{{ x: {x_to:.1f}, duration: {dur_s:.2f}, ease: "{ease}"{imm} }}, {t_s:.2f});'
        )
        tweens.append(
            f'      tl.fromTo("#sh-roots-world", '
            f'{{ x: {x_from:.1f} }}, '
            f'{{ x: {x_to:.1f}, duration: {dur_s:.2f}, ease: "{ease}"{imm} }}, {t_s:.2f});'
        )
        for selector, factor in _PARALLAX_LAYERS:
            px_from = round(x_from * factor, 1)
            px_to = round(x_to * factor, 1)
            tweens.append(
                f'      tl.fromTo("{selector}", '
                f'{{ x: {px_from:.1f} }}, '
                f'{{ x: {px_to:.1f}, duration: {dur_s:.2f}, ease: "{ease}"{imm} }}, {t_s:.2f});'
            )

    # Subtle scene-motivated optical accents matched to each incoming scene
    for boundary_idx in range(1, num_beats):
        incoming_id = active_scenes[boundary_idx]
        spec = SCENE_SPECS.get(incoming_id)
        leak_sel = spec.leak_selector if spec else "#sh-trans-leak-gold"
        leak_peak = 0.28 if incoming_id == "fajr_summit" else 0.24
        mist_peak = 0.22
        t_start = round(
            min(max(0.0, boundary_idx * b_dur - half_trans), max(0.0, total - eff_trans)),
            2,
        )
        tweens.extend(
            _veil_bell_tweens(
                leak_sel,
                t_start,
                veil_up,
                veil_down,
                peak_opacity=leak_peak,
                x_from=420,
                x_mid=0,
                x_to=-420,
                scale_from=0.96,
                scale_mid=1.08,
                scale_to=1.14,
            )
        )
        tweens.extend(
            _veil_bell_tweens(
                "#sh-trans-mist",
                t_start,
                veil_up,
                veil_down,
                peak_opacity=mist_peak,
                x_from=280,
                x_mid=0,
                x_to=-280,
            )
        )
        tweens.extend(
            _veil_bell_tweens(
                "#sh-horizon-burst",
                t_start,
                veil_up,
                veil_down,
                peak_opacity=0.58,
                scale_from=0.72,
                scale_mid=1.15,
                scale_to=0.78,
            )
        )

    return tweens
