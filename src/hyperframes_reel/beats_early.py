"""Richly detailed Split-Horizon early beats (Beats 1-3).

Beat 1 — Sanctuary of Light: Ornate Islamic archway enclosure, celestial oculus skylight,
  swaying hanging brass lanterns, 5 volumetric light shafts, incense wisps, 20 spiral motes,
  and an articulated kneeling traveler lifting both hands in heartfelt du'a.
Beat 2 — The Golden Path: Layered moonlit mountain valley, distant minaret sanctuary,
  illuminated curved stepping-stone path, 3 comet arcs, pulsing guide orbs, swaying reeds,
  12 footstep dust/spark bursts, and a fully articulated walking/sprinting traveler with
  pendulum-swinging brass lantern and billowing cloak.
Beat 3 — The Crucible of Patience: Framing basalt canyon rocks, glowing cracked coal bed,
  3 organic S-wave flame layers (zero raw triangles), rising thermal smoke & shimmer waves,
  26 arcing embers, and a resolute standing traveler bracing against the thermal wind with
  a steadying arm gesture and billowing cloak.
"""

from __future__ import annotations

import math
import random

from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import _lo, build_walking_kinematics_tweens

# Ground baseline for foreground characters & props inside the 1080x1094 sky stage
# (leaves ~30px of atmospheric foreground margin above the 1094px horizon divider).
STAGE_GROUND_Y = 1064


def _finite_repeat(window_dur: float, half_cycle_dur: float) -> int:
    """Compute a deterministic finite repeat count that never overshoots window_dur."""
    if half_cycle_dur <= 0 or window_dur <= half_cycle_dur:
        return 0
    return max(0, math.floor(window_dur / half_cycle_dur) - 1)


def _clamped_step_and_repeats(window_dur: float, step_dur: float) -> tuple[float, int]:
    """Return a clamped cycle step duration and finite repeat count within window_dur."""
    safe_win = max(0.16, window_dur)
    clamped = round(min(step_dur, safe_win), 3)
    return clamped, _finite_repeat(safe_win, clamped)


def _hanging_lantern_svg(lantern_id: str, x: int, chain_top: int, chain_len: int, scale: float = 1.0) -> str:
    """Build an ornate suspended sanctuary brass lantern swinging from (x, chain_top)."""
    return f"""
            <g transform="translate({x}, {chain_top}) scale({scale})">
              <g id="{lantern_id}">
                <line x1="0" y1="0" x2="0" y2="{chain_len}" stroke="#d4a24a" stroke-width="1.8" opacity="0.62"/>
                <g transform="translate(0, {chain_len})">
                  <g id="{lantern_id}-body">
                    <circle id="{lantern_id}-halo" cx="0" cy="30" r="68" fill="url(#sh-gold-aura)" opacity="0.52"/>
                    <path d="M-10 8 Q0 -4 10 8 Z" fill="#131726" stroke="#f4c465" stroke-width="1.5"/>
                    <path d="M-14 8 L14 8 L18 36 L10 52 L-10 52 L-18 36 Z"
                          fill="#0b101d" stroke="#f4c465" stroke-width="1.8"/>
                    <polygon id="{lantern_id}-core"
                             points="-9,14 9,14 11,34 0,46 -11,34"
                             fill="#fff3c4" opacity="0.92"/>
                    <path id="{lantern_id}-flame" d="M0 16 Q6 28 0 38 Q-6 28 0 16 Z" fill="#fffbeb" opacity="0.90"/>
                    <circle cx="0" cy="30" r="18" fill="#f4c465" opacity="0.45" filter="url(#sh-bokeh-blur)"/>
                    <line x1="0" y1="8" x2="0" y2="52" stroke="#1a1f32" stroke-width="1.4" opacity="0.75"/>
                    <path d="M-7 52 L7 52 L0 64 Z" fill="#f4c465" opacity="0.80"/>
                  </g>
                </g>
              </g>
            </g>"""


def _curved_flame_path(x_left: float, x_right: float, y_base: float, tip_x: float, tip_y: float, lean: float = 32.0) -> str:
    """Generate a lush, billowing S-curved volumetric flame tongue SVG path."""
    h = y_base - tip_y
    w = x_right - x_left
    bulge = max(18.0, w * 0.42)
    c1x = x_left - bulge - lean * 0.35
    c1y = y_base - h * 0.32
    c2x = tip_x - lean * 1.15
    c2y = tip_y + h * 0.42
    c3x = tip_x + lean * 0.85
    c3y = tip_y + h * 0.34
    c4x = x_right + bulge + lean * 0.25
    c4y = y_base - h * 0.28
    return (
        f"M{x_left:.1f} {y_base:.1f} "
        f"C{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {tip_x:.1f} {tip_y:.1f} "
        f"C{c3x:.1f} {c3y:.1f} {c4x:.1f} {c4y:.1f} {x_right:.1f} {y_base:.1f} Z"
    )


