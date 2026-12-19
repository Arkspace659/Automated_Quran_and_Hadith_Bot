"""Six additional enclosed, richly detailed Split-Horizon panoramic scenes (Beats 7-12).

Expands the modular panoramic scene library from 6 to 12 distinct environments so
every Quran, Hadith, Dua, Rabbana Dua, and Seerah Reel feels fresh and non-repetitive:
  - Beat 7  (crescent_oasis): Desert oasis at night with swaying date palms, giant crescent moon, reflective pool & fireflies
  - Beat 8  (mountain_cave): Cave of Reflection (Hira / Al-Kahf) with rocky cavern archway, silver moonbeam & resting lantern
  - Beat 9  (rain_garden): Mercy Rain (Ghayth) with 26 falling silver-gold rain streaks, blooming garden & pool ripples
  - Beat 10 (ocean_horizon): Vast starlit sea with 4 rolling wave ribbons, shimmering moonlight column, gliding dhow & cliffside traveler
  - Beat 11 (mihrab_courtyard): Grand Islamic arcade courtyard with twin minarets, grand dome, glowing arch & prayerful stillness
  - Beat 12 (starlit_dunes): Sweeping golden-indigo desert dunes, 4-point diffraction Guiding Star, sand ribbons & lantern walker
"""

from __future__ import annotations

import math
import random

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import (
    build_floating_motes,
    build_ripple_rings_tweens,
    build_shadow_pulse_tweens,
    build_standing_gesture_tweens,
    build_vessel_buoyancy_tweens,
    build_walking_kinematics_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_arcade_courtyard_svg,
    build_layered_dhow_svg,
    build_ribbed_dome_svg,
    build_tiered_minaret_svg,
)


def _finite_repeat(window_dur: float, half_cycle_dur: float) -> int:
    if half_cycle_dur <= 0 or window_dur <= half_cycle_dur:
        return 0
    return max(0, math.floor(window_dur / half_cycle_dur) - 1)


def _capped_cycle(window_dur: float, ideal_step: float) -> tuple[float, int]:
    safe_win = max(0.20, float(window_dur))
    step = min(ideal_step, safe_win)
    return round(step, 2), _finite_repeat(safe_win, step)


def _palm_tree_svg(palm_id: str, x: int, base_y: int, lean: float, scale: float = 1.0) -> str:
    """Build a sculpted swaying oasis date palm silhouette."""
    tip_x = round(lean * 42.0, 1)
    tip_y = -320.0
    fronds = [
        f"M{tip_x} {tip_y} Q{tip_x - 75} {tip_y - 48} {tip_x - 138} {tip_y + 22}",
        f"M{tip_x} {tip_y} Q{tip_x - 86} {tip_y - 12} {tip_x - 132} {tip_y + 68}",
        f"M{tip_x} {tip_y} Q{tip_x - 40} {tip_y - 78} {tip_x - 95} {tip_y - 42}",
        f"M{tip_x} {tip_y} Q{tip_x + 42} {tip_y - 76} {tip_x + 102} {tip_y - 36}",
        f"M{tip_x} {tip_y} Q{tip_x + 82} {tip_y - 44} {tip_x + 142} {tip_y + 28}",
        f"M{tip_x} {tip_y} Q{tip_x + 86} {tip_y - 8} {tip_x + 126} {tip_y + 72}",
    ]
    frond_paths = "\n".join(
        f'                <path d="{d}" fill="none" stroke="#08121f" stroke-width="11" stroke-linecap="round"/>'
        f'<path d="{d}" fill="none" stroke="#f4c465" stroke-width="1.3" opacity="0.28" stroke-linecap="round"/>'
        for d in fronds
    )
    return f"""
            <g transform="translate({x}, {base_y}) scale({scale})">
              <g id="{palm_id}">
                <path d="M-12 0 Q{tip_x * 0.45:.1f} -160 {tip_x - 5:.1f} {tip_y:.1f} L{tip_x + 5:.1f} {tip_y:.1f} Q{tip_x * 0.45 + 10:.1f} -160 12 0 Z" fill="#07101c"/>
                <path d="M-4 0 Q{tip_x * 0.45:.1f} -160 {tip_x:.1f} {tip_y:.1f}" fill="none" stroke="#f4c465" stroke-width="1.4" opacity="0.22"/>
{frond_paths}
              </g>
            </g>"""


