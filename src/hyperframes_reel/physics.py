"""Shared biomechanical locomotion, devotional gestures, and physical prop dynamics for Split-Horizon beats.

Every helper produces deterministic GSAP ``fromTo``/``to`` timelines with ``immediateRender: false``
and bounded repeat counts (zero ``repeat: -1``, zero unseeded randomness, zero ``Date.now()``).
All local-origin SVG rotations resolve pivots via ``shLocalOrigin(sel, lx, ly)`` so GSAP's
BBox-relative CSS ``transformOrigin`` locks precisely onto the SVG joint coordinate ``(lx, ly)``.
"""

from __future__ import annotations

import math
import random


def finite_repeat(window_dur: float, half_cycle_dur: float) -> int:
    """Compute a deterministic finite repeat count guaranteed not to overshoot ``window_dur``."""
    if half_cycle_dur <= 0 or window_dur <= half_cycle_dur:
        return 0
    return max(0, math.floor(window_dur / half_cycle_dur) - 1)


def capped_cycle(window_dur: float, ideal_step: float) -> tuple[float, int]:
    """Return ``(step_dur, repeat_count)`` safely bounded inside ``window_dur``."""
    safe_win = max(0.20, float(window_dur))
    step = min(ideal_step, safe_win)
    return round(step, 2), finite_repeat(safe_win, step)


def _lo(target_id: str, lx: float = 0, ly: float = 0) -> str:
    """Return GSAP transformOrigin expression pinned strictly to SVG local coordinate (lx, ly)."""
    return f'shLocalOrigin("#{target_id}", {lx}, {ly})'