def build_beat_1_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 1: Grand Sanctuary of Light — archway enclosure, oculus, swaying lanterns, 20 spiral motes, dual-arm du'a."""
    rng = random.Random(101)
    mote_specs: list[tuple[int, int, float, str, bool]] = []
    for i in range(20):
        cx = rng.randint(290, 790)
        cy = rng.randint(360, 1020)
        r = round(rng.uniform(1.8, 5.2), 1)
        fill = "#fffbeb" if i % 4 == 0 else ("#ffe5a3" if i % 3 != 2 else "#f4c465")
        soft = i % 3 == 0
        mote_specs.append((cx, cy, r, fill, soft))

    motes_svg = "\n".join(
        f'            <g id="sh-b1-mote-wrap-{i}">\n'
        f'              <circle id="sh-b1-mote-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="0.62"'
        f'{" filter=\"url(#sh-bokeh-blur)\"" if soft else ""}/>\n'
        f"            </g>"
        for i, (cx, cy, r, fill, soft) in enumerate(mote_specs)
    )

    wisps_data = [
        ("M410 1055 C380 960 445 895 415 805 C390 735 440 675 425 605", 0.22),
        ("M655 1058 C690 965 628 890 662 795 C685 725 635 660 652 585", 0.20),
        ("M540 1045 C512 945 574 865 538 765 C510 690 562 615 545 530", 0.16),
    ]
    wisps_svg = "\n".join(
        f'            <path id="sh-b1-wisp-{i}" d="{d}" fill="none" stroke="#ffe5a3" '
        f'stroke-width="7" stroke-linecap="round" opacity="{op}" filter="url(#sh-soft-blur)"/>'
        for i, (d, op) in enumerate(wisps_data)
    )

    markup = f"""
          <!-- Beat 1: Sanctuary of Light — Islamic pointed archway, celestial oculus, swaying lanterns, 5 volumetric shafts, kneeling du'a -->
          <g id="sh-beat-1">
            <!-- Celestial skylight oculus at top (seamless glow from y=0, no abrupt cutoff) -->
            <ellipse id="sh-b1-oculus-halo" cx="540" cy="0" rx="340" ry="165" fill="url(#sh-gold-aura)" opacity="0.68"/>
            <ellipse id="sh-b1-oculus-core" cx="540" cy="0" rx="185" ry="62" fill="#fff3c4" opacity="0.34" filter="url(#sh-soft-blur)"/>

            <!-- Layered Volumetric Light Shafts descending organically from the celestial oculus -->
            <polygon id="sh-b1-ray-far" points="320,0 760,0 1020,1094 60,1094" fill="url(#sh-beam-grad)" opacity="0.16" filter="url(#sh-canopy-blur)"/>
            <polygon id="sh-b1-ray-l" points="390,0 525,0 385,1094 145,1094" fill="url(#sh-beam-grad)" opacity="0.24" filter="url(#sh-soft-blur)"/>
            <polygon id="sh-b1-ray-r" points="555,0 690,0 935,1094 695,1094" fill="url(#sh-beam-grad)" opacity="0.24" filter="url(#sh-soft-blur)"/>
            <polygon id="sh-b1-beam" points="415,0 665,0 810,1094 270,1094" fill="url(#sh-beam-grad)" opacity="0.72" filter="url(#sh-bokeh-blur)"/>
            <polygon id="sh-b1-beam-core" points="475,0 605,0 680,1094 400,1094" fill="url(#sh-beam-grad)" opacity="0.38" filter="url(#sh-soft-blur)"/>

            <!-- Framing Islamic Pointed Mihrab Sanctuary Archway (cleanly framed beneath top badge pill) -->
            <g id="sh-b1-arch-frame">
              <path d="M0 0 L1080 0 L1080 1094 L942 1094 L942 560 C942 350 765 225 540 164 C315 225 138 350 138 560 L138 1094 L0 1094 Z"
                    fill="#060c18" opacity="0.88"/>
              <!-- Secondary inner recessed arch silhouette -->
              <path d="M108 1094 L108 570 C108 370 292 246 540 184 C788 246 972 370 972 570 L972 1094 L938 1094 L938 572 C938 386 768 270 540 212 C312 270 142 386 142 572 L142 1094 Z"
                    fill="#0a1325" opacity="0.92"/>
              <!-- Delicate gold geometric arch rim trim -->
              <path id="sh-b1-arch-rim"
                    d="M142 1094 L142 572 C142 386 312 270 540 212 C768 270 938 386 938 572 L938 1094"
                    fill="none" stroke="#f4c465" stroke-width="2.2" opacity="0.34"/>
              <path d="M168 1094 L168 580 C168 408 326 298 540 244 C754 298 912 408 912 580 L912 1094"
                    fill="none" stroke="#f4c465" stroke-width="1.1" stroke-dasharray="10 14" opacity="0.22"/>
              <!-- Column bases & subtle stepped sanctuary floor -->
              <rect x="0" y="1062" width="1080" height="32" fill="#050912" opacity="0.94"/>
              <line x1="120" y1="1062" x2="960" y2="1062" stroke="#f4c465" stroke-width="1.2" opacity="0.28"/>
            </g>

            <!-- Swaying ornate hanging sanctuary brass lanterns -->
{_hanging_lantern_svg("sh-b1-lantern-l", 232, 260, 150, 0.92)}
{_hanging_lantern_svg("sh-b1-lantern-r", 848, 260, 175, 0.88)}

            <!-- Pulsing caustic floor pool & sacred sanctuary ground rings -->
            <circle id="sh-b1-aura-1" cx="540" cy="910" r="305" fill="url(#sh-gold-aura)" opacity="0.48"/>
            <ellipse id="sh-b1-ground-halo" cx="536" cy="1064" rx="260" ry="32" fill="url(#sh-gold-aura)" opacity="0.66" filter="url(#sh-soft-blur)"/>
            <ellipse id="sh-b1-ground-core" cx="536" cy="1064" rx="135" ry="13" fill="#fff3c4" opacity="0.38" filter="url(#sh-bokeh-blur)"/>
            <ellipse id="sh-b1-floor-ring" cx="536" cy="1064" rx="195" ry="18" fill="none" stroke="#f4c465" stroke-width="1.5" opacity="0.35"/>

            <!-- Rising luminous incense / light-mist wisps -->
{wisps_svg}
            <!-- 20 spiraling golden light motes -->
{motes_svg}
            <!-- Expressive articulated kneeling traveler lifting both hands in du'a -->
{build_articulated_figure("sh-b1", 522, STAGE_GROUND_Y, pose="kneeling", scale=1.55, rim_color="#ffe5a3")}
          </g>"""

    safe_dur = max(0.5, float(dur))
    beam_step, beam_reps = _clamped_step_and_repeats(safe_dur, 2.50)
    core_step, core_reps = _clamped_step_and_repeats(safe_dur, 1.85)
    ray_l_step, ray_l_reps = _clamped_step_and_repeats(safe_dur, 2.95)
    ray_r_step, ray_r_reps = _clamped_step_and_repeats(safe_dur, 3.25)
    aura_step, aura_reps = _clamped_step_and_repeats(safe_dur, 2.15)
    halo_step, halo_reps = _clamped_step_and_repeats(safe_dur, 1.65)
    halo_core_step, halo_core_reps = _clamped_step_and_repeats(safe_dur, 1.35)
    ring_step, ring_reps = _clamped_step_and_repeats(safe_dur, 2.40)
    breath_step, breath_reps = _clamped_step_and_repeats(safe_dur, 1.65)
    cloak_step, cloak_reps = _clamped_step_and_repeats(safe_dur, 2.10)
    rim_step, rim_reps = _clamped_step_and_repeats(safe_dur, 1.45)
    lan_l_step, lan_l_reps = _clamped_step_and_repeats(safe_dur, 2.45)
    lan_r_step, lan_r_reps = _clamped_step_and_repeats(safe_dur, 2.85)
    lan_fl_step, lan_fl_reps = _clamped_step_and_repeats(safe_dur, 0.72)

    rise_dur = round(min(2.00, max(0.42, safe_dur * 0.34)), 2)
    rise_rem = round(max(0.0, safe_dur - rise_dur), 2)
    arm_dur = round(min(2.20, max(0.46, safe_dur * 0.38)), 2)
    arm_rem = round(max(0.0, safe_dur - arm_dur), 2)

    tween_lines: list[str] = [
        # Volumetric light shafts, celestial oculus & architectural trim shimmer
        f'      tl.fromTo("#sh-b1-oculus-halo", {{ scale: 0.92, opacity: 0.52, transformOrigin: "50% 0%" }}, {{ scale: 1.12, opacity: 0.84, transformOrigin: "50% 0%", duration: {aura_step:.3f}, repeat: {aura_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-arch-rim", {{ opacity: 0.22 }}, {{ opacity: 0.48, duration: {beam_step:.3f}, repeat: {beam_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-beam", {{ x: -16, scaleX: 0.94, opacity: 0.58 }}, {{ x: 14, scaleX: 1.06, opacity: 0.86, duration: {beam_step:.3f}, repeat: {beam_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 0%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-beam-core", {{ scaleX: 0.88, opacity: 0.26 }}, {{ scaleX: 1.14, opacity: 0.52, duration: {core_step:.3f}, repeat: {core_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 0%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-ray-l", {{ x: -24, skewX: -3.2, opacity: 0.14 }}, {{ x: 22, skewX: 2.0, opacity: 0.36, duration: {ray_l_step:.3f}, repeat: {ray_l_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 0%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-ray-r", {{ x: 24, skewX: 3.2, opacity: 0.14 }}, {{ x: -22, skewX: -2.0, opacity: 0.36, duration: {ray_r_step:.3f}, repeat: {ray_r_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 0%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-aura-1", {{ scale: 0.88, opacity: 0.36 }}, {{ scale: 1.20, opacity: 0.72, duration: {aura_step:.3f}, repeat: {aura_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 50%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-ground-halo", {{ scaleX: 0.88, scaleY: 0.90, opacity: 0.44 }}, {{ scaleX: 1.15, scaleY: 1.16, opacity: 0.86, duration: {halo_step:.3f}, repeat: {halo_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 50%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-ground-core", {{ scaleX: 0.86, opacity: 0.24 }}, {{ scaleX: 1.20, opacity: 0.56, duration: {halo_core_step:.3f}, repeat: {halo_core_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 50%" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-floor-ring", {{ scale: 0.78, opacity: 0.46, transformOrigin: "50% 50%" }}, {{ scale: 1.32, opacity: 0.0, transformOrigin: "50% 50%", duration: {ring_step:.3f}, repeat: {ring_reps}, ease: "power1.out" }}, {t0:.2f});',
        # Hanging sanctuary lanterns swinging with gentle pendulum inertia & warm candle flicker
        f'      tl.fromTo("#sh-b1-lantern-l", {{ rotation: -3.4, transformOrigin: "50% 0%" }}, {{ rotation: 3.4, transformOrigin: "50% 0%", duration: {lan_l_step:.3f}, repeat: {lan_l_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-lantern-r", {{ rotation: 3.0, transformOrigin: "50% 0%" }}, {{ rotation: -3.0, transformOrigin: "50% 0%", duration: {lan_r_step:.3f}, repeat: {lan_r_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-lantern-l-core", {{ opacity: 0.76 }}, {{ opacity: 1.0, duration: {lan_fl_step:.3f}, repeat: {lan_fl_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-lantern-r-core", {{ opacity: 0.98 }}, {{ opacity: 0.74, duration: {lan_fl_step:.3f}, repeat: {lan_fl_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        # Continuous organic breathing, flowing cloak breeze, and glowing rim-light on the kneeling figure
        f'      tl.fromTo("#sh-b1-breath", {{ y: 0, scaleY: 1.0, scaleX: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.8, scaleY: 1.028, scaleX: 1.012, transformOrigin: "50% 100%", duration: {breath_step:.3f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-cloak", {{ rotation: -2.2, skewX: -1.5, transformOrigin: "80% 0%" }}, {{ rotation: 3.2, skewX: 2.2, transformOrigin: "80% 0%", duration: {cloak_step:.3f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-head-rim", {{ opacity: 0.72 }}, {{ opacity: 1.0, duration: {rim_step:.3f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-shoulder-rim", {{ opacity: 0.48 }}, {{ opacity: 0.85, duration: {rim_step:.3f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut" }}, {t0:.2f});',
        # Phase 1: Reverent kneeling posture rise + dual-arm heartfelt du'a lift (pivoted cleanly at shLocalOrigin(0, 0))
        f'      tl.fromTo("#sh-b1-torso", {{ rotation: 7.5, transformOrigin: "50% 100%" }}, {{ rotation: -2.4, transformOrigin: "50% 100%", duration: {rise_dur:.2f}, ease: "power2.out" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-head", {{ rotation: 8.0, transformOrigin: "50% 100%" }}, {{ rotation: -10.5, transformOrigin: "50% 100%", duration: {rise_dur:.2f}, ease: "power2.out" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-arm-r", {{ rotation: -32, transformOrigin: shLocalOrigin("#sh-b1-arm-r", 0, 0) }}, {{ rotation: -84, transformOrigin: shLocalOrigin("#sh-b1-arm-r", 0, 0), duration: {arm_dur:.2f}, ease: "power2.out" }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b1-forearm-r", {{ rotation: -42, transformOrigin: shLocalOrigin("#sh-b1-forearm-r", 0, 0) }}, {{ rotation: -36, transformOrigin: shLocalOrigin("#sh-b1-forearm-r", 0, 0), duration: {max(0.25, arm_dur - 0.08):.2f}, ease: "power2.out" }}, {t0 + 0.08:.2f});',
        f'      tl.fromTo("#sh-b1-hand-r", {{ rotation: -10, transformOrigin: shLocalOrigin("#sh-b1-hand-r", 0, 0) }}, {{ rotation: 16, transformOrigin: shLocalOrigin("#sh-b1-hand-r", 0, 0), duration: {max(0.25, arm_dur - 0.12):.2f}, ease: "power2.out" }}, {t0 + 0.12:.2f});',
        f'      tl.fromTo("#sh-b1-arm-l", {{ rotation: -38, transformOrigin: shLocalOrigin("#sh-b1-arm-l", 0, 0) }}, {{ rotation: -92, transformOrigin: shLocalOrigin("#sh-b1-arm-l", 0, 0), duration: {max(0.25, arm_dur - 0.06):.2f}, ease: "power2.out" }}, {t0 + 0.06:.2f});',
        f'      tl.fromTo("#sh-b1-forearm-l", {{ rotation: -38, transformOrigin: shLocalOrigin("#sh-b1-forearm-l", 0, 0) }}, {{ rotation: -32, transformOrigin: shLocalOrigin("#sh-b1-forearm-l", 0, 0), duration: {max(0.25, arm_dur - 0.14):.2f}, ease: "power2.out" }}, {t0 + 0.14:.2f});',
    ]

    # Rising translucent incense/light-mist wisps
    for i in range(len(wisps_data)):
        w_step, w_reps = _clamped_step_and_repeats(safe_dur, round(2.4 + i * 0.45, 2))
        sx = -12 if i % 2 == 0 else 12
        tween_lines.append(
            f'      tl.fromTo("#sh-b1-wisp-{i}", {{ y: 38, x: {-sx}, opacity: 0.06 }}, {{ y: -95, x: {sx}, opacity: 0.28, duration: {w_step:.3f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut" }}, {t0 + i * 0.18:.2f});'
        )

    # Phase 2: Gentle contemplation breathing sway & floating supplication hands
    if rise_rem > 0.35:
        sway_step, sway_reps = _clamped_step_and_repeats(rise_rem, 1.65)
        head_delay = 0.08 if rise_rem > 0.45 else 0.0
        head_step, head_reps = _clamped_step_and_repeats(rise_rem - head_delay, 1.65)
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b1-torso", {{ rotation: -2.4, transformOrigin: "50% 100%" }}, {{ rotation: 0.8, transformOrigin: "50% 100%", duration: {sway_step:.3f}, repeat: {sway_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + rise_dur:.2f});',
                f'      tl.fromTo("#sh-b1-head", {{ rotation: -10.5, transformOrigin: "50% 100%" }}, {{ rotation: -6.2, transformOrigin: "50% 100%", duration: {head_step:.3f}, repeat: {head_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + rise_dur + head_delay:.2f});',
            ]
        )

    if arm_rem > 0.35:
        arm_sway_step, arm_sway_reps = _clamped_step_and_repeats(arm_rem, 1.60)
        forearm_delay = 0.10 if arm_rem > 0.48 else 0.0
        fa_step, fa_reps = _clamped_step_and_repeats(arm_rem - forearm_delay, 1.60)
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b1-arm-r", {{ rotation: -84, transformOrigin: shLocalOrigin("#sh-b1-arm-r", 0, 0) }}, {{ rotation: -76, transformOrigin: shLocalOrigin("#sh-b1-arm-r", 0, 0), duration: {arm_sway_step:.3f}, repeat: {arm_sway_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_dur:.2f});',
                f'      tl.fromTo("#sh-b1-forearm-r", {{ rotation: -36, transformOrigin: shLocalOrigin("#sh-b1-forearm-r", 0, 0) }}, {{ rotation: -44, transformOrigin: shLocalOrigin("#sh-b1-forearm-r", 0, 0), duration: {fa_step:.3f}, repeat: {fa_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_dur + forearm_delay:.2f});',
                f'      tl.fromTo("#sh-b1-arm-l", {{ rotation: -92, transformOrigin: shLocalOrigin("#sh-b1-arm-l", 0, 0) }}, {{ rotation: -84, transformOrigin: shLocalOrigin("#sh-b1-arm-l", 0, 0), duration: {arm_sway_step:.3f}, repeat: {arm_sway_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_dur:.2f});',
                f'      tl.fromTo("#sh-b1-forearm-l", {{ rotation: -32, transformOrigin: shLocalOrigin("#sh-b1-forearm-l", 0, 0) }}, {{ rotation: -40, transformOrigin: shLocalOrigin("#sh-b1-forearm-l", 0, 0), duration: {fa_step:.3f}, repeat: {fa_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + arm_dur + forearm_delay:.2f});',
            ]
        )

    # 20 spiraling golden light motes with staggered twinkling
    for i in range(20):
        stagger = round(min(safe_dur * 0.24, (i % 7) * 0.12), 2)
        m_rem = max(0.25, round(safe_dur - stagger, 2))
        rise_dist = 135 + (i % 6) * 34
        spiral_amp = (1 if i % 2 == 0 else -1) * (14 + (i % 4) * 6)
        spiral_step, spiral_reps = _clamped_step_and_repeats(m_rem, round(1.22 + (i % 4) * 0.28, 2))
        twinkle_step, twinkle_reps = _clamped_step_and_repeats(m_rem, round(0.70 + (i % 3) * 0.24, 2))
        twinkle_delay = round(min(m_rem * 0.2, (i % 4) * 0.08), 2)
        imm = ", immediateRender: false" if stagger > 0 else ""
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b1-mote-wrap-{i}", {{ y: 28 }}, {{ y: -{rise_dist}, duration: {m_rem:.2f}, ease: "sine.inOut"{imm} }}, {t0 + stagger:.2f});',
                f'      tl.fromTo("#sh-b1-mote-{i}", {{ x: {-spiral_amp} }}, {{ x: {spiral_amp}, duration: {spiral_step:.3f}, repeat: {spiral_reps}, yoyo: true, ease: "sine.inOut"{imm} }}, {t0 + stagger:.2f});',
                f'      tl.fromTo("#sh-b1-mote-{i}", {{ opacity: 0.16, scale: 0.65, transformOrigin: "50% 50%" }}, {{ opacity: 0.96, scale: 1.28, transformOrigin: "50% 50%", duration: {twinkle_step:.3f}, repeat: {twinkle_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + stagger + twinkle_delay:.2f});',
            ]
        )

    return markup, "\n".join(tween_lines)