def build_beat_7_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 7 (crescent_oasis): Desert oasis at night with swaying palms, crescent moon, reflective pool & 18 fireflies."""
    rng = random.Random(707)
    gy = STAGE_GROUND_Y

    fireflies_svg: list[str] = []
    fireflies_tw: list[str] = []
    for i in range(18):
        cx = rng.randint(180, 900)
        cy = rng.randint(610, gy - 20)
        r = round(rng.uniform(2.0, 4.8), 1)
        fill = "#ffe5a3" if i % 2 == 0 else "#99f6e4"
        fireflies_svg.append(
            f'            <circle id="sh-b7-ff-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="0.72" filter="url(#sh-bokeh-blur)"/>'
        )
        dx = (-1 if i % 2 == 0 else 1) * rng.randint(14, 34)
        dy = rng.randint(28, 72)
        step, reps = _capped_cycle(dur, 1.55 + (i % 4) * 0.28)
        fireflies_tw.append(
            f'      tl.fromTo("#sh-b7-ff-{i}", {{ x: 0, y: 12, opacity: 0.28 }}, {{ x: {dx}, y: -{dy}, opacity: 0.96, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.14:.2f});'
        )

    markup = f"""
          <!-- Beat 7: Crescent Oasis — giant crescent moon, swaying date palms, reflective oasis pool & fireflies -->
          <g id="sh-beat-7" opacity="0">
            <circle id="sh-b7-moon-halo" cx="540" cy="300" r="245" fill="url(#sh-gold-aura)" opacity="0.62"/>
            <g id="sh-b7-crescent" transform="translate(540, 290)">
              <path d="M22 -74 A76 76 0 1 0 22 74 A58 58 0 1 1 22 -74 Z" fill="#fff3c4" opacity="0.94"/>
              <path d="M22 -74 A76 76 0 1 0 22 74 A58 58 0 1 1 22 -74 Z" fill="#f4c465" opacity="0.32" filter="url(#sh-bokeh-blur)"/>
            </g>

            <!-- Soft oasis dunes framing the water basin -->
            <path d="M0 1094 L0 948 Q195 896 375 975 Q540 1040 725 972 Q910 904 1080 950 L1080 1094 Z" fill="#091524" opacity="0.90"/>
            <ellipse id="sh-b7-pool-glow" cx="560" cy="{gy + 2}" rx="310" ry="26" fill="url(#sh-gold-aura)" opacity="0.54"/>
            <ellipse id="sh-b7-ripple-0" cx="560" cy="{gy + 4}" rx="135" ry="11" fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.52"/>
            <ellipse id="sh-b7-ripple-1" cx="560" cy="{gy + 4}" rx="225" ry="17" fill="none" stroke="#99f6e4" stroke-width="1.2" opacity="0.38"/>

            <!-- Swaying date palms on left and right banks -->
{_palm_tree_svg("sh-b7-palm-l", 185, gy + 12, 0.9, 1.04)}
{_palm_tree_svg("sh-b7-palm-r", 895, gy + 12, -0.95, 0.96)}
{chr(10).join(fireflies_svg)}
            <!-- Contemplative kneeling traveler beside the oasis water -->
{build_articulated_figure("sh-b7", 458, gy, pose="kneeling", scale=1.50, rim_color="#ffe5a3")}
          </g>"""

    palm_step, palm_reps = _capped_cycle(dur, 2.65)
    rip_step, rip_reps = _capped_cycle(dur, 2.20)
    moon_step, moon_reps = _capped_cycle(dur, 2.80)
    breath_step, breath_reps = _capped_cycle(dur, 2.00)

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b7-moon-halo", {{ scale: 0.92, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.78, transformOrigin: "50% 50%", duration: {moon_step:.2f}, repeat: {moon_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b7-palm-l", {{ rotation: -2.4, transformOrigin: "50% 100%" }}, {{ rotation: 2.8, transformOrigin: "50% 100%", duration: {palm_step:.2f}, repeat: {palm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b7-palm-r", {{ rotation: 2.2, transformOrigin: "50% 100%" }}, {{ rotation: -2.6, transformOrigin: "50% 100%", duration: {palm_step:.2f}, repeat: {palm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        f'      tl.fromTo("#sh-b7-ripple-0", {{ scale: 0.72, opacity: 0.60, transformOrigin: "50% 50%" }}, {{ scale: 1.42, opacity: 0.0, transformOrigin: "50% 50%", duration: {rip_step:.2f}, repeat: {rip_reps}, ease: "power1.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b7-ripple-1", {{ scale: 0.72, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.38, opacity: 0.0, transformOrigin: "50% 50%", duration: {rip_step:.2f}, repeat: {rip_reps}, ease: "power1.out", immediateRender: false }}, {t0 + min(0.7, dur * 0.25):.2f});',
        f'      tl.fromTo("#sh-b7-breath", {{ y: 0, scaleY: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.4, scaleY: 1.024, transformOrigin: "50% 100%", duration: {breath_step:.2f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b7-arm-r", {{ rotation: -36, transformOrigin: shLocalOrigin("#sh-b7-arm-r", 0, 0) }}, {{ rotation: -78, transformOrigin: shLocalOrigin("#sh-b7-arm-r", 0, 0), duration: {min(1.6, dur * 0.4):.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b7-arm-l", {{ rotation: -40, transformOrigin: shLocalOrigin("#sh-b7-arm-l", 0, 0) }}, {{ rotation: -84, transformOrigin: shLocalOrigin("#sh-b7-arm-l", 0, 0), duration: {min(1.6, dur * 0.4):.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08:.2f});',
        *fireflies_tw,
    ])
    return markup, tweens


def build_beat_8_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 8 (mountain_cave): Cave of Reflection (Hira / Al-Kahf) with rocky arch, moonbeam & resting lantern."""
    rng = random.Random(808)
    gy = STAGE_GROUND_Y

    motes_svg: list[str] = []
    motes_tw: list[str] = []
    for i in range(20):
        cx = rng.randint(260, 820)
        cy = rng.randint(310, gy - 40)
        r = round(rng.uniform(1.6, 4.2), 1)
        fill = "#e0f2fe" if i % 2 == 0 else "#ffe5a3"
        motes_svg.append(
            f'            <circle id="sh-b8-mote-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="0.62"/>'
        )
        step, reps = _capped_cycle(dur, 1.9 + (i % 4) * 0.32)
        motes_tw.append(
            f'      tl.fromTo("#sh-b8-mote-{i}", {{ y: 18, x: -10, opacity: 0.22 }}, {{ y: -48, x: 14, opacity: 0.90, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.12:.2f});'
        )

    markup = f"""
          <!-- Beat 8: Mountain Cave of Reflection — rocky cavern mouth, diagonal moonbeam, resting brass lantern -->
          <g id="sh-beat-8" opacity="0">
            <!-- Diagonal silver-gold moonbeam streaming through the cavern opening -->
            <polygon id="sh-b8-moonbeam" points="610,140 830,190 540,1094 240,1094" fill="url(#sh-beam-grad)" opacity="0.42" filter="url(#sh-soft-blur)"/>
            <polygon id="sh-b8-moonbeam-core" points="655,155 775,185 480,1094 340,1094" fill="#e0f2fe" opacity="0.16" filter="url(#sh-bokeh-blur)"/>

            <!-- Sculpted dark basalt cavern arch framing the starry night opening -->
            <path id="sh-b8-cave-arch"
                  d="M0 0 L1080 0 L1080 1094 L925 1094 L910 835 L952 620 L875 410 L750 250 L565 182 L360 228 L215 390 L145 615 L178 860 L142 1094 L0 1094 Z"
                  fill="#050912" opacity="0.90"/>
            <path d="M168 1094 L196 865 L168 625 L235 405 L372 252 L565 206 L738 272 L855 424 L924 624 L886 840 L902 1094"
                  fill="none" stroke="#93c5fd" stroke-width="2.0" opacity="0.24"/>

            <!-- Resting brass lantern on stone ledge -->
            <g id="sh-b8-lantern" transform="translate(685, {gy - 46})">
              <circle id="sh-b8-lantern-halo" cx="0" cy="20" r="105" fill="url(#sh-gold-aura)" opacity="0.62"/>
              <path d="M-12 6 L12 6 L16 34 L8 46 L-8 46 L-16 34 Z" fill="#0b101d" stroke="#f4c465" stroke-width="1.8"/>
              <polygon id="sh-b8-lantern-core" points="-7,12 7,12 9,32 0,41 -9,32" fill="#fff3c4" opacity="0.92"/>
            </g>
{chr(10).join(motes_svg)}
            <!-- Kneeling figure in serene cavern reflection -->
{build_articulated_figure("sh-b8", 478, gy, pose="kneeling", scale=1.52, rim_color="#bae6fd")}
          </g>"""

    beam_step, beam_reps = _capped_cycle(dur, 2.50)
    fl_step, fl_reps = _capped_cycle(dur, 0.78)
    breath_step, breath_reps = _capped_cycle(dur, 1.95)

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b8-moonbeam", {{ opacity: 0.28, x: -12 }}, {{ opacity: 0.56, x: 12, duration: {beam_step:.2f}, repeat: {beam_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b8-lantern-halo", {{ scale: 0.88, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.82, transformOrigin: "50% 50%", duration: {fl_step * 2:.2f}, repeat: {_finite_repeat(dur, fl_step * 2)}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b8-lantern-core", {{ opacity: 0.74 }}, {{ opacity: 1.0, duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b8-breath", {{ y: 0, scaleY: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.5, scaleY: 1.025, transformOrigin: "50% 100%", duration: {breath_step:.2f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b8-head", {{ rotation: 4.0, transformOrigin: "50% 100%" }}, {{ rotation: -6.5, transformOrigin: "50% 100%", duration: {beam_step:.2f}, repeat: {beam_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *motes_tw,
    ])
    return markup, tweens


def build_beat_9_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 9 (rain_garden): Mercy Rain (Ghayth) with 26 falling silver-gold streaks, blooming shrubs & ripples."""
    rng = random.Random(909)
    gy = STAGE_GROUND_Y

    rain_svg: list[str] = []
    rain_tw: list[str] = []
    for i in range(26):
        x = rng.randint(80, 1000)
        y = rng.randint(120, 740)
        length = rng.randint(46, 98)
        op = round(rng.uniform(0.24, 0.62), 2)
        stroke = "#bae6fd" if i % 3 != 0 else "#ffe5a3"
        rain_svg.append(
            f'            <line id="sh-b9-rain-{i}" x1="{x}" y1="{y}" x2="{x - 16}" y2="{y + length}" '
            f'stroke="{stroke}" stroke-width="1.6" stroke-linecap="round" opacity="{op}"/>'
        )
        r_step, r_reps = _capped_cycle(dur, round(0.75 + (i % 5) * 0.14, 2))
        rain_tw.append(
            f'      tl.fromTo("#sh-b9-rain-{i}", {{ x: 24, y: -120, opacity: 0.0 }}, {{ x: -48, y: 240, opacity: {op}, duration: {r_step:.2f}, repeat: {r_reps}, ease: "none", immediateRender: false }}, {t0 + (i % 7) * 0.09:.2f});'
        )

    splashes_svg: list[str] = []
    splashes_tw: list[str] = []
    for idx, sx in enumerate((280, 460, 650, 810)):
        splashes_svg.append(
            f'            <ellipse id="sh-b9-splash-{idx}" cx="{sx}" cy="{gy + 4}" rx="44" ry="7" fill="none" stroke="#99f6e4" stroke-width="1.4" opacity="0.52"/>'
        )
        s_step, s_reps = _capped_cycle(dur, 1.35 + idx * 0.18)
        splashes_tw.append(
            f'      tl.fromTo("#sh-b9-splash-{idx}", {{ scale: 0.4, opacity: 0.68, transformOrigin: "50% 50%" }}, {{ scale: 1.85, opacity: 0.0, transformOrigin: "50% 50%", duration: {s_step:.2f}, repeat: {s_reps}, ease: "power1.out", immediateRender: false }}, {t0 + idx * 0.28:.2f});'
        )

    markup = f"""
          <!-- Beat 9: Mercy Rain Garden — luminous rain clouds, 26 diagonal silver-gold rain streaks, blooming shrubs & pool ripples -->
          <g id="sh-beat-9" opacity="0">
            <!-- Luminous mercy mist clouds -->
            <ellipse id="sh-b9-cloud-0" cx="310" cy="235" rx="220" ry="56" fill="#5eead4" opacity="0.14" filter="url(#sh-canopy-blur)"/>
            <ellipse id="sh-b9-cloud-1" cx="760" cy="265" rx="240" ry="62" fill="#bae6fd" opacity="0.14" filter="url(#sh-canopy-blur)"/>
            <ellipse id="sh-b9-cloud-2" cx="540" cy="195" rx="260" ry="52" fill="#ffe5a3" opacity="0.10" filter="url(#sh-canopy-blur)"/>

            <!-- Blooming garden foliage silhouettes framing courtyard pool -->
            <path d="M0 1094 L0 865 Q110 818 195 900 Q265 968 310 1062 L310 1094 Z" fill="#0c2224" opacity="0.92"/>
            <path d="M1080 1094 L1080 860 Q965 815 885 898 Q815 968 770 1062 L770 1094 Z" fill="#0c2224" opacity="0.92"/>
            <ellipse cx="540" cy="{gy + 4}" rx="340" ry="22" fill="url(#sh-dome-glow)" opacity="0.62"/>
{chr(10).join(rain_svg)}
{chr(10).join(splashes_svg)}
            <!-- Standing figure welcoming the mercy rain with uplifted palms -->
{build_articulated_figure("sh-b9", 540, gy, pose="standing", show_arms=True, scale=1.52, rim_color="#99f6e4")}
          </g>"""

    cloud_step, cloud_reps = _capped_cycle(dur, 3.20)
    gesture_dur = round(min(1.60, max(0.38, dur * 0.36)), 2)

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b9-cloud-0", {{ x: -24 }}, {{ x: 28, duration: {cloud_step:.2f}, repeat: {cloud_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b9-cloud-1", {{ x: 26 }}, {{ x: -26, duration: {cloud_step:.2f}, repeat: {cloud_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b9-arm-r", {{ rotation: 6, transformOrigin: shLocalOrigin("#sh-b9-arm-r", 0, 0) }}, {{ rotation: -74, transformOrigin: shLocalOrigin("#sh-b9-arm-r", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b9-forearm-r", {{ rotation: -12, transformOrigin: shLocalOrigin("#sh-b9-forearm-r", 0, 0) }}, {{ rotation: -42, transformOrigin: shLocalOrigin("#sh-b9-forearm-r", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08:.2f});',
        f'      tl.fromTo("#sh-b9-arm-l", {{ rotation: 8, transformOrigin: shLocalOrigin("#sh-b9-arm-l", 0, 0) }}, {{ rotation: -80, transformOrigin: shLocalOrigin("#sh-b9-arm-l", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.05:.2f});',
        f'      tl.fromTo("#sh-b9-head", {{ rotation: 4.0, transformOrigin: "50% 100%" }}, {{ rotation: -9.0, transformOrigin: "50% 100%", duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        *rain_tw,
        *splashes_tw,
    ])
    return markup, tweens


def build_beat_10_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 10 (ocean_horizon): Vast moonlit sea with drifting clouds, shimmering column, buoyant dhow, layered swells & sculpted cliff traveler."""
    gy = STAGE_GROUND_Y
    cliff_y = gy - 82
    dhow_cx, dhow_cy, dhow_scale = 656, 876, 0.88
    dhow_water_y = round(dhow_cy + 16.0 * dhow_scale, 1)

    motes_svg, motes_tw = build_floating_motes(
        "sh-b10",
        t0,
        dur,
        seed=1010,
        count=12,
        x_min=180,
        x_max=960,
        y_min=440,
        y_max=835,
        palette=("#fffbeb", "#bae6fd", "#99f6e4"),
        rise=32.0,
    )

    # Shimmering horizontal moonlight reflection bars narrowing toward the horizon
    shimmer_specs = [
        (740, 852, 24, 0.56),
        (736, 868, 34, 0.48),
        (744, 886, 46, 0.42),
        (735, 908, 62, 0.36),
        (742, 934, 78, 0.34),
        (738, 962, 96, 0.30),
        (745, 992, 118, 0.28),
        (736, 1026, 144, 0.24),
        (742, 1060, 170, 0.22),
    ]
    shimmer_svg: list[str] = []
    shimmer_tw: list[str] = []
    for i, (sx, sy, half_w, base_op) in enumerate(shimmer_specs):
        col = "#fffbeb" if i < 4 else ("#ffe5a3" if i % 2 == 0 else "#ccfbf1")
        sw = 2.6 if i < 3 else (2.1 if i < 6 else 1.7)
        shimmer_svg.append(
            f'            <line id="sh-b10-shim-{i}" x1="{sx - half_w}" y1="{sy}" x2="{sx + half_w}" y2="{sy}" '
            f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{base_op:.2f}"/>'
        )
        s_step, s_reps = capped_cycle(dur, 1.55 + (i % 4) * 0.26)
        drift = 8 + (i % 3) * 5
        shimmer_tw.append(
            f'      tl.fromTo("#sh-b10-shim-{i}", {{ x: {-drift}, scaleX: 0.86, opacity: {base_op * 0.48:.2f}, transformOrigin: "50% 50%" }}, '
            f'{{ x: {drift}, scaleX: 1.14, opacity: {min(0.92, base_op * 1.45):.2f}, transformOrigin: "50% 50%", '
            f'duration: {s_step:.2f}, repeat: {s_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.14:.2f});'
        )

    w_step, w_reps = capped_cycle(dur, 2.35)
    c_step, c_reps = capped_cycle(dur, 3.80)
    m_step, m_reps = capped_cycle(dur, 2.85)
    shaft_step, shaft_reps = capped_cycle(dur, 2.60)

    markup = f"""
          <!-- Beat 10: Ocean Horizon — starlit sea, feathered atmospheric shafts, drifting clouds, buoyant dhow & cliffside traveler -->
          <g id="sh-beat-10" opacity="0">
            <!-- Smooth feathered sky shafts anchored at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b10-shaft-gold" points="650,0 845,0 915,855 565,855" fill="url(#sh-ray-soft-gold)" opacity="0.54"/>
            <polygon id="sh-b10-shaft-teal" points="480,0 675,0 635,850 385,850" fill="url(#sh-ray-soft-teal)" opacity="0.28"/>

            <!-- Full moon key light (right-upper sky: x=740, y=295) -->
            <circle id="sh-b10-moon-halo" cx="740" cy="295" r="228" fill="url(#sh-gold-aura)" opacity="0.58"/>
            <circle cx="740" cy="295" r="52" fill="#fde68a" opacity="0.22"/>
            <circle cx="740" cy="295" r="46" fill="#fffbeb" opacity="0.94"/>
            <!-- Subtle moon terminator shadow craters (away from glowing rim) -->
            <circle cx="726" cy="285" r="10" fill="#cbd5e1" opacity="0.18"/>
            <circle cx="744" cy="309" r="7" fill="#cbd5e1" opacity="0.16"/>
            <circle cx="755" cy="286" r="5" fill="#cbd5e1" opacity="0.12"/>

            <!-- Layered moonlit horizon clouds with warm moon-facing rim edges -->
            <g id="sh-b10-cloud-l" opacity="0.76">
              <path d="M25 560 Q85 520 165 538 Q228 492 318 524 Q372 522 418 560 Z" fill="#0d1d33"/>
              <path d="M165 538 Q228 492 318 524 Q372 522 418 560" fill="none" stroke="#93c5fd" stroke-width="1.4" opacity="0.34"/>
              <path d="M25 560 L418 560" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.22"/>
            </g>
            <g id="sh-b10-cloud-r" opacity="0.80">
              <path d="M635 612 Q705 564 785 586 Q852 544 938 576 Q1002 572 1068 612 Z" fill="#10233c"/>
              <path d="M635 612 Q705 564 785 586 Q852 544 938 576" fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.42"/>
              <path d="M705 574 Q748 566 785 586" fill="none" stroke="#fffbeb" stroke-width="1.1" opacity="0.36"/>
            </g>
            <path d="M-20 792 Q240 760 510 784 T1100 772 L1100 842 L-20 842 Z" fill="#0a1c33" opacity="0.54"/>

            {motes_svg}

            <!-- Horizon mist band & vast sapphire sea sheet -->
            <ellipse cx="740" cy="842" rx="340" ry="30" fill="url(#sh-gold-aura)" opacity="0.36"/>
            <rect x="-40" y="838" width="1160" height="256" fill="url(#sh-sea-sapphire)"/>
            <line x1="-20" y1="839" x2="1100" y2="839" stroke="#99f6e4" stroke-width="1.4" opacity="0.36"/>
            <line x1="560" y1="839" x2="920" y2="839" stroke="#ffe5a3" stroke-width="1.8" opacity="0.54"/>

            <!-- Elongated shimmering moonlight water reflection column (#sh-reflection-fade) -->
            <polygon id="sh-b10-moon-refl" points="694,839 786,839 918,1094 562,1094" fill="url(#sh-reflection-fade)" opacity="0.72"/>
            <polygon points="718,839 762,839 832,1094 648,1094" fill="url(#sh-reflection-fade)" opacity="0.56"/>

            <!-- Far rolling horizon swell behind the gliding dhow -->
            <path id="sh-b10-wave-0" d="M-80 1094 L-80 864 Q120 846 310 866 T700 860 T1080 868 L1180 864 L1180 1094 Z" fill="url(#sh-sea-emerald)" opacity="0.48"/>
            <path d="M520 862 Q680 854 880 864" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.36"/>

            <!-- Shimmering horizontal moonlit water ripples -->
{chr(10).join(shimmer_svg)}

            <!-- Grounded keel AO shadow & expanding bow wake ripples -->
            <ellipse id="sh-b10-dhow-shadow" cx="{dhow_cx}" cy="{dhow_water_y}" rx="98" ry="12" fill="url(#sh-shadow-ao)"/>
            <ellipse id="sh-b10-rip-0" cx="{dhow_cx}" cy="{dhow_water_y - 2}" rx="108" ry="9" fill="none" stroke="#99f6e4" stroke-width="1.2" opacity="0.42"/>
            <ellipse id="sh-b10-rip-1" cx="{dhow_cx}" cy="{dhow_water_y + 4}" rx="132" ry="12" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.30"/>

            <!-- Traditional planked dhow with buoyant reflection & swaying lantern -->
            {build_layered_dhow_svg("sh-b10-dhow", dhow_cx, dhow_cy, scale=dhow_scale, rim_color="#ffe5a3", sail_id="sh-b10-dhow-sail", reflection_id="sh-b10-dhow-refl", lantern_id="sh-b10-dhow-lan", include_reflection=True)}

            <!-- Deeper layered mid/foreground ocean swells with moonlight specular crest glints -->
            <g id="sh-b10-wave-1">
              <path d="M-80 1094 L-80 950 Q145 928 360 952 T760 946 T1120 956 L1180 950 L1180 1094 Z" fill="url(#sh-sea-sapphire)" opacity="0.92"/>
              <path d="M-40 950 Q145 928 360 952 T760 946 T1120 956" fill="none" stroke="#5eead4" stroke-width="1.5" opacity="0.34"/>
              <path d="M620 948 Q735 942 865 950" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.58" stroke-linecap="round"/>
              <path d="M120 942 Q210 936 290 946" fill="none" stroke="#93c5fd" stroke-width="1.2" opacity="0.28" stroke-linecap="round"/>
            </g>
            <g id="sh-b10-wave-2">
              <path d="M-80 1094 L-80 996 Q175 974 410 998 T820 992 T1160 1002 L1180 996 L1180 1094 Z" fill="#08162a" opacity="0.96"/>
              <path d="M-40 996 Q175 974 410 998 T820 992 T1160 1002" fill="none" stroke="#99f6e4" stroke-width="1.4" opacity="0.30"/>
              <path d="M600 994 Q745 988 905 998" fill="none" stroke="#ffe5a3" stroke-width="2.1" opacity="0.52" stroke-linecap="round"/>
              <path d="M905 1006 Q975 1002 1035 1008" fill="none" stroke="#5eead4" stroke-width="1.1" opacity="0.24" stroke-linecap="round"/>
            </g>
            <g id="sh-b10-wave-3">
              <path d="M-80 1094 L-80 1042 Q205 1024 445 1046 T860 1040 T1180 1048 L1180 1094 Z" fill="#040b16" opacity="0.99"/>
              <path d="M-40 1042 Q205 1024 445 1046 T860 1040 T1180 1048" fill="none" stroke="#93c5fd" stroke-width="1.3" opacity="0.26"/>
              <path d="M585 1042 Q748 1036 930 1046" fill="none" stroke="#fff3c4" stroke-width="1.8" opacity="0.44" stroke-linecap="round"/>
            </g>

            <!-- Sculpted left basalt cliff promontory with right-facing moonlight bevels -->
            <g id="sh-b10-cliff">
              <path d="M0 1094 L0 976 L186 978 L302 982 L352 1018 L412 1052 L456 1094 Z" fill="#050a14"/>
              <!-- Shadowed left cliff face & mid-lit basalt strata facets -->
              <polygon points="0,1094 0,976 186,978 214,1040 170,1094" fill="#03070f"/>
              <polygon points="186,978 302,982 326,1042 214,1040" fill="#0b1526"/>
              <polygon points="302,982 352,1018 326,1042" fill="#132238"/>
              <polygon points="352,1018 412,1052 384,1094 326,1042" fill="#0f1c30"/>
              <!-- Single key-light moonlight rim strokes facing moon (740, 295) -->
              <path d="M186 978 L302 982 L352 1018 L412 1052 L454 1092" fill="none" stroke="#bae6fd" stroke-width="1.6" opacity="0.42"/>
              <path d="M242 980 L302 982 L352 1018" fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.56" stroke-linecap="round"/>
              <!-- Layered weathered stone edge & base AO where traveler stands -->
              <ellipse cx="388" cy="1090" rx="92" ry="14" fill="url(#sh-shadow-ao)"/>
            </g>

            <!-- Grounded contact shadow AO & leftward cast shadow away from moon (740, 295) -->
            <ellipse cx="252" cy="{cliff_y + 1}" rx="54" ry="10" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b10-cast" points="252,{cliff_y - 2} 244,{cliff_y + 4} 112,{cliff_y + 14} 138,{cliff_y + 2}"
                     fill="#02050c" opacity="0.64"/>

{build_articulated_figure("sh-b10", 252, cliff_y, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b10-moon-halo", {{ scale: 0.92, opacity: 0.46, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.72, transformOrigin: "50% 50%", duration: {m_step:.2f}, repeat: {m_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b10-shaft-gold", {{ opacity: 0.40 }}, {{ opacity: 0.68, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b10-shaft-teal", {{ opacity: 0.18 }}, {{ opacity: 0.36, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        f'      tl.fromTo("#sh-b10-cloud-l", {{ x: -20 }}, {{ x: 26, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b10-cloud-r", {{ x: 22 }}, {{ x: -22, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.25:.2f});',
        f'      tl.fromTo("#sh-b10-wave-0", {{ x: -16 }}, {{ x: 16, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b10-wave-1", {{ x: 20 }}, {{ x: -20, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.12:.2f});',
        f'      tl.fromTo("#sh-b10-wave-2", {{ x: -26 }}, {{ x: 26, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.20:.2f});',
        f'      tl.fromTo("#sh-b10-wave-3", {{ x: 18 }}, {{ x: -18, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.28:.2f});',
        f'      tl.fromTo("#sh-b10-moon-refl", {{ scaleX: 0.90, opacity: 0.56, transformOrigin: "50% 0%" }}, {{ scaleX: 1.12, opacity: 0.84, transformOrigin: "50% 0%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_vessel_buoyancy_tweens(
            "sh-b10-dhow",
            t0,
            dur,
            waterline_lx=0.0,
            waterline_ly=16.0,
            heave_px=6.5,
            pitch_deg=2.1,
            period_s=2.55,
            drift_x=18.0,
            sail_id="sh-b10-dhow-sail",
            reflection_id="sh-b10-dhow-refl",
            lantern_id="sh-b10-dhow-lan",
            shadow_id="sh-b10-dhow-shadow",
        ),
        build_ripple_rings_tweens("sh-b10", t0, dur, count=2, ideal_step=2.25, max_scale=1.40),
        *shimmer_tw,
        build_shadow_pulse_tweens("sh-b10-cast", t0, dur, period_s=2.60, shift_x=2.4, min_opacity=0.48, max_opacity=0.72, skew_deg=1.5),
        build_standing_gesture_tweens("sh-b10", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_11_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 11 (mihrab_courtyard): Grand Islamic arcade courtyard with twin minarets, warm arch windows & prayerful stillness."""
    rng = random.Random(1111)
    gy = STAGE_GROUND_Y

    motes_svg: list[str] = []
    motes_tw: list[str] = []
    for i in range(16):
        cx = rng.randint(220, 860)
        cy = rng.randint(420, gy - 40)
        r = round(rng.uniform(1.8, 4.4), 1)
        motes_svg.append(
            f'            <circle id="sh-b11-mote-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="#ffe5a3" opacity="0.65" filter="url(#sh-bokeh-blur)"/>'
        )
        step, reps = _capped_cycle(dur, 1.85 + (i % 4) * 0.25)
        motes_tw.append(
            f'      tl.fromTo("#sh-b11-mote-{i}", {{ y: 16, opacity: 0.22 }}, {{ y: -56, opacity: 0.94, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.14:.2f});'
        )

    markup = f"""
          <!-- Beat 11: Mihrab Courtyard — twin minarets, grand dome, triple Islamic horseshoe arches & prayerful stillness -->
          <g id="sh-beat-11" opacity="0">
            <circle id="sh-b11-dome-aura" cx="540" cy="640" r="320" fill="url(#sh-gold-aura)" opacity="0.46"/>

            <!-- Twin tiered minarets with carved muqarnas balconies & golden finials -->
            <g id="sh-b11-minaret-l">
              {build_tiered_minaret_svg(212, gy, height=640, width=38, rim_color="#f4c465", fill="#091324", tiers=2, crescent_r=8.5)}
            </g>
            <g id="sh-b11-minaret-r">
              {build_tiered_minaret_svg(868, gy, height=640, width=38, rim_color="#f4c465", fill="#091324", tiers=2, crescent_r=8.5)}
            </g>

            <!-- Central sculpted ribbed sanctuary dome & triple horseshoe arcade -->
            {build_ribbed_dome_svg(540, 740, radius_x=185, dome_h=245, drum_h=45, fill="#0b1629", rim_color="#f4c465", ribs=7, arcade_arches=7, fin_h=42)}

            <g id="sh-b11-arcade">
              {build_arcade_courtyard_svg(gy=gy, arch_count=3, rim_color="#f4c465", teal="#99f6e4", fill="#07101f", top_y=730, floor_y=gy, marble_floor=False)}
              <path d="M465 1064 L465 835 C465 775 505 745 540 732 C575 745 615 775 615 835 L615 1064 Z"
                    fill="url(#sh-gold-aura)" opacity="0.44"/>
              <path d="M465 1064 L465 835 C465 775 505 745 540 732 C575 745 615 775 615 835 L615 1064"
                    fill="none" stroke="#f4c465" stroke-width="2.2" opacity="0.62"/>
            </g>
{chr(10).join(motes_svg)}
            <!-- Serene standing worshiper in courtyard -->
{build_articulated_figure("sh-b11", 540, gy, pose="standing", show_arms=True, scale=1.50, rim_color="#ffe5a3")}
          </g>"""

    aura_step, aura_reps = _capped_cycle(dur, 2.40)
    breath_step, breath_reps = _capped_cycle(dur, 2.15)
    gesture_dur = round(min(1.5, max(0.35, dur * 0.35)), 2)

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b11-dome-aura", {{ scale: 0.90, opacity: 0.34, transformOrigin: "50% 60%" }}, {{ scale: 1.12, opacity: 0.64, transformOrigin: "50% 60%", duration: {aura_step:.2f}, repeat: {aura_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b11-breath", {{ y: 0, scaleY: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.2, scaleY: 1.022, transformOrigin: "50% 100%", duration: {breath_step:.2f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b11-arm-r", {{ rotation: 6, transformOrigin: shLocalOrigin("#sh-b11-arm-r", 0, 0) }}, {{ rotation: 18, transformOrigin: shLocalOrigin("#sh-b11-arm-r", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b11-forearm-r", {{ rotation: -12, transformOrigin: shLocalOrigin("#sh-b11-forearm-r", 0, 0) }}, {{ rotation: -116, transformOrigin: shLocalOrigin("#sh-b11-forearm-r", 0, 0), duration: {gesture_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.06:.2f});',
        *motes_tw,
    ])
    return markup, tweens


def build_beat_12_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 12 (starlit_dunes): Sculpted wind-rippled dunes, warm/cool moonlight shadow faces, horizon glow, Guiding Star & lantern traveler."""
    gy = STAGE_GROUND_Y

    motes_svg, motes_tw = build_floating_motes(
        "sh-b12",
        t0,
        dur,
        seed=1212,
        count=14,
        x_min=110,
        x_max=960,
        y_min=420,
        y_max=985,
        palette=("#fffbeb", "#ffe5a3", "#fde68a"),
        rise=38.0,
    )

    # Planted crescent footprints trailing behind the walker along the sand plane
    footprints_svg = "".join(
        f'<ellipse cx="{150 + i * 32}" cy="{gy + 4 + (i % 2) * 3}" rx="9" ry="2.6" '
        f'fill="#02050c" opacity="{0.14 + i * 0.05:.2f}"/>'
        for i in range(6)
    )

    markup = f"""
          <!-- Beat 12: Starlit Dunes — guiding star shaft, layered wind-rippled desert dunes, warm/cool faces & lantern walker -->
          <g id="sh-beat-12" opacity="0" data-pace="{pace}">
            <!-- Feathered atmospheric starlight shaft anchored at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b12-star-shaft" points="695,0 845,0 945,930 560,930" fill="url(#sh-ray-soft-gold)" opacity="0.46"/>
            <!-- Soft low warm horizon glow behind far desert ridge -->
            <ellipse cx="765" cy="882" rx="440" ry="125" fill="url(#sh-gold-aura)" opacity="0.34"/>

            <!-- Brilliant Guiding Star key light (x=765, y=295) with layered diffraction spikes -->
            <g id="sh-b12-guiding-star" transform="translate(765, 295)">
              <circle id="sh-b12-star-halo" cx="0" cy="0" r="158" fill="url(#sh-gold-aura)" opacity="0.68"/>
              <path d="M0 -42 L3 -3 L42 0 L3 3 L0 42 L-3 3 L-42 0 L-3 -3 Z" fill="#fde68a" opacity="0.44" transform="rotate(45)"/>
              <path id="sh-b12-star-rays" d="M0 -72 L6.5 -6.5 L72 0 L6.5 6.5 L0 72 L-6.5 6.5 L-72 0 L-6.5 -6.5 Z" fill="#fffbeb" opacity="0.94"/>
              <circle cx="0" cy="0" r="7.5" fill="#ffffff"/>
            </g>

            <!-- Distant atmospheric horizon slate ridge -->
            <path d="M-20 932 Q210 858 465 894 T915 862 L1100 886 L1100 1094 L-20 1094 Z" fill="#0d192e" opacity="0.72"/>

            <!-- Dune layer 1 (far): sculpted ridge with cool left shadow face & warm right lit face -->
            <path d="M-20 1094 L-20 930 Q180 852 385 906 Q620 842 865 892 Q975 878 1100 898 L1100 1094 Z" fill="#15233b"/>
            <path d="M-20 930 Q180 852 385 906 L310 960 L-20 972 Z" fill="#0c1628" opacity="0.88"/>
            <path d="M385 906 Q620 842 865 892 L820 956 L310 960 Z" fill="#1a2c48" opacity="0.72"/>
            <path d="M180 872 Q290 888 385 906 M620 864 Q745 874 865 892" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.34"/>

            <!-- Dune layer 2 (mid-far): sweeping barchan crest dividing shadow/lit faces + wind ripples -->
            <path d="M-20 1094 L-20 962 Q235 886 520 952 Q765 902 1100 946 L1100 1094 Z" fill="#0f1b30"/>
            <path d="M-20 962 Q235 886 520 952 L455 1016 L-20 1022 Z" fill="#091121" opacity="0.90"/>
            <path d="M520 952 Q765 902 1100 946 L1100 1006 L455 1016 Z" fill="#172740" opacity="0.76"/>
            <path d="M235 916 Q380 932 520 952 Q765 902 1100 946" fill="none" stroke="#f4c465" stroke-width="1.5" opacity="0.38"/>
            <!-- Delicate wind-ripple ridges on mid-far slope -->
            <path d="M565 964 Q690 944 820 958 M615 980 Q755 960 910 974 M720 938 Q835 924 955 936"
                  fill="none" stroke="#fde68a" stroke-width="1.0" opacity="0.20" stroke-linecap="round"/>
            <path d="M85 954 Q210 934 340 948 M125 972 Q255 954 385 968"
                  fill="none" stroke="#93c5fd" stroke-width="0.9" opacity="0.16" stroke-linecap="round"/>

            <!-- Dune layer 3 (midground hero dune behind traveler) -->
            <path d="M-20 1094 L-20 1012 Q285 944 605 1010 Q855 962 1100 990 L1100 1094 Z" fill="#0b1424"/>
            <path d="M-20 1012 Q285 944 605 1010 L548 1068 L-20 1068 Z" fill="#060c18" opacity="0.92"/>
            <path d="M605 1010 Q855 962 1100 990 L1100 1062 L548 1068 Z" fill="#142339" opacity="0.82"/>
            <path d="M-20 1012 Q285 944 605 1010 Q855 962 1100 990" fill="none" stroke="#f4c465" stroke-width="1.7" opacity="0.44"/>
            <path d="M605 1010 Q855 962 1040 982" fill="none" stroke="#fff3c4" stroke-width="1.4" opacity="0.54" stroke-linecap="round"/>
            <!-- Crisp wind-ripple striations across hero dune slope -->
            <path d="M585 1026 Q735 1002 905 1018 M640 1042 Q795 1022 965 1034 M195 998 Q340 982 480 1004 M110 1020 Q275 1000 440 1022"
                  fill="none" stroke="#fde68a" stroke-width="1.05" opacity="0.22" stroke-linecap="round"/>

            <!-- Shimmering wind-blown sand ribbons (lightweight translucent strokes, zero blur) -->
            <path id="sh-b12-sand-0" d="M65 964 Q275 918 495 956 T945 928" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.26" stroke-linecap="round"/>
            <path id="sh-b12-sand-1" d="M135 1014 Q385 972 645 1010 T1035 982" fill="none" stroke="#f4c465" stroke-width="1.7" opacity="0.22" stroke-linecap="round"/>
            <path id="sh-b12-sand-2" d="M220 924 Q435 894 670 920 T995 898" fill="none" stroke="#fffbeb" stroke-width="1.2" opacity="0.18" stroke-linecap="round"/>

            {motes_svg}

            <!-- Foreground desert floor plane with grounded ripples & footprints -->
            <path d="M-20 1094 L-20 1052 Q310 1036 585 1052 T1100 1044 L1100 1094 Z" fill="#060c17"/>
            <path d="M-20 1052 Q310 1036 585 1052 T1100 1044" fill="none" stroke="#f4c465" stroke-width="1.2" opacity="0.28"/>
            <path d="M90 1074 Q295 1062 510 1074 M620 1072 Q815 1060 995 1072"
                  fill="none" stroke="#fde68a" stroke-width="0.9" opacity="0.16" stroke-linecap="round"/>
            <g id="sh-b12-footprints">
              {footprints_svg}
            </g>

            <!-- Grounded desert waymarker cairn stones (right foreground) -->
            <g id="sh-b12-cairn">
              <ellipse cx="834" cy="1058" rx="46" ry="8" fill="url(#sh-shadow-ao)"/>
              <polygon points="824,1055 752,1065 764,1056 832,1051" fill="#02050c" opacity="0.58"/>
              <path d="M800 1058 L808 1036 L838 1032 L858 1046 L864 1058 Z" fill="#0b1526"/>
              <path d="M808 1036 L838 1032 L858 1046 L840 1056 L806 1054 Z" fill="#132238"/>
              <path d="M816 1034 L824 1018 L844 1017 L850 1033 Z" fill="#0e1a2e"/>
              <path d="M826 1017 L832 1007 L841 1007 L845 1018 Z" fill="#16263f"/>
              <!-- Warm right-side rim lighting facing Guiding Star (765, 295) -->
              <path d="M841 1007 L845 1018 L850 1033 L858 1046 L864 1058" fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.58" stroke-linecap="round"/>
            </g>

            <!-- Articulated walking traveler carrying lantern with grounded shadow & warm bounce -->
            <g id="sh-b12-walker-wrap">
              <ellipse cx="340" cy="{gy + 2}" rx="68" ry="11" fill="url(#sh-shadow-ao)"/>
              <polygon id="sh-b12-cast" points="342,{gy - 2} 332,{gy + 4} 178,{gy + 16} 214,{gy + 3}"
                       fill="#02050c" opacity="0.62"/>
              <ellipse id="sh-b12-bounce" cx="378" cy="{gy + 2}" rx="66" ry="12" fill="url(#sh-gold-aura)" opacity="0.46"/>
{build_articulated_figure("sh-b12", 340, gy, pose="walking", carry_lantern=True, scale=1.48, rim_color="#ffe5a3")}
            </g>
          </g>"""

    star_step, star_reps = capped_cycle(dur, 1.90)
    sand_step, sand_reps = capped_cycle(dur, 2.40)
    shaft_step, shaft_reps = capped_cycle(dur, 2.50)
    bounce_step, bounce_reps = capped_cycle(dur, 0.56)

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b12-star-halo", {{ scale: 0.86, opacity: 0.46, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.84, transformOrigin: "50% 50%", duration: {star_step:.2f}, repeat: {star_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b12-star-shaft", {{ opacity: 0.34 }}, {{ opacity: 0.60, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b12-star-rays", {{ scale: 0.90, rotation: -6, transformOrigin: "50% 50%" }}, {{ scale: 1.12, rotation: 6, transformOrigin: "50% 50%", duration: {star_step:.2f}, repeat: {star_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b12-sand-0", {{ x: -35, opacity: 0.14 }}, {{ x: 45, opacity: 0.34, duration: {sand_step:.2f}, repeat: {sand_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b12-sand-1", {{ x: -28, opacity: 0.12 }}, {{ x: 38, opacity: 0.28, duration: {sand_step:.2f}, repeat: {sand_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.30:.2f});',
        f'      tl.fromTo("#sh-b12-sand-2", {{ x: -22, opacity: 0.08 }}, {{ x: 32, opacity: 0.24, duration: {sand_step:.2f}, repeat: {sand_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.55:.2f});',
        f'      tl.fromTo("#sh-b12-bounce", {{ scaleX: 0.90, opacity: 0.32, transformOrigin: "50% 50%" }}, {{ scaleX: 1.14, opacity: 0.58, transformOrigin: "50% 50%", duration: {bounce_step:.2f}, repeat: {bounce_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b12-cast", t0, dur, period_s=2.40, shift_x=2.2, min_opacity=0.46, max_opacity=0.72, skew_deg=1.6),
        build_walking_kinematics_tweens("sh-b12", t0, dur, pace=pace, wrap_id="sh-b12-walker-wrap", start_x=-30, end_x=250, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens
