"""Richly detailed late-act Split-Horizon beats (Beats 4, 5, and 6).

Beat 4 — Sanctuary of Sakinah: Sacred Islamic geometric protective dome with
  muqarnas lattice ribs, dual counter-rotating astrolabe halos, reflective water
  pool with concentric ripples, 28 rising turquoise fireflies, and an articulated
  traveler bringing both hands peacefully to their heart in stillness.
Beat 5 — The Ancient Olive/Sidr Tree & Deep Roots: Sculpted gnarled organic tree
  with curving trunk, 6 primary boughs, 12 secondary twigs, 28 layered botanical
  foliage clusters swaying in the breeze, 18 drifting luminous leaves, AND a wide
  subterranean network of 7 primary roots + 14 braided rootlets with pulsing golden
  sap below the horizon — while the traveler steps forward and reaches out to touch
  the living trunk.
Beat 6 — Fajr Dawn Summit: Multi-layered mountain ranges, golden sun cresting the
  ridge with 9 fanning crepuscular rays, drifting dawn clouds, a flock of 7 animated
  flapping birds soaring across the sunrise, 20 rising light shards, 10 morning stars,
  wind-swept hilltop grass, the traveler's resting brass lantern (callback to Beat 2),
  and dual-arm Fajr supplication.
"""

from __future__ import annotations

import math
import random

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y
from src.hyperframes_reel.characters import build_articulated_figure


def _finite_repeat(window_dur: float, half_cycle_dur: float) -> int:
    """Compute a deterministic finite repeat count that never overshoots window_dur."""
    if half_cycle_dur <= 0 or window_dur <= half_cycle_dur:
        return 0
    return max(0, math.floor(window_dur / half_cycle_dur) - 1)


def _capped_cycle(window_dur: float, ideal_step: float) -> tuple[float, int]:
    """Return ``(step_dur, repeat_count)`` guaranteed to fit inside ``window_dur``."""
    safe_win = max(0.20, float(window_dur))
    step = min(ideal_step, safe_win)
    return round(step, 2), _finite_repeat(safe_win, step)