def build_beat_2_markup_and_tweens(t0: float, dur: float, pace: str) -> tuple[str, str]:
    """Beat 2: The Golden Path — layered moonlit valley, distant sanctuary minaret, articulated lantern walker, 12 footstep sparks."""
    safe_dur = max(0.5, float(dur))
    is_sprint = pace == "sprint"

    # 4 guiding lantern orbs along the valley trail
    orb_coords = [(62, 862, 22), (195, 902, 18), (372, 916, 23), (585, 900, 17)]
    orbs_svg = "\n".join(
        f'            <g id="sh-b2-orb-{i}">\n'
        f'              <g id="sh-b2-orb-core-{i}">\n'
        f'                <circle cx="{x}" cy="{y}" r="{r * 2.6:.1f}" fill="url(#sh-gold-aura)" opacity="0.78"/>\n'
        f'                <circle cx="{x}" cy="{y}" r="{r * 0.44:.1f}" fill="#fffbeb" opacity="0.96" filter="url(#sh-bokeh-blur)"/>\n'
        f'                <circle cx="{x}" cy="{y}" r="{r * 0.85:.1f}" fill="none" stroke="#f4c465" stroke-width="1.2" opacity="0.45"/>\n'
        f"              </g>\n"
        f"            </g>"
        for i, (x, y, r) in enumerate(orb_coords)
    )

    # 6 luminous ascending diamond-rotated sanctuary light lanterns (preserving sh-b2-sq-0..5)
    square_coords = [
        (995, 940, 22, 0.34),
        (942, 888, 24, 0.42),
        (890, 836, 26, 0.52),
        (838, 782, 28, 0.62),
        (788, 728, 28, 0.72),
        (742, 672, 30, 0.82),
    ]
    squares_svg = "\n".join(
        f'            <g id="sh-b2-sq-wrap-{i}">\n'
        f'              <g id="sh-b2-sq-{i}">\n'
        f'                <circle cx="{sx + sz / 2:.1f}" cy="{sy + sz / 2:.1f}" r="{sz * 1.35:.1f}" fill="url(#sh-gold-aura)" opacity="{min(0.65, op * 0.75):.2f}"/>\n'
        f'                <rect x="{sx}" y="{sy}" width="{sz}" height="{sz}" rx="4" transform="rotate(45 {sx + sz / 2:.1f} {sy + sz / 2:.1f})" fill="#ffe5a3" stroke="#fffbeb" stroke-width="1.4" opacity="{op}"/>\n'
        f"              </g>\n"
        f"            </g>"
        for i, (sx, sy, sz, op) in enumerate(square_coords)
    )

    # Wind-swept roadside desert grass / reeds framing left & right foreground
    reed_specs = [
        (36, 1068, 78, -14),
        (64, 1070, 96, -8),
        (96, 1072, 64, 6),
        (134, 1074, 54, 12),
        (948, 1072, 68, -10),
        (986, 1070, 92, -6),
        (1022, 1068, 74, 8),
        (1054, 1068, 58, 14),
    ]
    reeds_svg = "\n".join(
        f'            <path id="sh-b2-reed-{i}" d="M{rx} {ry} Q{rx + lean} {ry - h * 0.55:.1f} {rx + lean * 1.6:.1f} {ry - h}" '
        f'fill="none" stroke="#0b1322" stroke-width="3.6" stroke-linecap="round"/>'
        for i, (rx, ry, h, lean) in enumerate(reed_specs)
    )

    # Illuminated stepping stones hugging the curved trail
    stone_coords = [(85, 1034, 22), (168, 1044, 26), (252, 1054, 28), (344, 1062, 30), (442, 1067, 26), (546, 1069, 22)]
    stones_svg = "\n".join(
        f'            <ellipse id="sh-b2-stone-{i}" cx="{sx}" cy="{sy}" rx="{rx}" ry="4.5" fill="#f4c465" opacity="0.28"/>'
        for i, (sx, sy, rx) in enumerate(stone_coords)
    )

    streaks_svg = ""
    if is_sprint:
        streaks_svg = "\n".join(
            f'            <line id="sh-b2-streak-{i}" x1="{110 + i * 28}" y1="{770 + i * 42}" x2="{280 + i * 28}" y2="{770 + i * 42}" '
            f'stroke="#ffe5a3" stroke-width="{2.4 if i % 2 == 0 else 1.6}" stroke-linecap="round" opacity="0.54"/>'
            for i in range(6)
        )

    # 12 glowing footstep dust & spark puffs timed along the walker's stride
    spark_count = 12
    walker_x_start = -55.0
    walker_x_end = 280.0 if is_sprint else 215.0
    spark_positions: list[tuple[float, float, float]] = []
    for i in range(spark_count):
        frac = (i + 0.45) / spark_count
        world_x = round(210.0 + walker_x_start + (walker_x_end - walker_x_start) * frac, 1)
        world_y = round(STAGE_GROUND_Y - 2.0 + (i % 3) * 1.8, 1)
        trigger_t = round(t0 + safe_dur * frac * 0.92, 2)
        spark_positions.append((world_x, world_y, trigger_t))

    sparks_svg = "\n".join(
        f'            <g id="sh-b2-spark-{i}" opacity="0">\n'
        f'              <circle cx="{sx}" cy="{sy}" r="{10.0 + (i % 3) * 2.5:.1f}" fill="url(#sh-gold-aura)" opacity="0.82"/>\n'
        f'              <circle cx="{sx}" cy="{sy}" r="{2.8 + (i % 2) * 1.1:.1f}" fill="#fffbeb" opacity="0.96"/>\n'
        f'              <circle cx="{sx - 8:.1f}" cy="{sy - 5:.1f}" r="1.9" fill="#f4c465" opacity="0.84"/>\n'
        f"            </g>"
        for i, (sx, sy, _) in enumerate(spark_positions)
    )

    # Ground contact for pose="walking" is local y=0 (shadow y=2, full-length thobe height 134)
    walker_ground_y = STAGE_GROUND_Y

    markup = f"""
          <!-- Beat 2: The Golden Path — moonlit valley, distant minaret sanctuary, illuminated trail, articulated lantern traveler -->
          <g id="sh-beat-2" opacity="0" data-pace="{pace}">
            <!-- Waxing crescent moon & luminous halo in upper right sky -->
            <g id="sh-b2-moon">
              <circle cx="842" cy="285" r="118" fill="url(#sh-gold-aura)" opacity="0.44"/>
              <path d="M852 240 A44 44 0 1 0 882 316 A35 35 0 1 1 852 240 Z" fill="#fff3c4" opacity="0.92"/>
            </g>

            <!-- 3 Shooting star comet arcs sweeping across the night sky -->
            <path id="sh-b2-comet-1" d="M1045 455 Q775 355 495 485" fill="none" stroke="url(#sh-comet-grad)" stroke-width="2.8" stroke-dasharray="310" stroke-dashoffset="310" opacity="0.78"/>
            <path id="sh-b2-comet-2" d="M995 590 Q735 505 510 610" fill="none" stroke="url(#sh-comet-grad)" stroke-width="2.1" stroke-dasharray="260" stroke-dashoffset="260" opacity="0.64"/>
            <path id="sh-b2-comet-3" d="M620 350 Q420 290 215 395" fill="none" stroke="url(#sh-comet-grad)" stroke-width="1.8" stroke-dasharray="230" stroke-dashoffset="230" opacity="0.54"/>

            <!-- Layered valley mountain ranges & distant silhouetted mosque sanctuary on right ridge -->
            <path id="sh-b2-ridge-far" d="M-40 1094 L-40 875 Q175 790 390 860 T830 825 Q965 805 1120 865 L1120 1094 Z" fill="#0d1b30" opacity="0.82"/>
            <g id="sh-b2-sanctuary" opacity="0.92">
              <circle cx="878" cy="804" r="95" fill="url(#sh-gold-aura)" opacity="0.34"/>
              <!-- Slender minaret -->
              <rect x="822" y="718" width="11" height="122" fill="#070e1b"/>
              <polygon points="819,718 827.5,692 836,718" fill="#070e1b"/>
              <circle cx="827.5" cy="690" r="2.5" fill="#f4c465"/>
              <!-- Mosque dome & archway windows -->
              <path d="M844 838 L844 794 Q882 740 920 794 L920 838 Z" fill="#070e1b"/>
              <path d="M882 752 L882 738" stroke="#f4c465" stroke-width="1.8"/>
              <rect x="866" y="805" width="7" height="14" rx="3.5" fill="#f4c465" opacity="0.65"/>
              <rect x="880" y="803" width="8" height="16" rx="4" fill="#ffe5a3" opacity="0.78"/>
              <rect x="895" y="805" width="7" height="14" rx="3.5" fill="#f4c465" opacity="0.65"/>
              <!-- Second distant minaret -->
              <rect x="932" y="738" width="9" height="104" fill="#070e1b"/>
              <polygon points="930,738 936.5,716 943,738" fill="#070e1b"/>
            </g>
            <path id="sh-b2-ridge-mid" d="M-40 1094 L-40 960 Q220 905 480 965 T1120 935 L1120 1094 Z" fill="#091323" opacity="0.95"/>

            <!-- Diagonal divine guidance beam & sweeping illuminated golden trail -->
            <polygon id="sh-b2-diag-ray" points="695,620 1080,1010 1080,1094 940,1094" fill="url(#sh-diag-ray)" opacity="0.34"/>
            <path id="sh-b2-orb-trail" d="M25 855 Q235 918 595 900" fill="none" stroke="#f4c465" stroke-width="2.8" stroke-dasharray="14 14" opacity="0.40" filter="url(#sh-soft-blur)"/>
            <path id="sh-b2-path-glow" d="M-10 1008 Q250 1048 610 1072 T1090 1068" fill="none" stroke="#f4c465" stroke-width="16" opacity="0.28" filter="url(#sh-soft-blur)"/>
            <path id="sh-b2-path" d="M-10 1008 Q250 1048 610 1072 T1090 1068" fill="none" stroke="#f4c465" stroke-width="3.8" opacity="0.90"/>
            <path id="sh-b2-path-shimmer" d="M-10 1008 Q250 1048 610 1072 T1090 1068" fill="none" stroke="#fffbeb" stroke-width="2.8" stroke-dasharray="68 480" stroke-dashoffset="548" stroke-linecap="round" opacity="0.86"/>
{stones_svg}
{orbs_svg}
{squares_svg}
{sparks_svg}
{streaks_svg}

            <!-- Articulated Walking / Sprinting Traveler with swinging brass lantern & billowing cloak -->
            <g id="sh-b2-walker">
{build_articulated_figure("sh-b2", 210, walker_ground_y, pose="walking", scale=1.55, rim_color="#ffe5a3", carry_lantern=(not is_sprint))}
            </g>

            <!-- Foreground dark valley slope & swaying reeds enclosing the bottom corners -->
            <path d="M0 1066 Q320 1056 640 1068 T1080 1062 L1080 1094 L0 1094 Z" fill="#050912" opacity="0.94"/>
{reeds_svg}
          </g>"""

    tween_lines: list[str] = [
        # Parallax valley ridges & subtle breathing moon/sanctuary
        f'      tl.fromTo("#sh-b2-ridge-far", {{ x: 0 }}, {{ x: -42, duration: {safe_dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b2-ridge-mid", {{ x: 0 }}, {{ x: -86, duration: {safe_dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b2-sanctuary", {{ x: 0, opacity: 0.84 }}, {{ x: -34, opacity: 1.0, duration: {safe_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b2-moon", {{ y: 10, opacity: 0.78 }}, {{ y: -12, opacity: 1.0, duration: {safe_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
    ]

    # Dignified full-length thobe locomotion (Walk with swinging lantern vs brisk Sprint walk)
    tween_lines.append(
        build_walking_kinematics_tweens(
            "sh-b2",
            t0,
            safe_dur,
            pace=pace,
            wrap_id="sh-b2-walker",
            start_x=walker_x_start,
            end_x=walker_x_end,
            carry_lantern=(not is_sprint),
        )
    )
    if is_sprint:
        streak_step, streak_reps = _clamped_step_and_repeats(safe_dur, 0.34 * 2)
        for i in range(6):
            tween_lines.append(
                f'      tl.fromTo("#sh-b2-streak-{i}", {{ x: 70, opacity: 0.70 }}, {{ x: -240, opacity: 0.04, duration: {streak_step:.3f}, repeat: {streak_reps}, ease: "none", immediateRender: false }}, {t0 + i * 0.07:.2f});'
            )

    # Path glow & traveling golden shimmer + 3 shooting-star comet arcs
    path_glow_step, path_glow_reps = _clamped_step_and_repeats(safe_dur, 1.55)
    shimmer_step, shimmer_reps = _clamped_step_and_repeats(safe_dur, 2.20)
    trail_step, trail_reps = _clamped_step_and_repeats(safe_dur, 1.80)
    ray_step, ray_reps = _clamped_step_and_repeats(safe_dur, 2.40)
    comet1_step, comet1_reps = _clamped_step_and_repeats(max(0.25, safe_dur - 0.16), 2.35)
    comet2_step, comet2_reps = _clamped_step_and_repeats(max(0.25, safe_dur - 0.42), 2.55)
    comet3_step, comet3_reps = _clamped_step_and_repeats(max(0.25, safe_dur - 0.72), 2.85)

    tween_lines.extend(
        [
            f'      tl.fromTo("#sh-b2-path-glow", {{ opacity: 0.18 }}, {{ opacity: 0.46, duration: {path_glow_step:.3f}, repeat: {path_glow_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#sh-b2-path-shimmer", {{ strokeDashoffset: 548, opacity: 0.28 }}, {{ strokeDashoffset: 0, opacity: 0.92, duration: {shimmer_step:.3f}, repeat: {shimmer_reps}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#sh-b2-orb-trail", {{ opacity: 0.22, strokeDashoffset: 0 }}, {{ opacity: 0.68, strokeDashoffset: -56, duration: {trail_step:.3f}, repeat: {trail_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#sh-b2-diag-ray", {{ opacity: 0.22 }}, {{ opacity: 0.44, duration: {ray_step:.3f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#sh-b2-comet-1", {{ strokeDashoffset: 310, opacity: 0.10 }}, {{ strokeDashoffset: -240, opacity: 0.90, duration: {comet1_step:.3f}, repeat: {comet1_reps}, ease: "power2.out", immediateRender: false }}, {t0 + 0.16:.2f});',
            f'      tl.fromTo("#sh-b2-comet-2", {{ strokeDashoffset: 260, opacity: 0.08 }}, {{ strokeDashoffset: -210, opacity: 0.78, duration: {comet2_step:.3f}, repeat: {comet2_reps}, ease: "power2.out", immediateRender: false }}, {t0 + min(0.42, safe_dur * 0.22):.2f});',
            f'      tl.fromTo("#sh-b2-comet-3", {{ strokeDashoffset: 230, opacity: 0.06 }}, {{ strokeDashoffset: -180, opacity: 0.68, duration: {comet3_step:.3f}, repeat: {comet3_reps}, ease: "power2.out", immediateRender: false }}, {t0 + min(0.72, safe_dur * 0.34):.2f});',
        ]
    )

    # Stepping-stone sequential illumination as traveler walks across them
    for i in range(len(stone_coords)):
        st_t = round(t0 + safe_dur * (i / max(1, len(stone_coords))) * 0.85, 2)
        st_d = round(min(1.1, max(0.25, t0 + safe_dur - st_t)), 2)
        tween_lines.append(
            f'      tl.fromTo("#sh-b2-stone-{i}", {{ opacity: 0.16, scaleX: 0.85, transformOrigin: "50% 50%" }}, {{ opacity: 0.78, scaleX: 1.18, transformOrigin: "50% 50%", duration: {st_d:.2f}, ease: "sine.out", immediateRender: false }}, {st_t:.2f});'
        )

    # Swaying foreground roadside reeds
    for i in range(len(reed_specs)):
        rd_step, rd_reps = _clamped_step_and_repeats(safe_dur, round(1.25 + (i % 4) * 0.24, 2))
        amp = 6 + (i % 3) * 3
        tween_lines.append(
            f'      tl.fromTo("#sh-b2-reed-{i}", {{ rotation: {-amp}, transformOrigin: "50% 100%" }}, {{ rotation: {amp}, transformOrigin: "50% 100%", duration: {rd_step:.3f}, repeat: {rd_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});'
        )

    # 12 Footstep dust/spark bursts along the golden trail
    spark_dur = 0.42 if is_sprint else 0.68
    for i, (_, _, trig_t) in enumerate(spark_positions):
        sp_d = round(min(spark_dur, max(0.18, t0 + safe_dur - trig_t)), 2)
        kick_x = -(20 + (i % 3) * 8) if is_sprint else -(12 + (i % 3) * 5)
        kick_y = -(28 + (i % 3) * 10) if is_sprint else -(20 + (i % 3) * 8)
        tween_lines.append(
            f'      tl.fromTo("#sh-b2-spark-{i}", {{ x: 0, y: 4, scale: 0.42, opacity: 0.96, transformOrigin: "50% 50%" }}, '
            f'{{ x: {kick_x}, y: {kick_y}, scale: 1.24, opacity: 0.0, transformOrigin: "50% 50%", duration: {sp_d:.2f}, ease: "power2.out", immediateRender: false }}, {trig_t:.2f});'
        )

    # Orbiting golden guide orbs
    for i in range(len(orb_coords)):
        o_delay = round(min(safe_dur * 0.15, 0.08 + i * 0.09), 2)
        o_rem = max(0.25, safe_dur - o_delay)
        orb_enter = round(min(1.4, o_rem * 0.45), 2)
        orb_float_rem = max(0.0, o_rem - orb_enter)
        orbit_step, orbit_reps = _clamped_step_and_repeats(o_rem, round(1.30 + i * 0.26, 2))
        orb_amp = (1 if i % 2 == 0 else -1) * (8 + i * 2)
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b2-orb-{i}", {{ x: 36, y: 12, opacity: 0.42 }}, {{ x: 0, y: -12, opacity: 0.98, duration: {orb_enter:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + o_delay:.2f});',
                f'      tl.fromTo("#sh-b2-orb-core-{i}", {{ x: {-orb_amp}, scale: 0.88, transformOrigin: "50% 50%" }}, {{ x: {orb_amp}, scale: 1.15, transformOrigin: "50% 50%", duration: {orbit_step:.3f}, repeat: {orbit_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + o_delay:.2f});',
            ]
        )
        if orb_float_rem > 0.35:
            fl_step, fl_reps = _clamped_step_and_repeats(orb_float_rem, round(1.45 + i * 0.24, 2))
            tween_lines.append(
                f'      tl.fromTo("#sh-b2-orb-{i}", {{ y: -12 }}, {{ y: -24, duration: {fl_step:.3f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + o_delay + orb_enter:.2f});'
            )

    # Floating luminous diamond lanterns ascending toward the sanctuary
    for i, (_, _, _, base_op) in enumerate(square_coords):
        sq_delay = round(min(safe_dur * 0.20, 0.10 + i * 0.07), 2)
        sq_rem = max(0.25, safe_dur - sq_delay)
        drift_step, drift_reps = _clamped_step_and_repeats(sq_rem, round(1.35 + (i % 3) * 0.32, 2))
        rot = -6 if i % 2 == 0 else 6
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b2-sq-wrap-{i}", {{ x: 46, y: 30 }}, {{ x: -28, y: -32, duration: {sq_rem:.2f}, ease: "power1.out", immediateRender: false }}, {t0 + sq_delay:.2f});',
                f'      tl.fromTo("#sh-b2-sq-{i}", {{ scale: 0.84, rotation: {-rot}, opacity: {max(0.22, base_op - 0.16):.2f}, transformOrigin: "50% 50%" }}, {{ scale: 1.14, rotation: {rot}, opacity: {min(0.96, base_op + 0.18):.2f}, transformOrigin: "50% 50%", duration: {drift_step:.3f}, repeat: {drift_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + sq_delay:.2f});',
            ]
        )

    return markup, "\n".join(tween_lines)