def build_walking_kinematics_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    pace: str = "walk",
    wrap_id: str | None = None,
    start_x: float = -24.0,
    end_x: float = 220.0,
    carry_lantern: bool = False,
    facing: str = "right",
) -> str:
    """Full 14-channel bipedal stride (pelvis bob, knee/ankle lag, arm counter-swing, cloak, lantern)."""
    safe_dur = max(0.40, float(dur))
    is_sprint = pace == "sprint"
    # Characters with facing="left" are mirrored cleanly by <g transform="scale(-1, 1)"> around -fig,
    # so all local joint rotations remain canonical forward-right (d = 1 locally).
    _ = facing

    half_step = 0.34 if is_sprint else 0.54
    reps = finite_repeat(safe_dur, half_step)
    bob_step = round(half_step * 0.5, 3)
    bob_reps = finite_repeat(safe_dur, bob_step)

    knee_lag = round(min(safe_dur * 0.12, 0.04 if is_sprint else 0.08), 2)
    knee_reps = finite_repeat(max(0.15, safe_dur - knee_lag), half_step)
    arm_lag = round(min(safe_dur * 0.12, 0.04 if is_sprint else 0.06), 2)
    arm_reps = finite_repeat(max(0.15, safe_dur - arm_lag), half_step)
    head_lag = round(min(safe_dur * 0.10, 0.03 if is_sprint else 0.05), 2)
    head_reps = finite_repeat(max(0.15, safe_dur - head_lag), bob_step)
    cloak_step, cloak_reps = capped_cycle(safe_dur, 0.34 if is_sprint else 0.54)

    # Hidden leg IDs stay tucked inside opacity="0" with tiny ±4° motion; robe-hem carries the glide.
    thigh_amp = 4 if is_sprint else 3
    knee_min = 0
    knee_max = 4
    foot_min = -3
    foot_max = 3
    torso_a = 2.5 if is_sprint else 1.5
    torso_b = 5.0 if is_sprint else 3.2
    head_a = -3.5 if is_sprint else -2.0
    head_b = -1.0 if is_sprint else 0.5
    bob_y = -5.5 if is_sprint else -3.5
    cloak_rot_a, cloak_rot_b = (3.0, 8.5) if is_sprint else (1.5, 5.5)
    cloak_skew_a, cloak_skew_b = (1.5, 4.5) if is_sprint else (1.0, 3.0)
    hem_skew_a, hem_skew_b = (-5.0, 6.0) if is_sprint else (-3.0, 4.0)
    arm_l_amp = 20 if is_sprint else 14
    forearm_l_a, forearm_l_b = (-34, -14) if is_sprint else (-24, -10)

    lines: list[str] = []
    if wrap_id:
        lines.append(
            f'      tl.fromTo("#{wrap_id}", {{ x: {start_x:.1f} }}, '
            f'{{ x: {end_x:.1f}, duration: {safe_dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});'
        )

    lines.extend([
        f'      tl.fromTo("#{prefix}-fig", {{ y: 0.5 }}, {{ y: {bob_y:.1f}, duration: {bob_step:.3f}, repeat: {bob_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-shadow", {{ scaleX: 1.04, opacity: 0.66, transformOrigin: "50% 50%" }}, {{ scaleX: {0.88 if is_sprint else 0.92:.2f}, opacity: 0.46, transformOrigin: "50% 50%", duration: {bob_step:.3f}, repeat: {bob_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-pelvis", {{ rotation: -1.0, transformOrigin: {_lo(f"{prefix}-pelvis")} }}, {{ rotation: 1.0, transformOrigin: {_lo(f"{prefix}-pelvis")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-torso", {{ rotation: {torso_a:.1f}, transformOrigin: {_lo(f"{prefix}-torso")} }}, {{ rotation: {torso_b:.1f}, transformOrigin: {_lo(f"{prefix}-torso")}, duration: {bob_step:.3f}, repeat: {bob_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-cloak", {{ rotation: {cloak_rot_a:.1f}, skewX: {cloak_skew_a:.1f}, transformOrigin: {_lo(f"{prefix}-cloak")} }}, {{ rotation: {cloak_rot_b:.1f}, skewX: {cloak_skew_b:.1f}, transformOrigin: {_lo(f"{prefix}-cloak")}, duration: {cloak_step:.2f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-robe-hem", {{ skewX: {hem_skew_a:.1f}, transformOrigin: {_lo(f"{prefix}-robe-hem")} }}, {{ skewX: {hem_skew_b:.1f}, transformOrigin: {_lo(f"{prefix}-robe-hem")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-head", {{ rotation: {head_a:.1f}, transformOrigin: {_lo(f"{prefix}-head", 0, -2)} }}, {{ rotation: {head_b:.1f}, transformOrigin: {_lo(f"{prefix}-head", 0, -2)}, duration: {bob_step:.3f}, repeat: {head_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + head_lag:.2f});',
        f'      tl.fromTo("#{prefix}-thigh-l", {{ rotation: {-thigh_amp}, transformOrigin: {_lo(f"{prefix}-thigh-l")} }}, {{ rotation: {thigh_amp}, transformOrigin: {_lo(f"{prefix}-thigh-l")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-thigh-r", {{ rotation: {thigh_amp}, transformOrigin: {_lo(f"{prefix}-thigh-r")} }}, {{ rotation: {-thigh_amp}, transformOrigin: {_lo(f"{prefix}-thigh-r")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-shin-l", {{ rotation: {knee_min}, transformOrigin: {_lo(f"{prefix}-shin-l")} }}, {{ rotation: {knee_max}, transformOrigin: {_lo(f"{prefix}-shin-l")}, duration: {half_step:.2f}, repeat: {knee_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + knee_lag:.2f});',
        f'      tl.fromTo("#{prefix}-shin-r", {{ rotation: {knee_max}, transformOrigin: {_lo(f"{prefix}-shin-r")} }}, {{ rotation: {knee_min}, transformOrigin: {_lo(f"{prefix}-shin-r")}, duration: {half_step:.2f}, repeat: {knee_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + knee_lag:.2f});',
        f'      tl.fromTo("#{prefix}-foot-l", {{ rotation: {foot_min}, transformOrigin: {_lo(f"{prefix}-foot-l")} }}, {{ rotation: {foot_max}, transformOrigin: {_lo(f"{prefix}-foot-l")}, duration: {half_step:.2f}, repeat: {knee_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + knee_lag:.2f});',
        f'      tl.fromTo("#{prefix}-foot-r", {{ rotation: {foot_max}, transformOrigin: {_lo(f"{prefix}-foot-r")} }}, {{ rotation: {foot_min}, transformOrigin: {_lo(f"{prefix}-foot-r")}, duration: {half_step:.2f}, repeat: {knee_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + knee_lag:.2f});',
        f'      tl.fromTo("#{prefix}-arm-l", {{ rotation: {arm_l_amp}, transformOrigin: {_lo(f"{prefix}-arm-l")} }}, {{ rotation: {-arm_l_amp}, transformOrigin: {_lo(f"{prefix}-arm-l")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-forearm-l", {{ rotation: {forearm_l_a}, transformOrigin: {_lo(f"{prefix}-forearm-l")} }}, {{ rotation: {forearm_l_b}, transformOrigin: {_lo(f"{prefix}-forearm-l")}, duration: {half_step:.2f}, repeat: {arm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_lag:.2f});',
    ])

    if carry_lantern:
        lantern_lag = round(min(safe_dur * 0.16, 0.10), 2)
        lantern_reps = finite_repeat(max(0.2, safe_dur - lantern_lag), half_step)
        fl_step, fl_reps = capped_cycle(safe_dur, 0.36 if is_sprint else 0.42)
        arm_r_a, arm_r_b = (-34, -26) if is_sprint else (-32, -24)
        fa_r_a, fa_r_b = (-48, -56) if is_sprint else (-44, -52)
        lan_a, lan_b = (68, 84) if is_sprint else (64, 78)
        lines.extend([
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: {arm_r_a}, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {arm_r_b}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: {fa_r_a}, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {fa_r_b}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {half_step:.2f}, repeat: {arm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_lag:.2f});',
            f'      tl.fromTo("#{prefix}-lantern-wrap", {{ rotation: {lan_a}, transformOrigin: {_lo(f"{prefix}-lantern-wrap")} }}, {{ rotation: {lan_b}, transformOrigin: {_lo(f"{prefix}-lantern-wrap")}, duration: {half_step:.2f}, repeat: {lantern_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + lantern_lag:.2f});',
            f'      tl.fromTo("#{prefix}-lantern-halo", {{ scale: 0.90, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.88, transformOrigin: "50% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-lantern-core", {{ opacity: 0.82 }}, {{ opacity: 1.0, duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        ])
    else:
        lines.extend([
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: {-arm_l_amp}, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {arm_l_amp}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {half_step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: {forearm_l_b}, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {forearm_l_a}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {half_step:.2f}, repeat: {arm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_lag:.2f});',
        ])

    return "\n".join(lines)


def build_standing_gesture_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    gesture: str = "gaze",
    facing: str = "right",
    carry_lantern: bool = False,
) -> str:
    """Breathing, subtle cloak wind sway, head elevation, and natural reverent arm gestures."""
    safe_dur = max(0.40, float(dur))
    d = 1 if facing == "right" else -1
    b_step, b_reps = capped_cycle(safe_dur, 2.15)
    c_step, c_reps = capped_cycle(safe_dur, 2.60)
    g_dur = round(min(1.85, safe_dur * 0.45), 2)
    head_t = round(t0 + min(0.35, safe_dur * 0.14), 2)

    lines = [
        f'      tl.fromTo("#{prefix}-breath", {{ y: 0, scaleY: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.6, scaleY: 1.024, transformOrigin: "50% 100%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-cloak", {{ rotation: {1.5 * d:.1f}, skewX: {1.5 * d:.1f}, transformOrigin: "80% 0%" }}, {{ rotation: {8.0 * d:.1f}, skewX: {5.5 * d:.1f}, transformOrigin: "80% 0%", duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
    ]

    if gesture == "dua":
        lines.extend([
            f'      tl.fromTo("#{prefix}-head", {{ rotation: {3 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {-10 * d}, transformOrigin: "50% 100%", duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {head_t:.2f});',
            f'      tl.fromTo("#{prefix}-arm-l", {{ rotation: 6, transformOrigin: {_lo(f"{prefix}-arm-l")} }}, {{ rotation: {-46 * d}, transformOrigin: {_lo(f"{prefix}-arm-l")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.10:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-l", {{ rotation: -12, transformOrigin: {_lo(f"{prefix}-forearm-l")} }}, {{ rotation: {-48 * d}, transformOrigin: {_lo(f"{prefix}-forearm-l")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.14:.2f});',
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: -6, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-56 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.12:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: -10, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {-44 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.16:.2f});',
        ])
    elif gesture == "heart":
        lines.extend([
            f'      tl.fromTo("#{prefix}-head", {{ rotation: {-2 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {8 * d}, transformOrigin: "50% 100%", duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {head_t:.2f});',
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: -6, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-34 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.10:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: -12, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {-88 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.14:.2f});',
            f'      tl.fromTo("#{prefix}-arm-l", {{ rotation: 4, transformOrigin: {_lo(f"{prefix}-arm-l")} }}, {{ rotation: {-20 * d}, transformOrigin: {_lo(f"{prefix}-arm-l")}, duration: {g_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.12:.2f});',
        ])
    elif gesture in ("extend", "lantern"):
        lines.extend([
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: {-14 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-56 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: {-18 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {-26 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.12:.2f});',
            f'      tl.fromTo("#{prefix}-arm-l", {{ rotation: 4, transformOrigin: {_lo(f"{prefix}-arm-l")} }}, {{ rotation: {12 * d}, transformOrigin: {_lo(f"{prefix}-arm-l")}, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        ])
    else:  # "gaze"
        lines.extend([
            f'      tl.fromTo("#{prefix}-head", {{ rotation: {4 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {-9 * d}, transformOrigin: "50% 100%", duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {head_t:.2f});',
            f'      tl.fromTo("#{prefix}-torso", {{ rotation: {0.5 * d:.1f}, transformOrigin: "50% 100%" }}, {{ rotation: {-3.0 * d:.1f}, transformOrigin: "50% 100%", duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: {-4 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-18 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: {-8 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {-26 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        ])

    if carry_lantern:
        fl_step, fl_reps = capped_cycle(safe_dur, 0.55)
        l_target = 82 * d if gesture in ("extend", "lantern") else 22 * d
        lines.extend([
            f'      tl.fromTo("#{prefix}-lantern-wrap", {{ rotation: {l_target - 5 * d}, transformOrigin: {_lo(f"{prefix}-lantern-wrap")} }}, {{ rotation: {l_target + 5 * d}, transformOrigin: {_lo(f"{prefix}-lantern-wrap")}, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-lantern-halo", {{ scale: 0.90, opacity: 0.54, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.88, transformOrigin: "50% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-lantern-core", {{ opacity: 0.80 }}, {{ opacity: 1.0, duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        ])

    return "\n".join(lines)


def build_kneeling_devotion_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    sway: str = "dua",
    facing: str = "right",
) -> str:
    """Devotional kneeling animation: breath expansion, cloak drape, and dua/recite/sujood cadence."""
    safe_dur = max(0.40, float(dur))
    d = 1 if facing == "right" else -1
    b_step, b_reps = capped_cycle(safe_dur, 2.25)
    g_dur = round(min(1.90, safe_dur * 0.45), 2)

    lines = [
        f'      tl.fromTo("#{prefix}-breath", {{ y: 0, scaleY: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.2, scaleY: 1.022, transformOrigin: "50% 100%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#{prefix}-cloak", {{ rotation: {1 * d}, transformOrigin: "80% 0%" }}, {{ rotation: {5 * d}, transformOrigin: "80% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
    ]

    if sway == "sujood":
        lines.extend([
            f'      tl.fromTo("#{prefix}-torso", {{ rotation: {4 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {24 * d}, transformOrigin: "50% 100%", duration: {g_dur:.2f}, ease: "power2.inOut", immediateRender: false }}, {t0 + 0.12:.2f});',
            f'      tl.fromTo("#{prefix}-head", {{ rotation: {2 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {14 * d}, transformOrigin: "50% 100%", duration: {g_dur:.2f}, ease: "power2.inOut", immediateRender: false }}, {t0 + 0.16:.2f});',
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: {-10 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-64 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.14:.2f});',
        ])
    elif sway == "recite":
        lines.extend([
            f'      tl.fromTo("#{prefix}-torso", {{ rotation: {1 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {7 * d}, transformOrigin: "50% 100%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-head", {{ rotation: {4 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {12 * d}, transformOrigin: "50% 100%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.10:.2f});',
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: {-22 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-36 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.10:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: {-42 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {-56 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.12:.2f});',
        ])
    else:  # "dua"
        lines.extend([
            f'      tl.fromTo("#{prefix}-head", {{ rotation: {4 * d}, transformOrigin: "50% 100%" }}, {{ rotation: {-8 * d}, transformOrigin: "50% 100%", duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.12:.2f});',
            f'      tl.fromTo("#{prefix}-arm-l", {{ rotation: 6, transformOrigin: {_lo(f"{prefix}-arm-l")} }}, {{ rotation: {-42 * d}, transformOrigin: {_lo(f"{prefix}-arm-l")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.10:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-l", {{ rotation: -16, transformOrigin: {_lo(f"{prefix}-forearm-l")} }}, {{ rotation: {-48 * d}, transformOrigin: {_lo(f"{prefix}-forearm-l")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.14:.2f});',
            f'      tl.fromTo("#{prefix}-arm-r", {{ rotation: -6, transformOrigin: {_lo(f"{prefix}-arm-r")} }}, {{ rotation: {-50 * d}, transformOrigin: {_lo(f"{prefix}-arm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.12:.2f});',
            f'      tl.fromTo("#{prefix}-forearm-r", {{ rotation: -14, transformOrigin: {_lo(f"{prefix}-forearm-r")} }}, {{ rotation: {-46 * d}, transformOrigin: {_lo(f"{prefix}-forearm-r")}, duration: {g_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.16:.2f});',
        ])

    return "\n".join(lines)


def build_pendulum_lantern_tweens(
    lantern_id: str,
    t0: float,
    dur: float,
    *,
    amplitude: float = 3.2,
    phase_offset: float = 0.0,
) -> str:
    """Swaying brass hanging lantern pendulum with independent body counter-sway & flame shimmer."""
    step, reps = capped_cycle(dur, 2.35)
    body_lag = round(min(dur * 0.18, 0.22), 2)
    body_reps = finite_repeat(max(0.2, dur - body_lag), step)
    fl_step, fl_reps = capped_cycle(dur, 0.72)
    start_t = round(t0 + min(dur * 0.2, phase_offset), 2)
    return "\n".join([
        f'      tl.fromTo("#{lantern_id}", {{ rotation: {-amplitude:.1f}, transformOrigin: "50% 0%" }}, {{ rotation: {amplitude:.1f}, transformOrigin: "50% 0%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {start_t:.2f});',
        f'      tl.fromTo("#{lantern_id}-body", {{ rotation: {amplitude * 0.55:.1f}, transformOrigin: "50% 0%" }}, {{ rotation: {-amplitude * 0.55:.1f}, transformOrigin: "50% 0%", duration: {step:.2f}, repeat: {body_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {min(t0 + dur - 0.15, start_t + body_lag):.2f});',
        f'      tl.fromTo("#{lantern_id}-halo", {{ scale: 0.88, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.86, transformOrigin: "50% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {start_t:.2f});',
        f'      tl.fromTo("#{lantern_id}-flame", {{ scaleY: 0.86, opacity: 0.82, transformOrigin: "50% 100%" }}, {{ scaleY: 1.18, opacity: 1.0, transformOrigin: "50% 100%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {start_t:.2f});',
    ])


def build_floating_motes(
    prefix: str,
    t0: float,
    dur: float,
    *,
    seed: int,
    count: int = 16,
    x_min: int = 120,
    x_max: int = 960,
    y_min: int = 380,
    y_max: int = 1010,
    palette: tuple[str, ...] = ("#fffbeb", "#ffe5a3", "#99f6e4"),
    rise: float = 48.0,
) -> tuple[str, str]:
    """Generate deterministic floating bokeh light motes with buoyant vertical + horizontal sway."""
    rng = random.Random(seed)
    svg_lines: list[str] = []
    tw_lines: list[str] = []
    safe_dur = max(0.35, float(dur))
    for i in range(count):
        cx = rng.randint(x_min, x_max)
        cy = rng.randint(y_min, y_max)
        r = round(rng.uniform(1.6, 4.4), 1)
        fill = palette[i % len(palette)]
        blur = ' filter="url(#sh-bokeh-blur)"' if i % 4 == 0 else ""
        svg_lines.append(
            f'<circle id="{prefix}-mt-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="0.56"{blur}/>'
        )
        sway = (-1 if i % 2 == 0 else 1) * rng.randint(10, 26)
        lift = round(rise + (i % 5) * 14.0, 1)
        step, reps = capped_cycle(safe_dur, 1.45 + (i % 4) * 0.28)
        delay = round(min(safe_dur * 0.22, (i % 6) * 0.11), 2)
        tw_lines.append(
            f'      tl.fromTo("#{prefix}-mt-{i}", {{ x: {-sway * 0.5:.1f}, y: 16, opacity: 0.18 }}, '
            f'{{ x: {sway:.1f}, y: -{lift:.1f}, opacity: 0.94, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )
    return "".join(svg_lines), "\n".join(tw_lines)


def build_ripple_rings_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    count: int = 3,
    ideal_step: float = 1.85,
    max_scale: float = 1.85,
) -> str:
    """Expanding circular/elliptical surface ripples decaying smoothly to zero opacity."""
    step, reps = capped_cycle(dur, ideal_step)
    return "\n".join(
        f'      tl.fromTo("#{prefix}-rip-{i}", {{ scale: 0.58, opacity: 0.72, transformOrigin: "50% 50%" }}, '
        f'{{ scale: {max_scale:.2f}, opacity: 0.0, transformOrigin: "50% 50%", duration: {step:.2f}, repeat: {reps}, ease: "power1.out", immediateRender: false }}, {t0 + i * 0.36:.2f});'
        for i in range(count)
    )


def build_astrolabe_ticks_svg(
    cx: float,
    cy: float,
    radius: float,
    *,
    step_deg: int = 15,
    start_deg: int = 0,
    end_deg: int = 360,
    color: str = "#f4c465",
    opacity: float = 0.45,
) -> str:
    """Engraved celestial astrolabe / balance scale degree tick marks."""
    ticks: list[str] = []
    for idx, deg in enumerate(range(start_deg, end_deg, step_deg)):
        rad = math.radians(deg)
        major = idx % 3 == 0
        inner_r = radius - (14.0 if major else 7.0)
        x1 = cx + math.cos(rad) * inner_r
        y1 = cy + math.sin(rad) * inner_r
        x2 = cx + math.cos(rad) * radius
        y2 = cy + math.sin(rad) * radius
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{2.0 if major else 1.1}" opacity="{opacity if major else opacity * 0.65:.2f}" stroke-linecap="round"/>'
        )
    return "".join(ticks)


def build_islamic_arch_svg(
    cx: float,
    base_y: float,
    half_w: float,
    height: float,
    *,
    stroke: str = "#f4c465",
    fill: str = "#091322",
    stroke_width: float = 2.0,
    opacity: float = 0.88,
) -> str:
    """Layered pointed Islamic horseshoe/ogee sanctuary arch with nested inner trim."""
    shoulder_y = base_y - height * 0.56
    apex_y = base_y - height
    outer = (
        f"M{cx - half_w:.1f} {base_y:.1f} L{cx - half_w:.1f} {shoulder_y:.1f} "
        f"C{cx - half_w:.1f} {apex_y + height * 0.14:.1f} {cx - half_w * 0.35:.1f} {apex_y + 18:.1f} {cx:.1f} {apex_y:.1f} "
        f"C{cx + half_w * 0.35:.1f} {apex_y + 18:.1f} {cx + half_w:.1f} {apex_y + height * 0.14:.1f} {cx + half_w:.1f} {shoulder_y:.1f} "
        f"L{cx + half_w:.1f} {base_y:.1f}"
    )
    in_w = half_w * 0.88
    in_h = height * 0.90
    in_sh = base_y - in_h * 0.56
    in_ap = base_y - in_h
    inner = (
        f"M{cx - in_w:.1f} {base_y:.1f} L{cx - in_w:.1f} {in_sh:.1f} "
        f"C{cx - in_w:.1f} {in_ap + in_h * 0.14:.1f} {cx - in_w * 0.35:.1f} {in_ap + 15:.1f} {cx:.1f} {in_ap:.1f} "
        f"C{cx + in_w * 0.35:.1f} {in_ap + 15:.1f} {cx + in_w:.1f} {in_ap + in_h * 0.14:.1f} {cx + in_w:.1f} {in_sh:.1f} "
        f"L{cx + in_w:.1f} {base_y:.1f}"
    )
    return (
        f'<path d="{outer}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}" opacity="{opacity}"/>'
        f'<path d="{inner}" fill="none" stroke="{stroke}" stroke-width="{stroke_width * 0.55:.1f}" opacity="{opacity * 0.52:.2f}"/>'
    )


def build_vessel_buoyancy_tweens(
    vessel_id: str,
    t0: float,
    dur: float,
    *,
    waterline_lx: float = 0.0,
    waterline_ly: float = 16.0,
    heave_px: float = 9.0,
    pitch_deg: float = 2.6,
    period_s: float = 2.40,
    drift_x: float = 0.0,
    sail_id: str | None = None,
    reflection_id: str | None = None,
    lantern_id: str | None = None,
    shadow_id: str | None = None,
) -> str:
    """Coupled hydrodynamic heave/pitch around the waterline metacenter with phase-lagged secondary motion.

    Expected SVG element IDs:
      - ``#{vessel_id}``: hull group (zero inline transform; pivoted at local ``(waterline_lx, waterline_ly)``)
      - ``#{sail_id}`` (optional): billowing lateen sail group/path anchored along its left luff edge
      - ``#{reflection_id}`` (optional): inverted water-mirror reflection group (sibling of hull below waterline)
      - ``#{lantern_id}`` (optional): hanging deck/stern lantern group wrapped in a static outer translate
      - ``#{shadow_id}`` (optional): keel/hull ambient-occlusion shadow ellipse on the waterline
    """
    safe_dur = max(0.40, float(dur))
    half_period = max(0.35, float(period_s) * 0.5)
    step, reps = capped_cycle(safe_dur, half_period)
    origin = _lo(vessel_id, waterline_lx, waterline_ly)

    lines: list[str] = []
    if drift_x != 0.0:
        dx_half = drift_x * 0.5
        lines.append(
            f'      tl.fromTo("#{vessel_id}", {{ x: {-dx_half:.1f} }}, '
            f'{{ x: {dx_half:.1f}, duration: {safe_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
        )
        if reflection_id:
            lines.append(
                f'      tl.fromTo("#{reflection_id}", {{ x: {-dx_half:.1f} }}, '
                f'{{ x: {dx_half:.1f}, duration: {safe_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
            )
        if shadow_id:
            lines.append(
                f'      tl.fromTo("#{shadow_id}", {{ x: {-dx_half:.1f} }}, '
                f'{{ x: {dx_half:.1f}, duration: {safe_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
            )

    # Primary hull buoyancy: trough-down (frame A) -> crest-up (frame B) around metacenter pivot
    lines.append(
        f'      tl.fromTo("#{vessel_id}", '
        f'{{ y: {heave_px:.1f}, rotation: {-pitch_deg:.2f}, transformOrigin: {origin} }}, '
        f'{{ y: {-heave_px:.1f}, rotation: {pitch_deg:.2f}, transformOrigin: {origin}, '
        f'duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
    )

    if sail_id:
        sail_lag = round(min(safe_dur * 0.14, 0.16), 2)
        sail_reps = finite_repeat(max(0.20, safe_dur - sail_lag), step)
        lines.append(
            f'      tl.fromTo("#{sail_id}", '
            f'{{ scaleX: 0.91, skewX: -2.4, transformOrigin: "0% 50%" }}, '
            f'{{ scaleX: 1.11, skewX: 3.0, transformOrigin: "0% 50%", '
            f'duration: {step:.2f}, repeat: {sail_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, '
            f'{t0 + sail_lag:.2f});'
        )

    if lantern_id:
        lan_lag = round(min(safe_dur * 0.18, 0.22), 2)
        lan_reps = finite_repeat(max(0.20, safe_dur - lan_lag), step)
        counter_deg = max(2.2, min(14.0, pitch_deg * 1.65))
        lines.append(
            f'      tl.fromTo("#{lantern_id}", '
            f'{{ rotation: {counter_deg:.2f}, transformOrigin: "50% 0%" }}, '
            f'{{ rotation: {-counter_deg:.2f}, transformOrigin: "50% 0%", '
            f'duration: {step:.2f}, repeat: {lan_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, '
            f'{t0 + lan_lag:.2f});'
        )

    if reflection_id:
        refl_lag = round(min(safe_dur * 0.10, 0.08), 2)
        refl_reps = finite_repeat(max(0.20, safe_dur - refl_lag), step)
        refl_heave = round(heave_px * 0.48, 1)
        lines.append(
            f'      tl.fromTo("#{reflection_id}", '
            f'{{ y: {-refl_heave:.1f}, scaleY: 0.94, skewX: -3.2, opacity: 0.36, transformOrigin: "50% 0%" }}, '
            f'{{ y: {refl_heave:.1f}, scaleY: 1.07, skewX: 3.2, opacity: 0.22, transformOrigin: "50% 0%", '
            f'duration: {step:.2f}, repeat: {refl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, '
            f'{t0 + refl_lag:.2f});'
        )

    if shadow_id:
        # Hull down -> tighter/darker AO shadow; hull up -> wider/dimmer AO shadow
        lines.append(
            f'      tl.fromTo("#{shadow_id}", '
            f'{{ scaleX: 0.92, opacity: 0.74, transformOrigin: "50% 50%" }}, '
            f'{{ scaleX: 1.08, opacity: 0.44, transformOrigin: "50% 50%", '
            f'duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, '
            f'{t0:.2f});'
        )

    return "\n".join(lines)


def build_rain_sheet_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    count: int = 18,
    fall_y: float = 120.0,
    slant_x: float = -26.0,
    period_s: float = 0.95,
) -> str:
    """Two-plane gravity-angled rain streaks: far plane slower/dimmer, near plane faster/brighter.

    Expected SVG element IDs: ``#{prefix}-rain-{i}`` for ``i`` in ``range(count)``.
    Even indices animate as the far depth plane; odd indices animate as the near depth plane.
    """
    safe_dur = max(0.35, float(dur))
    base_period = max(0.30, float(period_s))
    lines: list[str] = []
    for i in range(max(0, int(count))):
        is_near = (i % 2) == 1
        ideal = base_period * (0.82 if is_near else 1.24)
        step, reps = capped_cycle(safe_dur, ideal)
        delay = round(min(safe_dur * 0.34, (i % 6) * (step / 6.0)), 2)
        rem_dur = max(0.20, safe_dur - delay)
        adj_reps = finite_repeat(rem_dur, step)
        dx = slant_x if is_near else slant_x * 0.76
        dy_from = -fall_y * (0.20 if is_near else 0.14)
        dy_to = fall_y * (1.00 if is_near else 0.80)
        op_from = 0.76 if is_near else 0.38
        op_to = 0.16 if is_near else 0.08
        lines.append(
            f'      tl.fromTo("#{prefix}-rain-{i}", '
            f'{{ x: 0, y: {dy_from:.1f}, opacity: {op_from:.2f} }}, '
            f'{{ x: {dx:.1f}, y: {dy_to:.1f}, opacity: {op_to:.2f}, '
            f'duration: {step:.2f}, repeat: {adj_reps}, ease: "none", immediateRender: false }}, '
            f'{t0 + delay:.2f});'
        )
    return "\n".join(lines)


def build_spray_burst_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    count: int = 8,
    lift_y: float = -28.0,
    spread_x: float = 24.0,
    period_s: float = 1.40,
) -> str:
    """Ballistic arcing water-spray droplets lifting with ``power1.out`` deceleration and fade.

    Expected SVG element IDs: ``#{prefix}-spray-{i}`` for ``i`` in ``range(count)``.
    """
    safe_dur = max(0.35, float(dur))
    n = max(0, int(count))
    lines: list[str] = []
    for i in range(n):
        ideal = max(0.35, float(period_s) * (0.88 + 0.14 * (i % 3)))
        step, _ = capped_cycle(safe_dur, ideal)
        delay = round(min(safe_dur * 0.36, (i % 5) * (step / 5.0)), 2)
        adj_reps = finite_repeat(max(0.20, safe_dur - delay), step)
        frac = ((i / (n - 1)) * 2.0 - 1.0) if n > 1 else 0.0
        dx = frac * spread_x * (0.76 + 0.24 * (i % 2))
        dy = lift_y * (0.72 + 0.38 * (1.0 - abs(frac) * 0.65))
        lines.append(
            f'      tl.fromTo("#{prefix}-spray-{i}", '
            f'{{ x: 0, y: 0, scale: 0.72, opacity: 0.88, transformOrigin: "50% 50%" }}, '
            f'{{ x: {dx:.1f}, y: {dy:.1f}, scale: 1.18, opacity: 0.0, transformOrigin: "50% 50%", '
            f'duration: {step:.2f}, repeat: {adj_reps}, ease: "power1.out", immediateRender: false }}, '
            f'{t0 + delay:.2f});'
        )
    return "\n".join(lines)


def build_shadow_pulse_tweens(
    shadow_id: str,
    t0: float,
    dur: float,
    *,
    period_s: float = 2.40,
    shift_x: float = 3.0,
    min_opacity: float = 0.48,
    max_opacity: float = 0.78,
    skew_deg: float = 2.0,
) -> str:
    """Sync a cast ground shadow's offset, skew, and opacity to swaying light sources or canopies.

    Expected SVG element ID: ``#{shadow_id}`` (cast shadow path or AO ellipse).
    """
    safe_dur = max(0.35, float(dur))
    half_period = max(0.35, float(period_s) * 0.5)
    step, reps = capped_cycle(safe_dur, half_period)
    return (
        f'      tl.fromTo("#{shadow_id}", '
        f'{{ x: {-shift_x:.1f}, skewX: {-skew_deg:.2f}, scaleX: 0.96, opacity: {max_opacity:.2f}, transformOrigin: "50% 50%" }}, '
        f'{{ x: {shift_x:.1f}, skewX: {skew_deg:.2f}, scaleX: 1.04, opacity: {min_opacity:.2f}, transformOrigin: "50% 50%", '
        f'duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, '
        f'{t0:.2f});'
    )