def build_beat_4_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 4: Sanctuary of Sakinah — sacred geometric dome, astrolabe rings, water ripples, 28 fireflies, heart gesture."""
    rng = random.Random(404)
    mote_palette = ("#ccfbf1", "#99f6e4", "#5eead4", "#bae6fd", "#ffe5a3")

    orbs_svg_lines: list[str] = []
    orb_tweens_lines: list[str] = []
    for i in range(28):
        angle = rng.uniform(-math.pi * 0.94, -math.pi * 0.06)
        radius = rng.uniform(50.0, 265.0)
        cx = round(540.0 + math.cos(angle) * radius, 1)
        cy = round(STAGE_GROUND_Y - 8.0 + math.sin(angle) * radius, 1)
        r = round(rng.uniform(2.2, 6.2), 1)
        fill = mote_palette[i % len(mote_palette)]
        base_op = round(rng.uniform(0.42, 0.88), 2)
        glow_attr = ' filter="url(#sh-bokeh-blur)"' if i % 4 == 0 else ""

        orbs_svg_lines.append(
            f'            <g id="sh-b4-orb-w-{i}">'
            f'<circle id="sh-b4-orb-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="{base_op}"{glow_attr}/>'
            f"</g>"
        )

        drift_offset = round(min(dur * 0.25, (i % 7) * 0.10), 2)
        drift_win = max(0.35, round(dur - drift_offset, 2))
        rise_y = round(38.0 + (i % 5) * 20.0 + rng.uniform(0.0, 16.0), 1)
        sway_x = round((-1 if i % 2 == 0 else 1) * (12.0 + (i % 4) * 7.0), 1)
        twinkle_step, twinkle_reps = _capped_cycle(drift_win, 1.30 + (i % 4) * 0.26)

        orb_tweens_lines.append(
            f'      tl.fromTo("#sh-b4-orb-{i}", {{ x: 0, y: 18 }}, '
            f'{{ x: {sway_x}, y: -{rise_y}, duration: {drift_win:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + drift_offset:.2f});'
        )
        orb_tweens_lines.append(
            f'      tl.fromTo("#sh-b4-orb-w-{i}", {{ opacity: 0.24, scale: 0.70, transformOrigin: "50% 50%" }}, '
            f'{{ opacity: 0.98, scale: 1.24, transformOrigin: "50% 50%", duration: {twinkle_step:.2f}, repeat: {twinkle_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + drift_offset:.2f});'
        )

    # Astrolabe tick marks around the sacred dome perimeter
    ticks_svg_lines: list[str] = []
    for deg in range(-170, -5, 15):
        rad = math.radians(deg)
        x1 = 540.0 + math.cos(rad) * 246.0
        y1 = STAGE_GROUND_Y + math.sin(rad) * 246.0
        x2 = 540.0 + math.cos(rad) * 260.0
        y2 = STAGE_GROUND_Y + math.sin(rad) * 260.0
        ticks_svg_lines.append(
            f'              <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#99f6e4" stroke-width="1.6" stroke-linecap="round" opacity="0.52"/>'
        )

    orbs_svg = "\n".join(orbs_svg_lines)
    orb_tweens = "\n".join(orb_tweens_lines)
    ticks_svg = "\n".join(ticks_svg_lines)

    gy = STAGE_GROUND_Y
    markup = f"""
          <!-- Beat 4: Sanctuary of Sakinah — sacred Islamic geometric dome, astrolabe rings, reflective water ripples, 28 fireflies -->
          <g id="sh-beat-4" opacity="0">
            <defs>
              <radialGradient id="sh-b4-dome-fill" cx="50%" cy="82%" r="68%">
                <stop offset="0%" stop-color="#5eead4" stop-opacity="0.24"/>
                <stop offset="55%" stop-color="#0f766e" stop-opacity="0.14"/>
                <stop offset="100%" stop-color="#99f6e4" stop-opacity="0.30"/>
              </radialGradient>
              <linearGradient id="sh-b4-rim-shimmer" x1="0%" y1="50%" x2="100%" y2="50%">
                <stop offset="0%" stop-color="#5eead4" stop-opacity="0.15"/>
                <stop offset="50%" stop-color="#ecfeff" stop-opacity="0.98"/>
                <stop offset="100%" stop-color="#99f6e4" stop-opacity="0.15"/>
              </linearGradient>
              <radialGradient id="sh-b4-ground-pool-grad" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#99f6e4" stop-opacity="0.52"/>
                <stop offset="58%" stop-color="#2dd4bf" stop-opacity="0.20"/>
                <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
              </radialGradient>
            </defs>

            <!-- Framing distant misty mountain shoreline enclosing the still lake -->
            <path d="M0 1094 L0 955 Q130 925 265 985 Q380 1028 540 1035 Q700 1028 815 985 Q950 925 1080 955 L1080 1094 Z"
                  fill="#07131e" opacity="0.86"/>
            <rect x="0" y="{gy - 8}" width="1080" height="42" fill="#050d16" opacity="0.92"/>

            <!-- Soft celestial cyan aura & reflective water pool -->
            <circle id="sh-b4-dome-glow" cx="540" cy="905" r="405" fill="url(#sh-dome-glow)" opacity="0.88"/>
            <path id="sh-b4-dome-glass" d="M294 {gy} A246 246 0 0 1 786 {gy} Z" fill="url(#sh-b4-dome-fill)" opacity="0.74"/>
            <ellipse id="sh-b4-ground-pool" cx="540" cy="{gy + 4}" rx="295" ry="24" fill="url(#sh-b4-ground-pool-grad)" opacity="0.80"/>
            <!-- Concentric shimmering water-surface ripples -->
            <ellipse id="sh-b4-water-0" cx="540" cy="{gy + 6}" rx="120" ry="10" fill="none" stroke="#99f6e4" stroke-width="1.5" opacity="0.52"/>
            <ellipse id="sh-b4-water-1" cx="540" cy="{gy + 6}" rx="195" ry="15" fill="none" stroke="#5eead4" stroke-width="1.2" opacity="0.38"/>

            <!-- 3 Expanding serenity resonance ripples -->
            <circle id="sh-b4-ripple-0" cx="540" cy="942" r="240" fill="none" stroke="#99f6e4" stroke-width="2.0" opacity="0.58"/>
            <circle id="sh-b4-ripple-1" cx="540" cy="942" r="240" fill="none" stroke="#5eead4" stroke-width="1.8" opacity="0.50"/>
            <circle id="sh-b4-ripple-2" cx="540" cy="942" r="240" fill="none" stroke="#2dd4bf" stroke-width="1.6" opacity="0.44"/>

            <!-- Sacred Islamic geometric dome meridian ribs & apex star ornament -->
            <g id="sh-b4-lattice" opacity="0.38">
              <path d="M368 {gy} Q445 845 540 818 Q635 845 712 {gy}" fill="none" stroke="#99f6e4" stroke-width="1.3"/>
              <path d="M438 {gy} Q485 858 540 818 Q595 858 642 {gy}" fill="none" stroke="#5eead4" stroke-width="1.2"/>
              <path d="M312 {gy - 40} Q540 895 768 {gy - 40}" fill="none" stroke="#99f6e4" stroke-width="1.1" stroke-dasharray="6 10"/>
              <!-- 8-point sacred star finial atop dome apex -->
              <g transform="translate(540, 804)">
                <g id="sh-b4-apex-star">
                  <rect x="-9" y="-9" width="18" height="18" fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.88"/>
                  <rect x="-9" y="-9" width="18" height="18" transform="rotate(45)" fill="none" stroke="#99f6e4" stroke-width="1.5" opacity="0.88"/>
                  <circle cx="0" cy="0" r="3.2" fill="#fffbeb"/>
                </g>
              </g>
{ticks_svg}
            </g>

            <!-- Dual counter-rotating celestial astrolabe rings -->
            <circle id="sh-b4-halo-dashed" cx="540" cy="{gy}" r="212" fill="none" stroke="#5eead4" stroke-width="2.2" stroke-dasharray="16 12 4 12" opacity="0.62"/>
            <circle id="sh-b4-halo-counter" cx="540" cy="{gy}" r="176" fill="none" stroke="#99f6e4" stroke-width="1.6" stroke-dasharray="9 11 2 11" opacity="0.50"/>
            <path id="sh-b4-dome-inner" d="M312 {gy} A228 228 0 0 1 768 {gy}" fill="none" stroke="#ccfbf1" stroke-width="1.3" opacity="0.42"/>
            <path id="sh-b4-dome-outer" d="M294 {gy} A246 246 0 0 1 786 {gy}" fill="none" stroke="#99f6e4" stroke-width="2.9" opacity="0.82"/>
            <path id="sh-b4-dome-shimmer" d="M294 {gy} A246 246 0 0 1 786 {gy}" fill="none" stroke="url(#sh-b4-rim-shimmer)" stroke-width="5.0" stroke-dasharray="115 660" stroke-dashoffset="775" stroke-linecap="round" opacity="0.90"/>
{orbs_svg}
            <!-- Articulated serene traveler placing both hands gently over heart in sakinah -->
{build_articulated_figure("sh-b4", 540, gy, pose="standing", show_arms=True, scale=1.55, rim_color="#99f6e4")}
          </g>"""

    glow_step, glow_reps = _capped_cycle(dur, 2.45)
    shimmer_step, shimmer_reps = _capped_cycle(dur, 2.55)
    breath_step, breath_reps = _capped_cycle(dur, 2.35)
    sway_step, sway_reps = _capped_cycle(dur, 3.00)
    head_step, head_reps = _capped_cycle(dur, 2.75)
    rim_step, rim_reps = _capped_cycle(dur, 2.10)
    cloak_step, cloak_reps = _capped_cycle(dur, 2.60)
    gesture_dur = round(min(1.60, max(0.38, dur * 0.34)), 2)

    r0_step, r0_reps = _capped_cycle(dur, 2.40)
    r1_off = round(min(dur * 0.28, 0.80), 2)
    r1_step, r1_reps = _capped_cycle(max(0.25, dur - r1_off), 2.40)
    r2_off = round(min(dur * 0.56, 1.60), 2)
    r2_step, r2_reps = _capped_cycle(max(0.25, dur - r2_off), 2.40)
    w_step, w_reps = _capped_cycle(dur, 2.10)

    tweens = f"""      tl.fromTo("#sh-b4-dome-glow", {{ scale: 0.92, opacity: 0.68, transformOrigin: "50% 62%" }}, {{ scale: 1.09, opacity: 0.96, transformOrigin: "50% 62%", duration: {glow_step:.2f}, repeat: {glow_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-dome-glass", {{ scale: 0.97, opacity: 0.56, transformOrigin: "50% 100%" }}, {{ scale: 1.03, opacity: 0.86, transformOrigin: "50% 100%", duration: {glow_step:.2f}, repeat: {glow_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-ground-pool", {{ scaleX: 0.88, opacity: 0.52, transformOrigin: "50% 50%" }}, {{ scaleX: 1.14, opacity: 0.90, transformOrigin: "50% 50%", duration: {glow_step:.2f}, repeat: {glow_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-water-0", {{ scale: 0.72, opacity: 0.62, transformOrigin: "50% 50%" }}, {{ scale: 1.48, opacity: 0.0, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, ease: "power1.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-water-1", {{ scale: 0.72, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.42, opacity: 0.0, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, ease: "power1.out", immediateRender: false }}, {t0 + min(0.75, dur * 0.25):.2f});
      tl.fromTo("#sh-b4-dome-outer", {{ scale: 0.93, opacity: 0.54, transformOrigin: "50% 100%" }}, {{ scale: 1.03, opacity: 0.92, transformOrigin: "50% 100%", duration: {dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-dome-inner", {{ scale: 0.95, opacity: 0.26, transformOrigin: "50% 100%" }}, {{ scale: 1.02, opacity: 0.56, transformOrigin: "50% 100%", duration: {glow_step:.2f}, repeat: {glow_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-apex-star", {{ rotation: 0, scale: 0.90, transformOrigin: "50% 50%" }}, {{ rotation: 90, scale: 1.15, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-dome-shimmer", {{ strokeDashoffset: 775, opacity: 0.94 }}, {{ strokeDashoffset: -120, opacity: 0.35, duration: {shimmer_step:.2f}, repeat: {shimmer_reps}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-halo-dashed", {{ rotation: 0, transformOrigin: "50% 50%" }}, {{ rotation: 175, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-halo-counter", {{ rotation: 0, transformOrigin: "50% 50%" }}, {{ rotation: -145, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-ripple-0", {{ scale: 0.66, opacity: 0.64, transformOrigin: "50% 50%" }}, {{ scale: 1.44, opacity: 0.0, transformOrigin: "50% 50%", duration: {r0_step:.2f}, repeat: {r0_reps}, ease: "power1.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-ripple-1", {{ scale: 0.66, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.44, opacity: 0.0, transformOrigin: "50% 50%", duration: {r1_step:.2f}, repeat: {r1_reps}, ease: "power1.out", immediateRender: false }}, {t0 + r1_off:.2f});
      tl.fromTo("#sh-b4-ripple-2", {{ scale: 0.66, opacity: 0.50, transformOrigin: "50% 50%" }}, {{ scale: 1.44, opacity: 0.0, transformOrigin: "50% 50%", duration: {r2_step:.2f}, repeat: {r2_reps}, ease: "power1.out", immediateRender: false }}, {t0 + r2_off:.2f});
      tl.fromTo("#sh-b4-breath", {{ scaleY: 1.0, y: 0, transformOrigin: "50% 100%" }}, {{ scaleY: 1.024, y: -2.2, transformOrigin: "50% 100%", duration: {breath_step:.2f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-torso", {{ rotation: -1.1, transformOrigin: "50% 100%" }}, {{ rotation: 1.2, transformOrigin: "50% 100%", duration: {sway_step:.2f}, repeat: {sway_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-head", {{ rotation: 4.5, transformOrigin: "50% 100%" }}, {{ rotation: -3.2, transformOrigin: "50% 100%", duration: {head_step:.2f}, repeat: {head_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-cloak", {{ rotation: -1.5, skewX: -1.2, transformOrigin: "80% 0%" }}, {{ rotation: 2.8, skewX: 2.0, transformOrigin: "80% 0%", duration: {cloak_step:.2f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-arm-r", {{ rotation: 4, transformOrigin: shLocalOrigin("#sh-b4-arm-r", 0, 0) }}, {{ rotation: 20, transformOrigin: shLocalOrigin("#sh-b4-arm-r", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b4-forearm-r", {{ rotation: -14, transformOrigin: shLocalOrigin("#sh-b4-forearm-r", 0, 0) }}, {{ rotation: -124, transformOrigin: shLocalOrigin("#sh-b4-forearm-r", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08:.2f});
      tl.fromTo("#sh-b4-arm-l", {{ rotation: 6, transformOrigin: shLocalOrigin("#sh-b4-arm-l", 0, 0) }}, {{ rotation: 14, transformOrigin: shLocalOrigin("#sh-b4-arm-l", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.04:.2f});
      tl.fromTo("#sh-b4-forearm-l", {{ rotation: -12, transformOrigin: shLocalOrigin("#sh-b4-forearm-l", 0, 0) }}, {{ rotation: -112, transformOrigin: shLocalOrigin("#sh-b4-forearm-l", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.12:.2f});
      tl.fromTo("#sh-b4-head-rim", {{ opacity: 0.72 }}, {{ opacity: 1.0, duration: {rim_step:.2f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
{orb_tweens}"""
    return markup, tweens


def build_beat_5_markup_and_tweens(t0: float, dur: float) -> tuple[str, str, str]:
    """Beat 5: Sculpted Ancient Olive/Sidr Tree (28 botanical foliage clusters + 18 leaves) & 7 Deep Golden Roots."""
    rng = random.Random(505)
    gy = STAGE_GROUND_Y

    # 28 organic layered botanical foliage clusters forming a rich sweeping tree crown
    # (back warm amber-olive clusters, mid rich emerald-teal clusters, top luminous golden tips)
    foliage_specs = [
        # (cx, cy, rx, ry, rot, fill, opacity, tier)
        (360, 718, 56, 36, -18, "#163532", 0.90, 0),
        (430, 668, 66, 42, -12, "#193e38", 0.92, 0),
        (515, 624, 74, 46, -4, "#1b453d", 0.92, 0),
        (615, 632, 72, 44, 8, "#193e38", 0.92, 0),
        (700, 678, 64, 40, 14, "#163532", 0.90, 0),
        (762, 732, 52, 34, 22, "#132d2b", 0.88, 0),
        (400, 756, 54, 34, -10, "#132d2b", 0.88, 0),
        (728, 766, 52, 32, 16, "#132d2b", 0.88, 0),
        # Mid luminous olive-teal clusters
        (392, 694, 48, 30, -14, "#1e554a", 0.86, 1),
        (468, 644, 56, 35, -8, "#226557", 0.88, 1),
        (560, 608, 62, 38, 2, "#247261", 0.88, 1),
        (652, 650, 56, 34, 10, "#226557", 0.88, 1),
        (724, 706, 46, 28, 18, "#1e554a", 0.86, 1),
        (476, 714, 52, 32, -6, "#1d584b", 0.86, 1),
        (628, 720, 52, 32, 8, "#1d584b", 0.86, 1),
        (554, 678, 58, 34, 0, "#287c6a", 0.86, 1),
        # Sun-kissed golden-amber outer canopy highlights
        (432, 634, 38, 22, -16, "#d4a24a", 0.56, 2),
        (508, 588, 44, 24, -6, "#f4c465", 0.62, 2),
        (590, 592, 42, 24, 8, "#f4c465", 0.60, 2),
        (672, 638, 36, 22, 16, "#d4a24a", 0.56, 2),
        (356, 696, 32, 20, -22, "#f4c465", 0.48, 2),
        (754, 704, 32, 20, 20, "#f4c465", 0.48, 2),
        (548, 640, 44, 24, 0, "#ffe5a3", 0.44, 2),
        (488, 678, 34, 20, -8, "#99f6e4", 0.40, 2),
        (618, 682, 34, 20, 8, "#99f6e4", 0.40, 2),
        (418, 730, 30, 18, -12, "#5eead4", 0.36, 2),
        (694, 734, 30, 18, 14, "#5eead4", 0.36, 2),
        (556, 566, 36, 20, 0, "#fff3c4", 0.48, 2),
    ]
    foliage_svg_lines: list[str] = []
    foliage_tweens_lines: list[str] = []
    for i, (cx, cy, rx, ry, rot, fill, op, tier) in enumerate(foliage_specs):
        # Organic multi-lobed botanical foliage puff (avoids raw geometric ellipses)
        puff_d = (
            f"M{-rx * 0.85:.1f} {ry * 0.20:.1f} "
            f"C{-rx * 1.08:.1f} {-ry * 0.45:.1f} {-rx * 0.55:.1f} {-ry * 1.05:.1f} {-rx * 0.08:.1f} {-ry * 0.88:.1f} "
            f"C{rx * 0.24:.1f} {-ry * 1.18:.1f} {rx * 0.88:.1f} {-ry * 0.85:.1f} {rx * 0.92:.1f} {-ry * 0.18:.1f} "
            f"C{rx * 1.12:.1f} {ry * 0.45:.1f} {rx * 0.52:.1f} {ry * 0.96:.1f} {rx * 0.05:.1f} {ry * 0.84:.1f} "
            f"C{-rx * 0.42:.1f} {ry * 1.02:.1f} {-rx * 0.95:.1f} {ry * 0.68:.1f} {-rx * 0.85:.1f} {ry * 0.20:.1f} Z"
        )
        soft_attr = ' filter="url(#sh-bokeh-blur)"' if tier == 2 else ""
        foliage_svg_lines.append(
            f'              <g transform="translate({cx}, {cy}) rotate({rot})">'
            f'<path id="sh-b5-foliage-{i}" d="{puff_d}" fill="{fill}" opacity="{op:.2f}"{soft_attr}/>'
            f"</g>"
        )
        sw_step, sw_reps = _capped_cycle(dur, 1.95 + (i % 5) * 0.32)
        dx = (-1 if i % 2 == 0 else 1) * (4 + tier * 3)
        drot = (-1 if i % 2 == 0 else 1) * (2.5 + tier * 1.2)
        foliage_tweens_lines.append(
            f'      tl.fromTo("#sh-b5-foliage-{i}", {{ x: {-dx}, rotation: {-drot:.1f}, scale: 0.96, transformOrigin: "50% 50%" }}, '
            f'{{ x: {dx}, rotation: {drot:.1f}, scale: 1.05, transformOrigin: "50% 50%", duration: {sw_step:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
        )

    # 18 drifting luminous golden/mint leaves & pollen sparks
    leaves_svg_lines: list[str] = []
    leaf_tweens_lines: list[str] = []
    for i in range(18):
        lx = rng.randint(345, 765)
        ly = rng.randint(575, 815)
        sz = round(rng.uniform(4.6, 9.0), 1)
        is_rising = i % 3 == 0
        fill = "#99f6e4" if i % 4 == 3 else ("#fffbeb" if i % 5 == 0 else ("#ffe5a3" if i % 2 == 0 else "#f4c465"))
        # Sculpted teardrop botanical leaf path centered at (lx, ly)
        leaf_d = (
            f"M{lx:.1f} {ly - sz:.1f} "
            f"Q{lx + sz * 0.72:.1f} {ly:.1f} {lx:.1f} {ly + sz:.1f} "
            f"Q{lx - sz * 0.72:.1f} {ly:.1f} {lx:.1f} {ly - sz:.1f} Z"
        )
        leaves_svg_lines.append(
            f'            <g id="sh-b5-leaf-w-{i}">'
            f'<path id="sh-b5-leaf-{i}" d="{leaf_d}" fill="{fill}" opacity="0.86"/>'
            f"</g>"
        )

        off = round(min(dur * 0.25, (i % 6) * 0.12), 2)
        win = max(0.35, round(dur - off, 2))
        dx = round((-1 if i % 2 == 0 else 1) * (22.0 + (i % 5) * 12.0), 1)
        dy = round(-(62.0 + (i % 3) * 26.0) if is_rising else (86.0 + (i % 4) * 32.0), 1)
        rot = (-1 if i % 2 == 0 else 1) * (45 + i * 11)
        tw_step, tw_reps = _capped_cycle(win, 1.25 + (i % 3) * 0.32)

        leaf_tweens_lines.append(
            f'      tl.fromTo("#sh-b5-leaf-{i}", {{ x: 0, y: 0, rotation: 0, transformOrigin: "50% 50%" }}, '
            f'{{ x: {dx}, y: {dy}, rotation: {rot}, transformOrigin: "50% 50%", duration: {win:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + off:.2f});'
        )
        leaf_tweens_lines.append(
            f'      tl.fromTo("#sh-b5-leaf-w-{i}", {{ opacity: 0.22, scale: 0.72, transformOrigin: "50% 50%" }}, '
            f'{{ opacity: 0.98, scale: 1.26, transformOrigin: "50% 50%", duration: {tw_step:.2f}, repeat: {tw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + off:.2f});'
        )

    leaves_svg = "\n".join(leaves_svg_lines)
    foliage_svg = "\n".join(foliage_svg_lines)

    markup = f"""
          <!-- Beat 5: Ancient Olive/Sidr Tree — gnarled trunk & boughs, 28 botanical foliage clusters, 18 leaves, reaching traveler -->
          <g id="sh-beat-5" opacity="0">
            <defs>
              <radialGradient id="sh-b5-tree-halo" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#f4c465" stop-opacity="0.46"/>
                <stop offset="52%" stop-color="#2dd4bf" stop-opacity="0.20"/>
                <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
              </radialGradient>
              <radialGradient id="sh-b5-core-glow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#99f6e4" stop-opacity="0.76"/>
                <stop offset="58%" stop-color="#2dd4bf" stop-opacity="0.34"/>
                <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
              </radialGradient>
            </defs>

            <!-- Luminous atmospheric canopy backglow -->
            <circle id="sh-b5-tree-aura" cx="560" cy="685" r="320" fill="url(#sh-b5-tree-halo)" opacity="0.82"/>
            <g id="sh-b5-canopy-outer" filter="url(#sh-canopy-blur)">
              <circle cx="395" cy="732" r="98" fill="#f4c465" opacity="0.42"/>
              <circle cx="718" cy="738" r="96" fill="#f4c465" opacity="0.42"/>
              <circle cx="475" cy="655" r="112" fill="#f4c465" opacity="0.50"/>
              <circle cx="640" cy="660" r="112" fill="#f4c465" opacity="0.50"/>
              <circle cx="558" cy="610" r="122" fill="#fbbf24" opacity="0.48"/>
            </g>
            <g id="sh-b5-canopy-core" filter="url(#sh-soft-blur)">
              <circle cx="558" cy="680" r="108" fill="url(#sh-b5-core-glow)" opacity="0.84"/>
              <circle cx="458" cy="715" r="56" fill="#2dd4bf" opacity="0.54"/>
              <circle cx="558" cy="656" r="64" fill="#5eead4" opacity="0.62"/>
              <circle cx="658" cy="718" r="56" fill="#2dd4bf" opacity="0.54"/>
            </g>

            <!-- Layered sculpted botanical olive/sidr foliage clusters -->
            <g id="sh-b5-foliage-layer">
{foliage_svg}
            </g>

            <!-- Gnarled Organic Tree Trunk, Flared Buttress Roots, 6 Curved Primary Boughs & 12 Tapering Twigs -->
            <g id="sh-b5-tree-wood">
              <!-- Main gnarled trunk with organic S-curve & flared root buttress -->
              <path id="sh-b5-trunk"
                    d="M502 {gy + 30} C526 {gy - 12} 536 962 534 878 C532 820 528 792 522 768
                       C495 752 448 738 392 732 C446 720 492 730 526 746
                       C508 712 474 684 426 664 C478 672 514 698 538 732
                       C536 694 522 652 504 618 C528 644 544 682 552 722
                       C564 682 586 644 614 616 C596 654 576 692 568 732
                       C598 702 642 678 696 668 C648 690 606 716 582 748
                       C624 734 676 728 732 738 C674 744 624 756 586 774
                       C578 808 574 844 576 896 C578 972 592 {gy - 10} 620 {gy + 30} Z"
                    fill="#05070c" stroke="none"/>
              <!-- Fine tapering secondary organic twigs reaching into canopy -->
              <g stroke="#05070c" stroke-linecap="round" fill="none">
                <path d="M446 728 Q402 706 364 704" stroke-width="6.5"/>
                <path d="M472 694 Q436 666 404 654" stroke-width="5.5"/>
                <path d="M518 666 Q492 630 468 612" stroke-width="5.0"/>
                <path d="M548 686 Q550 634 558 594" stroke-width="6.0"/>
                <path d="M582 664 Q612 632 642 614" stroke-width="5.0"/>
                <path d="M624 698 Q664 674 706 660" stroke-width="5.5"/>
                <path d="M652 742 Q702 724 748 726" stroke-width="6.5"/>
                <path d="M490 740 Q462 762 432 768" stroke-width="4.2"/>
                <path d="M622 752 Q658 772 694 776" stroke-width="4.2"/>
              </g>
              <!-- Warm golden rim-light along trunk bark and lit boughs -->
              <path id="sh-b5-trunk-rim"
                    d="M578 {gy + 10} C574 950 572 855 582 772 C618 754 666 742 712 738 M568 734 C584 696 600 662 614 622"
                    fill="none" stroke="#f4c465" stroke-width="2.1" stroke-linecap="round" opacity="0.42"/>
            </g>

            <!-- Gentle grassy earth mound grounding the ancient tree -->
            <path d="M0 1094 L0 {gy + 6} Q260 {gy - 4} 556 {gy - 14} Q830 {gy - 2} 1080 {gy + 6} L1080 1094 Z"
                  fill="#060b14"/>
{leaves_svg}
            <!-- Articulated traveler stepping up beside the tree and reaching gently toward the trunk -->
{build_articulated_figure("sh-b5", 428, gy, pose="standing", show_arms=True, scale=1.55, rim_color="#f4c465")}
          </g>"""

    # Subterranean Golden Root Network (below 1094px horizon — spread wide around the central caption band!)
    # 7 primary curving taproots + 14 braided secondary rootlets
    roots = [
        ("M554 1094 C480 1138 350 1178 215 1246", "M418 1164 Q332 1162 272 1192", "M310 1202 Q256 1236 226 1278", 215, 1246),
        ("M554 1094 C495 1154 402 1218 312 1304", "M445 1192 Q382 1214 342 1252", "M375 1248 Q352 1292 332 1332", 312, 1304),
        ("M554 1094 C518 1172 472 1262 434 1356", "M498 1212 Q454 1248 424 1294", "M466 1284 Q482 1326 472 1368", 434, 1356),
        ("M554 1094 C548 1185 562 1278 554 1378", "M555 1226 Q592 1262 608 1306", "M552 1286 Q518 1322 504 1362", 554, 1378),
        ("M554 1094 C592 1172 638 1262 676 1356", "M612 1212 Q656 1248 686 1294", "M644 1284 Q628 1326 638 1368", 676, 1356),
        ("M554 1094 C615 1154 708 1218 798 1304", "M665 1192 Q728 1214 768 1252", "M735 1248 Q758 1292 778 1332", 798, 1304),
        ("M554 1094 C630 1138 760 1178 895 1246", "M692 1164 Q778 1162 838 1192", "M800 1202 Q854 1236 884 1278", 895, 1246),
    ]
    roots_paths_lines: list[str] = [
        '          <path d="M60 1168 Q540 1136 1020 1168" fill="none" stroke="#f4c465" stroke-width="1.0" opacity="0.14"/>',
        '          <path d="M100 1264 Q540 1232 980 1264" fill="none" stroke="#d4a24a" stroke-width="1.0" opacity="0.11"/>',
    ]
    root_tweens_lines: list[str] = []

    for i, (main_d, sub1_d, sub2_d, tx, ty) in enumerate(roots):
        roots_paths_lines.append(
            f'          <path id="sh-b5-root-{i}" d="{main_d}" fill="none" stroke="#f4c465" stroke-width="3.2" '
            f'stroke-dasharray="480" stroke-dashoffset="480" stroke-linecap="round" opacity="0.88"/>\n'
            f'          <path id="sh-b5-root-sub-{i}" d="{sub1_d}" fill="none" stroke="#d4a24a" stroke-width="1.9" '
            f'stroke-dasharray="180" stroke-dashoffset="180" stroke-linecap="round" opacity="0.68"/>\n'
            f'          <path id="sh-b5-root-sub2-{i}" d="{sub2_d}" fill="none" stroke="#b98a38" stroke-width="1.4" '
            f'stroke-dasharray="160" stroke-dashoffset="160" stroke-linecap="round" opacity="0.56"/>\n'
            f'          <path id="sh-b5-root-pulse-{i}" d="{main_d}" fill="none" stroke="#fff3c4" stroke-width="4.6" '
            f'stroke-dasharray="42 438" stroke-dashoffset="480" stroke-linecap="round" opacity="0.90"/>\n'
            f'          <g id="sh-b5-root-tip-w-{i}" opacity="0">\n'
            f'            <circle id="sh-b5-root-tip-{i}" cx="{tx}" cy="{ty}" r="30" fill="url(#sh-root-orb)" opacity="0.86"/>\n'
            f'            <circle id="sh-b5-root-core-{i}" cx="{tx}" cy="{ty}" r="4.4" fill="#fffbeb" opacity="0.96"/>\n'
            f"          </g>"
        )

        draw_off = round(min(dur * 0.16, i * 0.07), 2)
        draw_dur = round(max(0.35, min(dur - draw_off, dur * 0.60)), 2)
        sub_off = round(min(dur * 0.45, draw_off + draw_dur * 0.36), 2)
        sub_dur = round(max(0.25, min(dur - sub_off, dur * 0.42)), 2)
        sub2_off = round(min(dur * 0.54, draw_off + draw_dur * 0.50), 2)
        sub2_dur = round(max(0.25, min(dur - sub2_off, dur * 0.36)), 2)

        pulse_off = round(min(dur * 0.28, 0.30 + i * 0.09), 2)
        pulse_step, pulse_reps = _capped_cycle(max(0.30, dur - pulse_off), 1.75)

        tip_off = round(min(dur * 0.48, draw_off + draw_dur * 0.48), 2)
        tip_bloom_dur = round(max(0.25, min(dur - tip_off, dur * 0.34)), 2)
        tip_pulse_step, tip_pulse_reps = _capped_cycle(max(0.30, dur - tip_off), 1.55)

        root_tweens_lines.extend(
            [
                f'      tl.fromTo("#sh-b5-root-{i}", {{ strokeDashoffset: 480, opacity: 0.26 }}, {{ strokeDashoffset: 0, opacity: 0.90, duration: {draw_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + draw_off:.2f});',
                f'      tl.fromTo("#sh-b5-root-sub-{i}", {{ strokeDashoffset: 180, opacity: 0.0 }}, {{ strokeDashoffset: 0, opacity: 0.72, duration: {sub_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + sub_off:.2f});',
                f'      tl.fromTo("#sh-b5-root-sub2-{i}", {{ strokeDashoffset: 160, opacity: 0.0 }}, {{ strokeDashoffset: 0, opacity: 0.58, duration: {sub2_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + sub2_off:.2f});',
                f'      tl.fromTo("#sh-b5-root-pulse-{i}", {{ strokeDashoffset: 480, opacity: 0.95 }}, {{ strokeDashoffset: -42, opacity: 0.20, duration: {pulse_step:.2f}, repeat: {pulse_reps}, ease: "sine.inOut", immediateRender: false }}, {t0 + pulse_off:.2f});',
                f'      tl.fromTo("#sh-b5-root-tip-w-{i}", {{ scale: 0.45, opacity: 0, transformOrigin: "50% 50%" }}, {{ scale: 1.0, opacity: 1.0, transformOrigin: "50% 50%", duration: {tip_bloom_dur:.2f}, ease: "back.out(1.4)", immediateRender: false }}, {t0 + tip_off:.2f});',
                f'      tl.fromTo("#sh-b5-root-tip-{i}", {{ scale: 0.88, opacity: 0.65, transformOrigin: "50% 50%" }}, {{ scale: 1.22, opacity: 1.0, transformOrigin: "50% 50%", duration: {tip_pulse_step:.2f}, repeat: {tip_pulse_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + tip_off:.2f});',
                f'      tl.fromTo("#sh-b5-root-core-{i}", {{ scale: 0.82, opacity: 0.70, transformOrigin: "50% 50%" }}, {{ scale: 1.34, opacity: 1.0, transformOrigin: "50% 50%", duration: {tip_pulse_step:.2f}, repeat: {tip_pulse_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + tip_off:.2f});',
            ]
        )

    roots_overlay = f"""
        <g id="sh-beat-5-roots" opacity="0">
{chr(10).join(roots_paths_lines)}
        </g>"""

    outer_step, outer_reps = _capped_cycle(dur, 2.50)
    core_step, core_reps = _capped_cycle(dur, 1.90)
    aura_step, aura_reps = _capped_cycle(dur, 2.70)
    breath_step, breath_reps = _capped_cycle(dur, 2.25)
    rim_step, rim_reps = _capped_cycle(dur, 2.05)
    cloak_step, cloak_reps = _capped_cycle(dur, 2.35)
    step_in_dur = round(min(1.85, max(0.38, dur * 0.36)), 2)
    pose_dur = round(max(0.35, dur * 0.72), 2)
    forearm_off = round(min(dur * 0.12, 0.10), 2)
    forearm_dur = round(max(0.30, min(dur - forearm_off, dur * 0.70)), 2)

    tweens = f"""      tl.fromTo("#sh-b5-tree-aura", {{ scale: 0.92, opacity: 0.64, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.94, transformOrigin: "50% 50%", duration: {aura_step:.2f}, repeat: {aura_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-canopy-outer", {{ scale: 0.95, rotation: -2.6, opacity: 0.76, transformOrigin: "50% 58%" }}, {{ scale: 1.08, rotation: 2.6, opacity: 0.96, transformOrigin: "50% 58%", duration: {outer_step:.2f}, repeat: {outer_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-canopy-core", {{ scale: 0.90, rotation: 1.6, opacity: 0.66, transformOrigin: "50% 55%" }}, {{ scale: 1.14, rotation: -1.6, opacity: 0.96, transformOrigin: "50% 55%", duration: {core_step:.2f}, repeat: {core_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-trunk-rim", {{ opacity: 0.24 }}, {{ opacity: 0.62, duration: {rim_step:.2f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-fig", {{ x: -26 }}, {{ x: 10, duration: {step_in_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-breath", {{ scaleY: 1.0, y: 0, transformOrigin: "50% 100%" }}, {{ scaleY: 1.024, y: -2.2, transformOrigin: "50% 100%", duration: {breath_step:.2f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-torso", {{ rotation: -1.5, transformOrigin: "50% 100%" }}, {{ rotation: 4.0, transformOrigin: "50% 100%", duration: {pose_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-head", {{ rotation: 2.0, transformOrigin: "50% 100%" }}, {{ rotation: -17.5, transformOrigin: "50% 100%", duration: {pose_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-cloak", {{ rotation: -2.5, skewX: -1.5, transformOrigin: "80% 0%" }}, {{ rotation: 5.5, skewX: 4.0, transformOrigin: "80% 0%", duration: {cloak_step:.2f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-head-rim", {{ opacity: 0.72 }}, {{ opacity: 1.0, duration: {rim_step:.2f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-arm-r", {{ rotation: -26, transformOrigin: shLocalOrigin("#sh-b5-arm-r", 0, 0) }}, {{ rotation: -94, transformOrigin: shLocalOrigin("#sh-b5-arm-r", 0, 0), duration: {pose_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b5-forearm-r", {{ rotation: -22, transformOrigin: shLocalOrigin("#sh-b5-forearm-r", 0, 0) }}, {{ rotation: -12, transformOrigin: shLocalOrigin("#sh-b5-forearm-r", 0, 0), duration: {forearm_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + forearm_off:.2f});
      tl.fromTo("#sh-b5-arm-l", {{ rotation: 8, transformOrigin: shLocalOrigin("#sh-b5-arm-l", 0, 0) }}, {{ rotation: 16, transformOrigin: shLocalOrigin("#sh-b5-arm-l", 0, 0), duration: {pose_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
{chr(10).join(foliage_tweens_lines)}
{chr(10).join(leaf_tweens_lines)}
{chr(10).join(root_tweens_lines)}"""
    return markup, roots_overlay, tweens


def build_beat_6_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 6: Fajr Dawn Summit — layered mountains, 9 fanning sunbeams, drifting clouds, 7 flapping birds, lantern & dual-arm du'a."""
    rng = random.Random(606)

    # 9 volumetric fanning sunrise rays radiating from the cresting dawn sun at (540, 975)
    ray_specs = [
        (-58, 66, 610, 0.14),
        (-44, 78, 680, 0.18),
        (-28, 92, 760, 0.24),
        (-14, 104, 830, 0.28),
        (0, 118, 880, 0.32),
        (14, 104, 830, 0.28),
        (28, 92, 760, 0.24),
        (44, 78, 680, 0.18),
        (58, 66, 610, 0.14),
    ]
    rays_svg_lines: list[str] = []
    ray_tweens_lines: list[str] = []
    for i, (angle, half_w, height, base_op) in enumerate(ray_specs):
        rays_svg_lines.append(
            f'              <g transform="translate(540, 975) rotate({angle})">'
            f'<polygon id="sh-b6-ray-{i}" points="-12,0 12,0 {half_w},-{height} -{half_w},-{height}" '
            f'fill="url(#sh-b6-ray-grad)" opacity="{base_op:.2f}"/>'
            f"</g>"
        )
        ray_step, ray_reps = _capped_cycle(dur, 2.20 + (i % 3) * 0.45)
        fan_delta = round((-1 if i < 4 else 1) * (2.4 if i != 4 else 0.0), 1)
        ray_tweens_lines.append(
            f'      tl.fromTo("#sh-b6-ray-{i}", {{ scaleY: 0.82, rotation: {-fan_delta}, opacity: {max(0.08, base_op - 0.10):.2f}, transformOrigin: "50% 100%" }}, '
            f'{{ scaleY: 1.14, rotation: {fan_delta}, opacity: {min(0.48, base_op + 0.14):.2f}, transformOrigin: "50% 100%", duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
        )

    # Drifting rose-amber dawn cloud ribbons across the mid sky
    cloud_specs = [
        (180, 560, 210, 28, 0.24, 65),
        (860, 520, 240, 32, 0.22, -75),
        (420, 440, 195, 24, 0.18, 55),
        (720, 625, 185, 22, 0.26, -50),
    ]
    clouds_svg_lines: list[str] = []
    cloud_tweens_lines: list[str] = []
    for i, (cx, cy, rx, ry, op, dx) in enumerate(cloud_specs):
        clouds_svg_lines.append(
            f'            <ellipse id="sh-b6-cloud-{i}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
            f'fill="url(#sh-b6-cloud-grad)" opacity="{op:.2f}" filter="url(#sh-soft-blur)"/>'
        )
        cloud_tweens_lines.append(
            f'      tl.fromTo("#sh-b6-cloud-{i}", {{ x: {-dx // 2}, opacity: {max(0.10, op - 0.08):.2f} }}, '
            f'{{ x: {dx}, opacity: {min(0.36, op + 0.08):.2f}, duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
        )

    # Flock of 7 graceful flapping dawn birds silhouetted clearly across the golden sunrise
    bird_specs = [
        (235, 650, 1.55, 210, -135, 0.34),
        (315, 605, 1.32, 230, -148, 0.31),
        (372, 675, 1.12, 195, -120, 0.36),
        (435, 585, 1.02, 185, -130, 0.30),
        (615, 560, 1.28, 175, -110, 0.35),
        (680, 525, 1.05, 165, -105, 0.32),
        (735, 595, 0.92, 155, -95, 0.37),
    ]
    birds_svg_lines: list[str] = []
    bird_tweens_lines: list[str] = []
    for i, (bx, by, bsc, dx, dy, flap_s) in enumerate(bird_specs):
        birds_svg_lines.append(
            f'            <g transform="translate({bx}, {by}) scale({bsc:.2f})">\n'
            f'              <g id="sh-b6-bird-{i}">\n'
            f'                <path id="sh-b6-bird-wl-{i}" d="M0 0 Q-12 -11 -26 -5 Q-14 -1 0 3 Z" fill="#0b1222" opacity="0.92"/>\n'
            f'                <path id="sh-b6-bird-wr-{i}" d="M0 0 Q12 -11 26 -5 Q14 -1 0 3 Z" fill="#0b1222" opacity="0.92"/>\n'
            f"              </g>\n"
            f"            </g>"
        )
        fl_step, fl_reps = _capped_cycle(dur, flap_s)
        bird_tweens_lines.extend(
            [
                f'      tl.fromTo("#sh-b6-bird-{i}", {{ x: 0, y: 24, opacity: 0.25 }}, {{ x: {dx}, y: {dy}, opacity: 0.92, duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
                f'      tl.fromTo("#sh-b6-bird-wl-{i}", {{ rotation: -26, transformOrigin: "100% 50%" }}, {{ rotation: 24, transformOrigin: "100% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
                f'      tl.fromTo("#sh-b6-bird-wr-{i}", {{ rotation: 26, transformOrigin: "0% 50%" }}, {{ rotation: -24, transformOrigin: "0% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            ]
        )

    # 20 dissolving golden dawn light shards ascending into starlight
    shard_palette = ("#fffbeb", "#fde68a", "#f4c465", "#cbd5e1")
    shards_svg_lines: list[str] = []
    shard_tweens_lines: list[str] = []
    for i in range(20):
        sx = rng.randint(290, 790)
        sy = rng.randint(545, 815)
        sz = rng.randint(7, 17)
        fill = shard_palette[i % len(shard_palette)]
        pts = f"{sx},{sy - sz:.1f} {sx + sz * 0.55:.1f},{sy:.1f} {sx},{sy + sz:.1f} {sx - sz * 0.55:.1f},{sy:.1f}"
        shards_svg_lines.append(
            f'            <polygon id="sh-b6-shard-{i}" points="{pts}" fill="{fill}" opacity="0.78"/>'
        )
        off = round(min(dur * 0.30, (i % 6) * 0.10), 2)
        win = max(0.35, round(dur - off, 2))
        rise_y = 155 + (i % 5) * 36
        drift_x = (1 if i % 2 == 0 else -1) * (18 + (i % 6) * 11)
        spin = (1 if i % 2 == 0 else -1) * (80 + i * 11)
        shard_tweens_lines.append(
            f'      tl.fromTo("#sh-b6-shard-{i}", {{ x: 0, y: 24, rotation: 0, scale: 1.0, opacity: 0.82, transformOrigin: "50% 50%" }}, '
            f'{{ x: {drift_x}, y: -{rise_y}, rotation: {spin}, scale: 0.38, opacity: 0.04, transformOrigin: "50% 50%", duration: {win:.2f}, ease: "power1.out", immediateRender: false }}, {t0 + off:.2f});'
        )

    # 10 twinkling 4-point morning dawn stars
    star_coords = [
        (285, 620, 8.5),
        (368, 655, 9.2),
        (438, 595, 10.8),
        (492, 668, 8.6),
        (526, 530, 12.0),
        (566, 488, 9.8),
        (610, 582, 10.6),
        (662, 645, 9.0),
        (718, 608, 9.4),
        (798, 635, 8.2),
    ]
    stars_svg_lines: list[str] = []
    star_tweens_lines: list[str] = []
    for i, (sx, sy, sr) in enumerate(star_coords):
        ir = round(sr * 0.34, 1)
        fill = "#fffbeb" if i % 3 == 0 else "#ffe5a3"
        pts = (
            f"{sx},{sy - sr:.1f} {sx + ir:.1f},{sy - ir:.1f} "
            f"{sx + sr:.1f},{sy} {sx + ir:.1f},{sy + ir:.1f} "
            f"{sx},{sy + sr:.1f} {sx - ir:.1f},{sy + ir:.1f} "
            f"{sx - sr:.1f},{sy} {sx - ir:.1f},{sy - ir:.1f}"
        )
        stars_svg_lines.append(
            f'            <g id="sh-b6-star-w-{i}">'
            f'<circle cx="{sx}" cy="{sy}" r="{sr * 1.95:.1f}" fill="url(#sh-b6-star-halo)" opacity="0.60"/>'
            f'<polygon id="sh-b6-star-{i}" points="{pts}" fill="{fill}" opacity="0.90"/>'
            f"</g>"
        )
        off = round(min(dur * 0.28, i * 0.08), 2)
        win = max(0.35, round(dur - off, 2))
        rise_y = 132 + (i % 4) * 28
        tw_step, tw_reps = _capped_cycle(win, 1.15 + (i % 3) * 0.28)
        star_tweens_lines.extend(
            [
                f'      tl.fromTo("#sh-b6-star-w-{i}", {{ y: 34, scale: 0.42, opacity: 0.14, transformOrigin: "50% 50%" }}, {{ y: -{rise_y}, scale: 1.16, opacity: 0.96, transformOrigin: "50% 50%", duration: {win:.2f}, ease: "sine.out", immediateRender: false }}, {t0 + off:.2f});',
                f'      tl.fromTo("#sh-b6-star-{i}", {{ scale: 0.78, rotation: -12, opacity: 0.62, transformOrigin: "50% 50%" }}, {{ scale: 1.26, rotation: 16, opacity: 1.0, transformOrigin: "50% 50%", duration: {tw_step:.2f}, repeat: {tw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + off:.2f});',
            ]
        )

    # Wind-swept hilltop grass blades along the summit crest
    grass_specs = [
        (78, 1018, 46, -12),
        (112, 1010, 56, -8),
        (154, 1000, 40, 8),
        (218, 988, 48, -10),
        (310, 974, 38, 10),
        (762, 974, 42, -10),
        (845, 988, 52, 8),
        (912, 1000, 44, -8),
        (962, 1012, 56, 12),
        (1008, 1022, 42, 14),
    ]
    grass_svg_lines: list[str] = []
    grass_tweens_lines: list[str] = []
    for i, (gx, gy_p, gh, lean) in enumerate(grass_specs):
        grass_svg_lines.append(
            f'            <g id="sh-b6-grass-{i}">\n'
            f'              <path d="M{gx} {gy_p} Q{gx + lean} {gy_p - gh * 0.55:.1f} {gx + lean * 1.6:.1f} {gy_p - gh}" fill="none" stroke="#09101d" stroke-width="2.4" stroke-linecap="round"/>\n'
            f'              <path d="M{gx + 5} {gy_p + 1} Q{gx + 5 - lean * 0.7:.1f} {gy_p - gh * 0.42:.1f} {gx + 5 - lean * 1.2:.1f} {gy_p - gh * 0.72:.1f}" fill="none" stroke="#09101d" stroke-width="1.8" stroke-linecap="round"/>\n'
            f"            </g>"
        )
        gr_step, gr_reps = _capped_cycle(dur, 1.35 + (i % 4) * 0.25)
        amp = 6 + (i % 3) * 3
        grass_tweens_lines.append(
            f'      tl.fromTo("#sh-b6-grass-{i}", {{ rotation: {-amp}, transformOrigin: "50% 100%" }}, {{ rotation: {amp}, transformOrigin: "50% 100%", duration: {gr_step:.2f}, repeat: {gr_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
        )

    markup = f"""
          <!-- Beat 6: Fajr Dawn Summit — layered mountains, cresting sun, 9 crepuscular rays, dawn clouds, 7 birds, resting lantern -->
          <g id="sh-beat-6" opacity="0">
            <defs>
              <radialGradient id="sh-b6-dawn-core" cx="50%" cy="54%" r="54%">
                <stop offset="0%" stop-color="#fffbeb" stop-opacity="0.82"/>
                <stop offset="30%" stop-color="#fde68a" stop-opacity="0.52"/>
                <stop offset="65%" stop-color="#f4c465" stop-opacity="0.22"/>
                <stop offset="100%" stop-color="#0A1322" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="sh-b6-ray-grad" x1="0%" y1="100%" x2="0%" y2="0%">
                <stop offset="0%" stop-color="#fff3c4" stop-opacity="0.54"/>
                <stop offset="46%" stop-color="#f4c465" stop-opacity="0.20"/>
                <stop offset="100%" stop-color="#f4c465" stop-opacity="0"/>
              </linearGradient>
              <linearGradient id="sh-b6-cloud-grad" x1="0%" y1="50%" x2="100%" y2="50%">
                <stop offset="0%" stop-color="#d99b66" stop-opacity="0"/>
                <stop offset="50%" stop-color="#fde68a" stop-opacity="0.72"/>
                <stop offset="100%" stop-color="#d99b66" stop-opacity="0"/>
              </linearGradient>
              <linearGradient id="sh-b6-hill-rim-grad" x1="0%" y1="50%" x2="100%" y2="50%">
                <stop offset="0%" stop-color="#f4c465" stop-opacity="0.08"/>
                <stop offset="28%" stop-color="#f4c465" stop-opacity="0.52"/>
                <stop offset="50%" stop-color="#fffbeb" stop-opacity="0.94"/>
                <stop offset="72%" stop-color="#f4c465" stop-opacity="0.52"/>
                <stop offset="100%" stop-color="#f4c465" stop-opacity="0.08"/>
              </linearGradient>
              <radialGradient id="sh-b6-star-halo" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#ffe5a3" stop-opacity="0.68"/>
                <stop offset="100%" stop-color="#f4c465" stop-opacity="0"/>
              </radialGradient>
            </defs>

            <!-- Radiant Fajr sunrise aura & 9 fanning volumetric crepuscular rays -->
            <circle id="sh-b6-dawn-outer" cx="540" cy="965" r="470" fill="url(#sh-gold-aura)" opacity="0.58"/>
            <g id="sh-b6-dawn-rays" filter="url(#sh-soft-blur)">
{chr(10).join(rays_svg_lines)}
            </g>
            <circle id="sh-b6-dawn" cx="540" cy="975" r="325" fill="url(#sh-b6-dawn-core)" opacity="0.82"/>
            <!-- Rising golden Fajr sun disc peeking behind mountain ridge -->
            <circle id="sh-b6-sun-disc" cx="540" cy="952" r="78" fill="#fffbeb" opacity="0.76" filter="url(#sh-bokeh-blur)"/>

            <!-- Drifting dawn clouds & fading morning crescent -->
{chr(10).join(clouds_svg_lines)}
            <path id="sh-b6-crescent" d="M210 265 A28 28 0 1 0 232 315 A22 22 0 1 1 210 265 Z" fill="#ffe5a3" opacity="0.46"/>

            <!-- Distant atmospheric dawn mountain silhouettes -->
            <path id="sh-b6-mtn-far" d="M0 1094 L0 882 Q165 785 335 865 Q460 805 580 870 Q760 775 940 865 L1080 825 L1080 1094 Z" fill="#18253a" opacity="0.76"/>
            <path id="sh-b6-mtn-mid" d="M0 1094 L0 936 Q240 855 470 928 Q720 848 1080 932 L1080 1094 Z" fill="#101a2c" opacity="0.88"/>

            <!-- Soaring dawn birds, dissolving golden shards & morning stars -->
{chr(10).join(birds_svg_lines)}
{chr(10).join(shards_svg_lines)}
{chr(10).join(stars_svg_lines)}

            <!-- Sweeping golden-rimmed hilltop summit & wind-swept grass -->
            <path d="M0 1018 Q540 886 1080 1024 L1080 1094 L0 1094 Z" fill="url(#sh-hill-lit)"/>
            <path id="sh-b6-hill-rim" d="M0 1018 Q540 886 1080 1024" fill="none" stroke="url(#sh-b6-hill-rim-grad)" stroke-width="2.8" opacity="0.78"/>
{chr(10).join(grass_svg_lines)}

            <!-- Traveler's resting brass lantern glowing softly on the summit (callback to Beat 2!) -->
            <g id="sh-b6-ground-lantern" transform="translate(650, 996)">
              <circle id="sh-b6-lantern-glow" cx="0" cy="-12" r="48" fill="url(#sh-gold-aura)" opacity="0.58"/>
              <path d="M-8 0 L8 0 L10 -18 L6 -26 L-6 -26 L-10 -18 Z" fill="#0c101b" stroke="#f4c465" stroke-width="1.5"/>
              <polygon points="-5,-4 5,-4 6,-17 0,-22 -6,-17" fill="#fff3c4" opacity="0.94"/>
              <path d="M-5 -26 Q0 -33 5 -26" fill="none" stroke="#f4c465" stroke-width="1.4"/>
            </g>

            <!-- Articulated kneeling traveler lifting both hands skyward in serene Fajr gratitude -->
{build_articulated_figure("sh-b6", 528, STAGE_GROUND_Y - 10, pose="kneeling", scale=1.55, rim_color="#fff3c4")}
          </g>"""

    breath_step, breath_reps = _capped_cycle(dur, 2.45)
    dawn_step, dawn_reps = _capped_cycle(dur, 2.75)
    cloak_step, cloak_reps = _capped_cycle(dur, 1.85)
    lan_step, lan_reps = _capped_cycle(dur, 0.92)
    lift_dur = round(max(0.35, dur * 0.72), 2)
    forearm_off = round(min(dur * 0.12, 0.10), 2)
    forearm_dur = round(max(0.30, min(dur - forearm_off, dur * 0.68)), 2)

    tweens = f"""      tl.fromTo("#sh-b6-dawn-outer", {{ scale: 0.84, opacity: 0.36, transformOrigin: "50% 65%" }}, {{ scale: 1.22, opacity: 0.78, transformOrigin: "50% 65%", duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-dawn", {{ scale: 0.88, opacity: 0.56, transformOrigin: "50% 62%" }}, {{ scale: 1.26, opacity: 0.96, transformOrigin: "50% 62%", duration: {dawn_step:.2f}, repeat: {dawn_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-sun-disc", {{ y: 42, scale: 0.86, opacity: 0.50, transformOrigin: "50% 50%" }}, {{ y: -14, scale: 1.12, opacity: 0.92, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-crescent", {{ opacity: 0.58, y: 0 }}, {{ opacity: 0.14, y: -18, duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-hill-rim", {{ opacity: 0.42 }}, {{ opacity: 0.96, duration: {dur:.2f}, ease: "sine.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-lantern-glow", {{ scale: 0.88, opacity: 0.46, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: 0.76, transformOrigin: "50% 50%", duration: {lan_step:.2f}, repeat: {lan_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-breath", {{ scaleY: 1.0, y: 0, transformOrigin: "50% 100%" }}, {{ scaleY: 1.026, y: -2.4, transformOrigin: "50% 100%", duration: {breath_step:.2f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-cloak", {{ rotation: -2.0, skewX: -1.5, transformOrigin: "80% 0%" }}, {{ rotation: 6.5, skewX: 5.0, transformOrigin: "80% 0%", duration: {cloak_step:.2f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-torso", {{ rotation: 7.2, transformOrigin: "50% 100%" }}, {{ rotation: -2.0, transformOrigin: "50% 100%", duration: {lift_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-head", {{ rotation: 6.5, transformOrigin: "50% 100%" }}, {{ rotation: -10.5, transformOrigin: "50% 100%", duration: {lift_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-head-rim", {{ opacity: 0.64 }}, {{ opacity: 1.0, duration: {lift_dur:.2f}, ease: "sine.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-arm-r", {{ rotation: -34, transformOrigin: shLocalOrigin("#sh-b6-arm-r", 0, 0) }}, {{ rotation: -92, transformOrigin: shLocalOrigin("#sh-b6-arm-r", 0, 0), duration: {lift_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});
      tl.fromTo("#sh-b6-forearm-r", {{ rotation: -38, transformOrigin: shLocalOrigin("#sh-b6-forearm-r", 0, 0) }}, {{ rotation: -30, transformOrigin: shLocalOrigin("#sh-b6-forearm-r", 0, 0), duration: {forearm_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + forearm_off:.2f});
      tl.fromTo("#sh-b6-arm-l", {{ rotation: -40, transformOrigin: shLocalOrigin("#sh-b6-arm-l", 0, 0) }}, {{ rotation: -100, transformOrigin: shLocalOrigin("#sh-b6-arm-l", 0, 0), duration: {lift_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.05:.2f});
      tl.fromTo("#sh-b6-forearm-l", {{ rotation: -36, transformOrigin: shLocalOrigin("#sh-b6-forearm-l", 0, 0) }}, {{ rotation: -26, transformOrigin: shLocalOrigin("#sh-b6-forearm-l", 0, 0), duration: {forearm_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + forearm_off + 0.04:.2f});
{chr(10).join(ray_tweens_lines)}
{chr(10).join(cloud_tweens_lines)}
{chr(10).join(bird_tweens_lines)}
{chr(10).join(shard_tweens_lines)}
{chr(10).join(star_tweens_lines)}
{chr(10).join(grass_tweens_lines)}"""
    return markup, tweens