def build_beat_3_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 3: The Crucible of Patience — canyon rocks, cracked coal floor, 3 organic S-wave flame layers, 26 embers, resolute stance."""
    safe_dur = max(0.5, float(dur))
    y_base = STAGE_GROUND_Y + 26  # Flames anchor deeply into glowing ember pit

    # Depth 1: Outer deep crimson-vermilion volumetric flame plumes (7 sculpted S-waves)
    outer_specs = [
        (175, 295, 222, 795, -24, "#991b1b", 0.56),
        (258, 398, 316, 680, 26, "#b91c1c", 0.60),
        (352, 496, 418, 650, -22, "#c2410c", 0.58),
        (468, 612, 540, 625, 18, "#dc2626", 0.46),
        (585, 728, 662, 658, 22, "#c2410c", 0.58),
        (680, 822, 762, 690, -26, "#b91c1c", 0.60),
        (782, 905, 855, 805, 24, "#991b1b", 0.56),
    ]
    outer_flames_svg = "\n".join(
        f'            <path id="sh-b3-flame-outer-{i}" d="{_curved_flame_path(xl, xr, y_base, tx, ty, lean)}" '
        f'fill="{color}" opacity="{op}" filter="url(#sh-soft-blur)"/>'
        for i, (xl, xr, tx, ty, lean, color, op) in enumerate(outer_specs)
    )

    # Depth 2: Mid vibrant orange-amber licking S-wave tongues (preserving sh-b3-flame-0..9)
    mid_specs = [
        (215, 294, 240, 862, -34, "#ea580c", 0.86),
        (264, 352, 304, 782, 38, "#f97316", 0.90),
        (318, 412, 356, 718, -36, "#ea580c", 0.88),
        (378, 468, 422, 768, 34, "#fb923c", 0.92),
        (438, 520, 476, 738, -30, "#f97316", 0.90),
        (560, 642, 604, 742, 30, "#f97316", 0.90),
        (612, 702, 658, 774, -34, "#fb923c", 0.92),
        (668, 762, 720, 724, 36, "#ea580c", 0.88),
        (728, 816, 774, 792, -38, "#f97316", 0.90),
        (786, 868, 836, 868, 34, "#ea580c", 0.86),
    ]
    mid_flames_svg = "\n".join(
        f'            <path id="sh-b3-flame-{i}" d="{_curved_flame_path(xl, xr, y_base, tx, ty, lean)}" '
        f'fill="url(#sh-b3-flame-grad)" opacity="{op}" filter="url(#sh-bokeh-blur)"/>'
        for i, (xl, xr, tx, ty, lean, _color, op) in enumerate(mid_specs)
    )

    # Depth 3: Inner incandescent gold-cream flame cores (8 bright curved licks)
    inner_specs = [
        (274, 340, 304, 902, 26, "#fbbf24", 0.86),
        (342, 416, 378, 845, -28, "#fde68a", 0.84),
        (414, 482, 448, 835, 24, "#fbbf24", 0.88),
        (470, 528, 498, 868, -22, "#fffbeb", 0.74),
        (552, 610, 582, 872, 22, "#fffbeb", 0.74),
        (598, 666, 632, 838, -24, "#fbbf24", 0.88),
        (664, 738, 702, 850, 28, "#fde68a", 0.84),
        (740, 806, 774, 906, -26, "#fbbf24", 0.86),
    ]
    inner_flames_svg = "\n".join(
        f'            <path id="sh-b3-flame-inner-{i}" d="{_curved_flame_path(xl, xr, y_base, tx, ty, lean)}" '
        f'fill="{color}" opacity="{op}" filter="url(#sh-bokeh-blur)"/>'
        for i, (xl, xr, tx, ty, lean, color, op) in enumerate(inner_specs)
    )

    # Billowing warm translucent thermal smoke plumes rising above the crucible
    smoke_specs = [
        (310, 740, 86, 56),
        (445, 675, 105, 68),
        (635, 685, 102, 64),
        (765, 748, 82, 54),
        (540, 620, 125, 74),
    ]
    smoke_svg = "\n".join(
        f'            <ellipse id="sh-b3-smoke-{i}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
        f'fill="#fb923c" opacity="0.11" filter="url(#sh-canopy-blur)"/>'
        for i, (cx, cy, rx, ry) in enumerate(smoke_specs)
    )

    # Subtle rising heat-shimmer waves above the flames
    shimmer_paths = [
        ("M260 890 Q400 860 540 886 T820 880", "#fb923c"),
        ("M300 830 Q425 804 545 826 T785 820", "#f59e0b"),
        ("M335 772 Q445 748 540 768 T745 764", "#fbbf24"),
        ("M375 718 Q462 698 542 714 T705 710", "#fb923c"),
        ("M410 662 Q480 644 540 658 T670 654", "#fde68a"),
    ]
    shimmers_svg = "\n".join(
        f'            <g id="sh-b3-shimmer-wrap-{i}">\n'
        f'              <path id="sh-b3-shimmer-{i}" d="{d}" fill="none" stroke="{col}" stroke-width="5.5" stroke-linecap="round" opacity="0.18" filter="url(#sh-bokeh-blur)"/>\n'
        f"            </g>"
        for i, (d, col) in enumerate(shimmer_paths)
    )

    # 26 rising glowing fire embers drifting along staggered corkscrew arcs
    rng = random.Random(303)
    ember_palette = ("#fffbeb", "#ffe5a3", "#fbbf24", "#fb923c", "#f97316")
    embers_svg = "\n".join(
        f'            <g id="sh-b3-ember-wrap-{i}">\n'
        f'              <circle id="sh-b3-ember-{i}" cx="{rng.randint(210, 870)}" cy="{rng.randint(760, 1050)}" '
        f'r="{round(rng.uniform(1.8, 4.9), 1)}" fill="{ember_palette[i % len(ember_palette)]}" opacity="0.86"/>\n'
        f"            </g>"
        for i in range(26)
    )

    markup = f"""
          <!-- Beat 3: Crucible of Patience — basalt canyon walls, glowing coal floor, 3 organic S-wave flame layers, smoke, 26 embers -->
          <g id="sh-beat-3" opacity="0">
            <defs>
              <linearGradient id="sh-b3-flame-grad" x1="0%" y1="100%" x2="0%" y2="0%">
                <stop offset="0%" stop-color="#fde68a" stop-opacity="0.96"/>
                <stop offset="35%" stop-color="#f97316" stop-opacity="0.94"/>
                <stop offset="78%" stop-color="#dc2626" stop-opacity="0.82"/>
                <stop offset="100%" stop-color="#7f1d1d" stop-opacity="0.25"/>
              </linearGradient>
            </defs>
            <circle id="sh-b3-hearth" cx="540" cy="865" r="390" fill="url(#sh-ember-glow)" opacity="0.84"/>
            <ellipse id="sh-b3-hearth-core" cx="540" cy="1068" rx="340" ry="56" fill="url(#sh-gold-aura)" opacity="0.58" filter="url(#sh-soft-blur)"/>
{smoke_svg}
{shimmers_svg}
{outer_flames_svg}
{mid_flames_svg}
{inner_flames_svg}
{embers_svg}
            <!-- Basalt canyon rock formations enclosing left & right edges with firelit rim -->
            <g id="sh-b3-rocks">
              <path d="M0 1094 L0 855 L68 905 L118 962 L185 1035 L235 1068 L255 1094 Z" fill="#060912"/>
              <path d="M68 905 L118 962 L185 1035 L235 1068" fill="none" stroke="#f97316" stroke-width="2.0" opacity="0.52"/>
              <path d="M1080 1094 L1080 842 L1010 895 L958 955 L895 1032 L842 1068 L822 1094 Z" fill="#060912"/>
              <path d="M1010 895 L958 955 L895 1032 L842 1068" fill="none" stroke="#f97316" stroke-width="2.0" opacity="0.52"/>
            </g>
            <!-- Cracked glowing ember hearth floor -->
            <path d="M0 1064 Q540 1052 1080 1064 L1080 1094 L0 1094 Z" fill="#070910"/>
            <g id="sh-b3-coal-cracks" opacity="0.78">
              <path d="M270 1076 L352 1066 L425 1078 L495 1068" fill="none" stroke="#fb923c" stroke-width="2.4" stroke-linecap="round"/>
              <path d="M582 1068 L658 1078 L735 1066 L810 1076" fill="none" stroke="#fb923c" stroke-width="2.4" stroke-linecap="round"/>
              <path d="M390 1084 L485 1074 L592 1075 L690 1084" fill="none" stroke="#fde68a" stroke-width="1.8" stroke-linecap="round"/>
            </g>
            <!-- Resolute articulated traveler bracing steadfastly against the heat & wind -->
{build_articulated_figure("sh-b3", 538, STAGE_GROUND_Y, pose="standing", show_arms=True, scale=1.55, rim_color="#fb923c")}
          </g>"""

    hearth_step, hearth_reps = _clamped_step_and_repeats(safe_dur, 1.48)
    core_step, core_reps = _clamped_step_and_repeats(safe_dur, 1.05)
    breath_step, breath_reps = _clamped_step_and_repeats(safe_dur, 1.65)
    sway_step, sway_reps = _clamped_step_and_repeats(safe_dur, 2.05)
    head_lag = 0.12 if safe_dur > 0.6 else 0.0
    head_step, head_reps = _clamped_step_and_repeats(max(0.2, safe_dur - head_lag), 2.05)
    rim_step, rim_reps = _clamped_step_and_repeats(safe_dur, 0.36)
    cloak_step, cloak_reps = _clamped_step_and_repeats(safe_dur, 0.34)
    stance_dur = round(min(1.65, max(0.35, safe_dur * 0.32)), 2)

    tween_lines: list[str] = [
        # Breathing hearth aura, incandescent coal cracks, and ground core
        f'      tl.fromTo("#sh-b3-hearth", {{ scale: 0.90, opacity: 0.64 }}, {{ scale: 1.18, opacity: 0.96, duration: {hearth_step:.3f}, repeat: {hearth_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 60%", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-hearth-core", {{ scaleX: 0.88, opacity: 0.40 }}, {{ scaleX: 1.18, opacity: 0.78, duration: {core_step:.3f}, repeat: {core_reps}, yoyo: true, ease: "sine.inOut", transformOrigin: "50% 50%", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-coal-cracks", {{ opacity: 0.45 }}, {{ opacity: 0.98, duration: {core_step:.3f}, repeat: {core_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        # Expressive resolute posture: slight forward step, composed shielding/cloak-steadying arm gesture, wind-whipped cloak
        f'      tl.fromTo("#sh-b3-fig", {{ x: -8 }}, {{ x: 6, duration: {stance_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-breath", {{ y: 0, scaleY: 1.0, scaleX: 1.0, transformOrigin: "50% 100%" }}, {{ y: -2.6, scaleY: 1.024, scaleX: 1.012, transformOrigin: "50% 100%", duration: {breath_step:.3f}, repeat: {breath_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-torso", {{ rotation: -2.0, transformOrigin: "50% 100%" }}, {{ rotation: 2.2, transformOrigin: "50% 100%", duration: {sway_step:.3f}, repeat: {sway_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-head", {{ rotation: 2.5, transformOrigin: "50% 100%" }}, {{ rotation: -4.2, transformOrigin: "50% 100%", duration: {head_step:.3f}, repeat: {head_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + head_lag:.2f});',
        f'      tl.fromTo("#sh-b3-arm-r", {{ rotation: -14, transformOrigin: {_lo("sh-b3-arm-r")} }}, {{ rotation: -56, transformOrigin: {_lo("sh-b3-arm-r")}, duration: {stance_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-forearm-r", {{ rotation: -20, transformOrigin: {_lo("sh-b3-forearm-r")} }}, {{ rotation: -62, transformOrigin: {_lo("sh-b3-forearm-r")}, duration: {stance_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08:.2f});',
        f'      tl.fromTo("#sh-b3-arm-l", {{ rotation: 10, transformOrigin: {_lo("sh-b3-arm-l")} }}, {{ rotation: 22, transformOrigin: {_lo("sh-b3-arm-l")}, duration: {stance_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-forearm-l", {{ rotation: -12, transformOrigin: {_lo("sh-b3-forearm-l")} }}, {{ rotation: -26, transformOrigin: {_lo("sh-b3-forearm-l")}, duration: {stance_dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08:.2f});',
        # Dramatic fiery wind whipping the flowing cloak & robe hem rapidly
        f'      tl.fromTo("#sh-b3-cloak", {{ rotation: 8, skewX: 6, transformOrigin: "80% 0%" }}, {{ rotation: 24, skewX: 16, transformOrigin: "80% 0%", duration: {cloak_step:.3f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-robe-hem", {{ skewX: -5, transformOrigin: "50% 0%" }}, {{ skewX: 9, transformOrigin: "50% 0%", duration: {cloak_step:.3f}, repeat: {cloak_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-head-rim", {{ opacity: 0.65 }}, {{ opacity: 1.0, duration: {rim_step:.3f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b3-shoulder-rim", {{ opacity: 0.45 }}, {{ opacity: 0.96, duration: {rim_step:.3f}, repeat: {rim_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
    ]

    # Outer crimson plumes: deep organic breathing tempos
    outer_tempos = (0.56, 0.71, 0.62, 0.79, 0.67, 0.53, 0.64)
    for i, base_t in enumerate(outer_tempos):
        delay = round(min(safe_dur * 0.12, 0.04 + i * 0.04), 2)
        step, reps = _clamped_step_and_repeats(safe_dur - delay, base_t)
        skew = -6.0 if i % 2 == 0 else 6.0
        tween_lines.append(
            f'      tl.fromTo("#sh-b3-flame-outer-{i}", {{ y: 18, scaleY: 0.86, scaleX: 0.94, skewX: {-skew}, transformOrigin: "50% 100%" }}, '
            f'{{ y: -8, scaleY: 1.15, scaleX: 1.06, skewX: {skew}, transformOrigin: "50% 100%", duration: {step:.3f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )

    # Mid orange licking tongues (sh-b3-flame-0..9)
    mid_tempos = (0.41, 0.53, 0.37, 0.61, 0.45, 0.39, 0.57, 0.43, 0.51, 0.35)
    for i, base_t in enumerate(mid_tempos):
        delay = round(min(safe_dur * 0.14, 0.05 + i * 0.03), 2)
        step, reps = _clamped_step_and_repeats(safe_dur - delay, base_t)
        skew = -5.2 if i % 2 == 0 else 5.2
        tween_lines.append(
            f'      tl.fromTo("#sh-b3-flame-{i}", {{ y: 16, scaleY: 0.85, scaleX: 0.93, skewX: {-skew}, transformOrigin: "50% 100%" }}, '
            f'{{ y: -6, scaleY: 1.16, scaleX: 1.07, skewX: {skew}, transformOrigin: "50% 100%", duration: {step:.3f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )

    # Bright inner incandescent amber-white cores
    inner_tempos = (0.26, 0.33, 0.28, 0.36, 0.31, 0.27, 0.34, 0.29)
    for i, base_t in enumerate(inner_tempos):
        delay = round(min(safe_dur * 0.12, 0.04 + i * 0.03), 2)
        step, reps = _clamped_step_and_repeats(safe_dur - delay, base_t)
        skew = 4.2 if i % 2 == 0 else -4.2
        tween_lines.append(
            f'      tl.fromTo("#sh-b3-flame-inner-{i}", {{ y: 12, scaleY: 0.82, skewX: {-skew}, opacity: 0.68, transformOrigin: "50% 100%" }}, '
            f'{{ y: -5, scaleY: 1.18, skewX: {skew}, opacity: 0.98, transformOrigin: "50% 100%", duration: {step:.3f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )

    # Billowing rising thermal smoke curls
    for i in range(len(smoke_specs)):
        sm_step, sm_reps = _clamped_step_and_repeats(safe_dur, round(2.2 + i * 0.35, 2))
        dx = 26 if i % 2 == 0 else -26
        tween_lines.append(
            f'      tl.fromTo("#sh-b3-smoke-{i}", {{ y: 34, x: 0, scale: 0.86, opacity: 0.14, transformOrigin: "50% 50%" }}, '
            f'{{ y: -120, x: {dx}, scale: 1.32, opacity: 0.02, transformOrigin: "50% 50%", duration: {sm_step:.3f}, repeat: {sm_reps}, ease: "sine.out", immediateRender: false }}, {t0 + i * 0.18:.2f});'
        )

    # Heat-shimmer distortion waves
    for i in range(len(shimmer_paths)):
        delay = round(min(safe_dur * 0.25, i * 0.28), 2)
        rem = max(0.25, safe_dur - delay)
        rise_step, rise_reps = _clamped_step_and_repeats(rem, 1.85)
        wave_step, wave_reps = _clamped_step_and_repeats(rem, round(0.66 + i * 0.10, 2))
        amp = 16 if i % 2 == 0 else -16
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b3-shimmer-wrap-{i}", {{ y: 34, scaleX: 0.92, opacity: 0.02, transformOrigin: "50% 50%" }}, {{ y: -125, scaleX: 1.12, opacity: 0.24, transformOrigin: "50% 50%", duration: {rise_step:.3f}, repeat: {rise_reps}, ease: "sine.out", immediateRender: false }}, {t0 + delay:.2f});',
                f'      tl.fromTo("#sh-b3-shimmer-{i}", {{ x: {-amp} }}, {{ x: {amp}, duration: {wave_step:.3f}, repeat: {wave_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});',
            ]
        )

    # 26 spiraling fire embers
    for i in range(26):
        delay = round(min(safe_dur * 0.28, (i % 7) * 0.14), 2)
        rem = max(0.25, safe_dur - delay)
        rise_cycle = round(2.05 + (i % 5) * 0.48, 2)
        rise_step, rise_reps = _clamped_step_and_repeats(rem, rise_cycle)
        sway_step, sway_reps = _clamped_step_and_repeats(rem, round(0.68 + (i % 4) * 0.20, 2))
        rise_dist = 185 + (i % 6) * 44
        arc_x = (1 if i % 2 == 0 else -1) * (18 + (i % 5) * 8)
        tween_lines.extend(
            [
                f'      tl.fromTo("#sh-b3-ember-wrap-{i}", {{ y: 24, opacity: 0.92 }}, {{ y: -{rise_dist}, opacity: 0.04, duration: {rise_step:.3f}, repeat: {rise_reps}, ease: "power1.out", immediateRender: false }}, {t0 + delay:.2f});',
                f'      tl.fromTo("#sh-b3-ember-{i}", {{ x: {-arc_x // 2}, scale: 0.72, transformOrigin: "50% 50%" }}, {{ x: {arc_x}, scale: 1.32, transformOrigin: "50% 50%", duration: {sway_step:.3f}, repeat: {sway_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});',
            ]
        )

    return markup, "\n".join(tween_lines)
