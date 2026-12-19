"""Eight richly detailed, physics-driven Human Ethics, Seerah & Hereafter scenes (Beats 30-37).

- Beat 30 (shared_lantern): Multi-arch stone bridge over moonlit stream, bridge lanterns, TWO biomechanical walkers sharing light
- Beat 31 (charity_hand): Ornate Islamic portal with overhead lantern, generous standing giver extending handheld lantern to kneeling receiver + barakah ripples
- Beat 32 (parents_shelter): Vaulted sanctuary hearth & protective overhanging canopy with standing companion shielding seated elder
- Beat 33 (scales_horizon): Monumental Al-Mizan brass & marble scale — carved column, celestial astrolabe dial, damped-oscillation beam, counter-rotating gravity-leveled pans & witness
- Beat 34 (caravan_hijrah): Layered twilight dunes, distant silhouetted camel caravan ridge, shooting star & full-kinematics desert traveler
- Beat 35 (open_gates): Carved geometric double doors ajar above stepped stone stairs, volumetric light flood, floating dust motes & dua stance
- Beat 36 (quiet_library): Scholarly arched alcove lined with book spines, carved desk with glowing scroll, flickering oil lamp & reciting seeker
- Beat 37 (bridge_crossing): Chasm rock cliffs joined by masonry arch bridge, drifting abyssal mist clouds, distant sanctuary spire & lantern walker
"""

from __future__ import annotations

import math
import random

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y, _hanging_lantern_svg
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import (
    build_astrolabe_ticks_svg,
    build_floating_motes,
    build_islamic_arch_svg,
    build_kneeling_devotion_tweens,
    build_pendulum_lantern_tweens,
    build_ripple_rings_tweens,
    build_shadow_pulse_tweens,
    build_standing_gesture_tweens,
    build_walking_kinematics_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_carved_arch_bridge_svg,
    build_layered_mountain_ridge_svg,
)


def build_beat_30_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 30 (shared_lantern): Stone masonry bridge over rippling moonlit stream with two synchronized walkers."""
    gy = STAGE_GROUND_Y
    w_step, w_reps = capped_cycle(dur, 2.20)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b30", t0, dur, seed=3030, count=14, x_min=160, x_max=920, y_min=520, y_max=920
    )
    shimmers = [
        f'<line id="sh-b30-w-{i}" x1="{330 + i * 78}" y1="{1028 + (i % 3) * 14}" x2="{410 + i * 72}" y2="{1028 + (i % 3) * 14}" stroke="#99f6e4" stroke-width="2.2" opacity="0.40" stroke-linecap="round"/>'
        for i in range(6)
    ]
    markup = f"""
          <!-- Beat 30: Shared Lantern of Brotherhood — carved masonry arch bridge, lantern bollards & twin walkers -->
          <g id="sh-beat-30" opacity="0" data-pace="{pace}">
            <circle cx="540" cy="760" r="320" fill="url(#sh-gold-aura)" opacity="0.52"/>
            {build_carved_arch_bridge_svg(deck_y=922, arch_crown_y=974, river_y=965, rim_color="#f4c465", water_color="#99f6e4")}
            {"".join(shimmers)}
            {motes_svg}
            <g id="sh-b30-pair-wrap">
{build_articulated_figure("sh-b30a", 375, 922, pose="walking", carry_lantern=True, scale=1.44, rim_color="#ffe5a3")}
{build_articulated_figure("sh-b30b", 460, 922, pose="walking", scale=1.40, rim_color="#99f6e4")}
            </g>
          </g>"""

    tweens = "\n".join([
        build_walking_kinematics_tweens("sh-b30a", t0, dur, pace=pace, wrap_id="sh-b30-pair-wrap", start_x=-30, end_x=205, carry_lantern=True),
        build_walking_kinematics_tweens("sh-b30b", t0 + min(0.18, dur * 0.06), max(0.35, dur - min(0.18, dur * 0.06)), pace=pace),
        *[
            f'      tl.fromTo("#sh-b30-w-{i}", {{ x: -16, opacity: 0.22 }}, {{ x: 18, opacity: 0.62, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.14:.2f});'
            for i in range(6)
        ],
        motes_tw,
    ])
    return markup, tweens


def build_beat_31_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 31 (charity_hand): Coursed stone archway, offering basket & coins, barakah ripples & giver extending light."""
    gy = STAGE_GROUND_Y
    ripples = [
        f'<circle id="sh-b31-rip-{i}" cx="535" cy="885" r="56" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.62"/>'
        for i in range(3)
    ]
    motes_svg, motes_tw = build_floating_motes(
        "sh-b31", t0, dur, seed=3131, count=16, x_min=340, x_max=840, y_min=440, y_max=965, palette=("#fffbeb", "#ffe5a3", "#99f6e4")
    )

    def _cubic_pt(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], u: float) -> tuple[float, float]:
        mu = 1.0 - u
        return (
            mu**3 * p0[0] + 3 * mu**2 * u * p1[0] + 3 * mu * u**2 * p2[0] + u**3 * p3[0],
            mu**3 * p0[1] + 3 * mu**2 * u * p1[1] + 3 * mu * u**2 * p2[1] + u**3 * p3[1],
        )

    def _cubic_tan(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], u: float) -> tuple[float, float]:
        mu = 1.0 - u
        tx = 3 * mu**2 * (p1[0] - p0[0]) + 6 * mu * u * (p2[0] - p1[0]) + 3 * u**2 * (p3[0] - p2[0])
        ty = 3 * mu**2 * (p1[1] - p0[1]) + 6 * mu * u * (p2[1] - p1[1]) + 3 * u**2 * (p3[1] - p2[1])
        mag = math.hypot(tx, ty) or 1.0
        return (tx / mag, ty / mag)

    # Radial voussoirs around the pointed portal arch centered at x=705, base=gy, half_w=185, height=585
    voussoirs: list[str] = []
    cx, hw, h_arch = 705.0, 185.0, 585.0
    sh_y = gy - h_arch * 0.56
    ap_y = gy - h_arch
    for p0, p1, p2, p3, nsign in (
        ((cx - hw, sh_y), (cx - hw, ap_y + h_arch * 0.14), (cx - hw * 0.35, ap_y + 18.0), (cx, ap_y), 1.0),
        ((cx + hw, sh_y), (cx + hw, ap_y + h_arch * 0.14), (cx + hw * 0.35, ap_y + 18.0), (cx, ap_y), -1.0),
    ):
        segs = 7
        for k in range(segs):
            a = _cubic_pt(p0, p1, p2, p3, k / segs)
            b = _cubic_pt(p0, p1, p2, p3, (k + 1) / segs)
            ta = _cubic_tan(p0, p1, p2, p3, k / segs)
            tb = _cubic_tan(p0, p1, p2, p3, (k + 1) / segs)
            na = (nsign * ta[1], -nsign * ta[0])
            nb = (nsign * tb[1], -nsign * tb[0])
            ao = (a[0] + na[0] * 30.0, a[1] + na[1] * 30.0)
            bo = (b[0] + nb[0] * 30.0, b[1] + nb[1] * 30.0)
            shade = "#121f35" if k % 2 == 0 else "#0d1729"
            voussoirs.append(
                f'<polygon points="{a[0]:.1f},{a[1]:.1f} {ao[0]:.1f},{ao[1]:.1f} {bo[0]:.1f},{bo[1]:.1f} {b[0]:.1f},{b[1]:.1f}" '
                f'fill="{shade}" stroke="#f4c465" stroke-width="1.0" opacity="0.90"/>'
                f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ffe5a3" stroke-width="1.4" opacity="0.68"/>'
            )

    # Subtle coursed ashlar lines flanking the courtyard wall behind portal
    wall_lines: list[str] = []
    for ri, ry in enumerate(range(540, 1048, 56)):
        wall_lines.append(
            f'<line x1="120" y1="{ry}" x2="515" y2="{ry}" stroke="#1c2c46" stroke-width="1.0" opacity="0.34"/>'
            f'<line x1="895" y1="{ry}" x2="1020" y2="{ry}" stroke="#1c2c46" stroke-width="1.0" opacity="0.34"/>'
        )
        off = 36 if ri % 2 == 0 else 0
        for jx in range(130 + off, 505, 84):
            wall_lines.append(f'<line x1="{jx}" y1="{ry}" x2="{jx}" y2="{ry + 56}" stroke="#1c2c46" stroke-width="1.0" opacity="0.28"/>')
        for jx in range(905 + off, 1015, 72):
            wall_lines.append(f'<line x1="{jx}" y1="{ry}" x2="{jx}" y2="{ry + 56}" stroke="#1c2c46" stroke-width="1.0" opacity="0.28"/>')

    # Floor slab seams along courtyard terrace
    floor_seams = "".join(
        f'<line x1="{sx}" y1="1048" x2="{sx - 28}" y2="1094" stroke="#f4c465" stroke-width="0.8" opacity="0.22"/>'
        for sx in range(180, 1020, 105)
    )

    # Grounded woven offering basket & hammered brass dish with dinar coins at (520, gy)
    offering_svg = f"""
            <g id="sh-b31-offering">
              <ellipse id="sh-b31-basket-ao" cx="520" cy="{gy + 1}" rx="68" ry="10" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <!-- Woven charity basket on left (x=496) -->
              <path d="M468 {gy} L460 {gy - 28} L532 {gy - 28} L524 {gy} Z" fill="#182338" stroke="#d4a24a" stroke-width="1.3"/>
              <path d="M463 {gy - 20} L529 {gy - 20} M465 {gy - 10} L527 {gy - 10}" stroke="#f4c465" stroke-width="0.9" opacity="0.52"/>
              <path d="M478 {gy - 28} L481 {gy} M496 {gy - 28} L496 {gy} M514 {gy - 28} L511 {gy}" stroke="#d4a24a" stroke-width="0.9" opacity="0.45"/>
              <!-- Rim & warm folded loaves / grain mound inside basket -->
              <ellipse cx="496" cy="{gy - 28}" rx="36" ry="6.5" fill="#1d2b44" stroke="#ffe5a3" stroke-width="1.4"/>
              <path d="M470 {gy - 29} Q486 {gy - 48} 502 {gy - 31} Q513 {gy - 44} 522 {gy - 29} Z" fill="#b48742" stroke="#ffe5a3" stroke-width="1.0" opacity="0.90"/>
              <!-- Grounded hammered brass dish with stacked golden coins on right (x=554) -->
              <ellipse cx="558" cy="{gy + 1}" rx="28" ry="5.5" fill="url(#sh-shadow-ao)" opacity="0.78"/>
              <path d="M532 {gy - 1} Q558 {gy - 11} 584 {gy - 1} L580 {gy + 2} L536 {gy + 2} Z" fill="#182742" stroke="#ffe5a3" stroke-width="1.3"/>
              <g id="sh-b31-coins">
                <ellipse cx="550" cy="{gy - 7}" rx="7" ry="2.2" fill="#f4c465" stroke="#fffbeb" stroke-width="0.7"/>
                <ellipse cx="550" cy="{gy - 11}" rx="7" ry="2.2" fill="#ffe5a3" stroke="#fffbeb" stroke-width="0.7"/>
                <ellipse cx="564" cy="{gy - 6}" rx="6.5" ry="2.0" fill="#d4a24a" stroke="#ffe5a3" stroke-width="0.7"/>
                <ellipse cx="564" cy="{gy - 10}" rx="6.5" ry="2.0" fill="#f4c465" stroke="#fffbeb" stroke-width="0.7"/>
                <ellipse cx="564" cy="{gy - 14}" rx="6.5" ry="2.0" fill="#fff3c4" stroke="#fffbeb" stroke-width="0.7"/>
                <circle id="sh-b31-coins-glint" cx="565" cy="{gy - 15}" r="4.5" fill="#fffbeb" opacity="0.88"/>
              </g>
            </g>"""

    markup = f"""
          <!-- Beat 31: Generous Hand & Barakah — coursed stone archway, offering basket & brass coins, swaying lantern & extended light -->
          <g id="sh-beat-31" opacity="0">
            <!-- Feathered upper-right sanctuary key-light wash starting cleanly at y=0 -->
            <polygon points="565,0 855,0 980,{gy} 340,{gy}" fill="url(#sh-ray-soft-gold)" opacity="0.30"/>
            <ellipse cx="685" cy="780" rx="305" ry="280" fill="url(#sh-gold-aura)" opacity="0.56"/>
            <!-- Courtyard background stone wall flank courses -->
            <rect x="120" y="540" width="395" height="508" fill="#060c18" opacity="0.52"/>
            <rect x="895" y="540" width="125" height="508" fill="#060c18" opacity="0.52"/>
            {"".join(wall_lines)}
            <!-- Pointed sanctuary portal recess & inner depth -->
            {build_islamic_arch_svg(705, gy, 185, 585, stroke="#f4c465", fill="#091322", stroke_width=2.0)}
            <polygon points="560,520 850,520 935,{gy} 475,{gy}" fill="url(#sh-ray-soft-gold)" opacity="0.22"/>
            <!-- Radial bevel voussoirs + keystone -->
            {"".join(voussoirs)}
            <polygon points="688,482 683,444 727,444 722,482" fill="#182742" stroke="#ffe5a3" stroke-width="1.5"/>
            <circle cx="705" cy="462" r="3.0" fill="#fffbeb"/>
            <!-- Flank engaged pilasters grounded to terrace -->
            <ellipse cx="508" cy="{gy + 1}" rx="34" ry="7" fill="url(#sh-shadow-ao)" opacity="0.78"/>
            <rect x="490" y="732" width="32" height="{gy - 732}" fill="#0d1729" stroke="#f4c465" stroke-width="1.2"/>
            <rect x="484" y="718" width="44" height="16" rx="2" fill="#15233b" stroke="#ffe5a3" stroke-width="1.2"/>
            <ellipse cx="902" cy="{gy + 1}" rx="34" ry="7" fill="url(#sh-shadow-ao)" opacity="0.78"/>
            <rect x="888" y="732" width="32" height="{gy - 732}" fill="#0d1729" stroke="#f4c465" stroke-width="1.2"/>
            <rect x="882" y="718" width="44" height="16" rx="2" fill="#15233b" stroke="#ffe5a3" stroke-width="1.2"/>
            <!-- Dressed stone courtyard floor terrace & golden portal spill -->
            <rect x="110" y="1048" width="910" height="46" fill="#0b1424" stroke="#f4c465" stroke-width="1.1"/>
            <line x1="110" y1="1048" x2="1020" y2="1048" stroke="#ffe5a3" stroke-width="1.4" opacity="0.56"/>
            {floor_seams}
            <polygon id="sh-b31-floor-glow" points="525,1048 885,1048 945,1094 375,1094" fill="url(#sh-reflection-fade)" opacity="0.64"/>
            {_hanging_lantern_svg("sh-b31-doorlan", 705, 480, 170, 0.88)}
            {"".join(ripples)}
            {motes_svg}
            {offering_svg}
            <!-- Grounded figure contact AO shadows & leftward cast shadow -->
            <ellipse id="sh-b31-shadow-a" cx="388" cy="{gy + 1}" rx="56" ry="9" fill="url(#sh-shadow-ao)" opacity="0.76"/>
            <ellipse id="sh-b31-shadow-b" cx="614" cy="{gy + 1}" rx="50" ry="8.5" fill="url(#sh-shadow-ao)" opacity="0.74"/>
{build_articulated_figure("sh-b31", 405, gy, pose="standing", show_arms=True, carry_lantern=True, scale=1.50, rim_color="#ffe5a3", facing="right")}
{build_articulated_figure("sh-b31b", 625, gy, pose="kneeling", show_arms=True, scale=1.32, rim_color="#99f6e4", facing="left")}
          </g>"""

    g_step, g_reps = capped_cycle(dur, 2.20)
    tweens = "\n".join([
        build_standing_gesture_tweens("sh-b31", t0, dur, gesture="extend", facing="right", carry_lantern=True),
        build_kneeling_devotion_tweens("sh-b31b", t0, dur, sway="dua", facing="left"),
        build_pendulum_lantern_tweens("sh-b31-doorlan", t0, dur, amplitude=2.8),
        build_ripple_rings_tweens("sh-b31", t0, dur, count=3, ideal_step=1.90, max_scale=2.45),
        f'      tl.fromTo("#sh-b31-floor-glow", {{ scaleX: 0.92, opacity: 0.44, transformOrigin: "50% 0%" }}, {{ scaleX: 1.08, opacity: 0.76, transformOrigin: "50% 0%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b31-coins-glint", {{ scale: 0.65, opacity: 0.35, transformOrigin: "50% 50%" }}, {{ scale: 1.45, opacity: 1.0, transformOrigin: "50% 50%", duration: {capped_cycle(dur, 1.35)[0]:.2f}, repeat: {capped_cycle(dur, 1.35)[1]}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b31-shadow-a", t0, dur, period_s=2.40, shift_x=2.5, min_opacity=0.58, max_opacity=0.82, skew_deg=1.5),
        build_shadow_pulse_tweens("sh-b31-shadow-b", t0, dur, period_s=2.40, shift_x=2.5, min_opacity=0.56, max_opacity=0.80, skew_deg=1.5),
        motes_tw,
    ])
    return markup, tweens


def build_beat_32_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 32 (parents_shelter): Warm shelter alcove, timber roof beams, hanging lantern, stone bench & cushions."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b32", t0, dur, seed=3232, count=16, x_min=240, x_max=840, y_min=520, y_max=980, palette=("#fffbeb", "#ffe5a3", "#fde68a")
    )
    b_step, b_reps = capped_cycle(dur, 2.60)

    def _cubic_pt(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], u: float) -> tuple[float, float]:
        mu = 1.0 - u
        return (
            mu**3 * p0[0] + 3 * mu**2 * u * p1[0] + 3 * mu * u**2 * p2[0] + u**3 * p3[0],
            mu**3 * p0[1] + 3 * mu**2 * u * p1[1] + 3 * mu * u**2 * p2[1] + u**3 * p3[1],
        )

    def _cubic_tan(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], u: float) -> tuple[float, float]:
        mu = 1.0 - u
        tx = 3 * mu**2 * (p1[0] - p0[0]) + 6 * mu * u * (p2[0] - p1[0]) + 3 * u**2 * (p3[0] - p2[0])
        ty = 3 * mu**2 * (p1[1] - p0[1]) + 6 * mu * u * (p2[1] - p1[1]) + 3 * u**2 * (p3[1] - p2[1])
        mag = math.hypot(tx, ty) or 1.0
        return (tx / mag, ty / mag)

    # Beveled stone arch voussoirs around the shelter alcove (cx=540, half_w=340, height=560)
    cx, hw, h_arch = 540.0, 340.0, 560.0
    sh_y = gy - h_arch * 0.56
    ap_y = gy - h_arch
    voussoirs: list[str] = []
    for p0, p1, p2, p3, nsign in (
        ((cx - hw, sh_y), (cx - hw, ap_y + h_arch * 0.14), (cx - hw * 0.35, ap_y + 18.0), (cx, ap_y), 1.0),
        ((cx + hw, sh_y), (cx + hw, ap_y + h_arch * 0.14), (cx + hw * 0.35, ap_y + 18.0), (cx, ap_y), -1.0),
    ):
        segs = 8
        for k in range(segs):
            a = _cubic_pt(p0, p1, p2, p3, k / segs)
            b = _cubic_pt(p0, p1, p2, p3, (k + 1) / segs)
            ta = _cubic_tan(p0, p1, p2, p3, k / segs)
            tb = _cubic_tan(p0, p1, p2, p3, (k + 1) / segs)
            na = (nsign * ta[1], -nsign * ta[0])
            nb = (nsign * tb[1], -nsign * tb[0])
            ao = (a[0] + na[0] * 32.0, a[1] + na[1] * 32.0)
            bo = (b[0] + nb[0] * 32.0, b[1] + nb[1] * 32.0)
            shade = "#121e33" if k % 2 == 0 else "#0c1626"
            voussoirs.append(
                f'<polygon points="{a[0]:.1f},{a[1]:.1f} {ao[0]:.1f},{ao[1]:.1f} {bo[0]:.1f},{bo[1]:.1f} {b[0]:.1f},{b[1]:.1f}" '
                f'fill="{shade}" stroke="#f4c465" stroke-width="1.0" opacity="0.88"/>'
                f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ffe5a3" stroke-width="1.4" opacity="0.62"/>'
            )

    # Interior alcove ashlar courses & stone floor seams
    wall_lines: list[str] = []
    for ry in range(740, 1048, 52):
        wall_lines.append(f'<line x1="215" y1="{ry}" x2="865" y2="{ry}" stroke="#1a2a44" stroke-width="1.0" opacity="0.30"/>')
    floor_seams = "".join(
        f'<line x1="{sx}" y1="1056" x2="{sx - 20}" y2="1094" stroke="#f4c465" stroke-width="0.9" opacity="0.24"/>'
        for sx in range(180, 960, 96)
    )

    # Angled ceiling timber rafters under protective arched roof beam
    rafters = "".join(
        f'<line x1="{540 + dx}" y1="486" x2="{540 + dx * 2.1:.1f}" y2="572" stroke="#3c2a1b" stroke-width="5.5" stroke-linecap="round"/>'
        f'<line x1="{540 + dx}" y1="488" x2="{540 + dx * 2.1:.1f}" y2="572" stroke="#d4a24a" stroke-width="1.0" opacity="0.38"/>'
        for dx in (-110, -55, 0, 55, 110)
    )

    markup = f"""
          <!-- Beat 32: Shelter & Filial Kindness (Birr al-Walidayn) — beveled stone alcove, timber roof beams, hanging lantern, stone bench & two generations -->
          <g id="sh-beat-32" opacity="0">
            <!-- Soft warm overhead halo + hearth light shaft starting at y=0 -->
            <polygon points="330,0 750,0 890,{gy} 190,{gy}" fill="url(#sh-ray-soft-gold)" opacity="0.22"/>
            <circle cx="540" cy="790" r="340" fill="url(#sh-gold-aura)" opacity="0.58"/>
            <!-- Vaulted sanctuary stone alcove -->
            {build_islamic_arch_svg(540, gy, 340, 560, stroke="#f4c465", fill="#07101d", stroke_width=1.8, opacity=0.84)}
            {"".join(wall_lines)}
            {"".join(voussoirs)}
            <polygon points="520,506 514,466 566,466 560,506" fill="#182742" stroke="#ffe5a3" stroke-width="1.5"/>
            <circle cx="540" cy="486" r="3.2" fill="#fffbeb"/>
            <!-- Grounded stone pilasters supporting the timber shelter cross-beam -->
            <ellipse cx="204" cy="{gy + 1}" rx="38" ry="7.5" fill="url(#sh-shadow-ao)" opacity="0.80"/>
            <rect x="184" y="576" width="40" height="{gy - 576}" fill="#0c1626" stroke="#f4c465" stroke-width="1.3"/>
            <rect x="176" y="562" width="56" height="18" rx="2" fill="#16243d" stroke="#ffe5a3" stroke-width="1.3"/>
            <ellipse cx="876" cy="{gy + 1}" rx="38" ry="7.5" fill="url(#sh-shadow-ao)" opacity="0.80"/>
            <rect x="856" y="576" width="40" height="{gy - 576}" fill="#0c1626" stroke="#f4c465" stroke-width="1.3"/>
            <rect x="848" y="562" width="56" height="18" rx="2" fill="#16243d" stroke="#ffe5a3" stroke-width="1.3"/>
            <!-- Protective layered timber roof beams & carved corbel brackets -->
            <g id="sh-b32-beams">
              {rafters}
              <rect x="196" y="568" width="688" height="16" rx="2" fill="#2c2017" stroke="#d4a24a" stroke-width="1.3"/>
              <line x1="200" y1="582" x2="880" y2="582" stroke="#ffe5a3" stroke-width="1.4" opacity="0.58"/>
              <path d="M224 584 L268 584 L224 622 Z" fill="#231a13" stroke="#d4a24a" stroke-width="1.1"/>
              <path d="M856 584 L812 584 L856 622 Z" fill="#231a13" stroke="#d4a24a" stroke-width="1.1"/>
            </g>
            <!-- Soft draped fabric shelter canopy valance (lightweight layered cloth) -->
            <g id="sh-b32-canopy">
              <path d="M224 584 Q382 624 540 596 Q698 624 856 584 L856 574 Q540 520 224 574 Z" fill="#0d2624" opacity="0.82"/>
              <path d="M224 584 Q382 624 540 596 Q698 624 856 584" fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.54"/>
              <path d="M236 574 Q540 526 844 574" fill="none" stroke="#99f6e4" stroke-width="1.3" opacity="0.34"/>
            </g>
            <!-- Dressed stone courtyard floor + warm hearth golden reflection pool -->
            <rect x="140" y="1056" width="800" height="38" fill="#091222" stroke="#f4c465" stroke-width="1.1"/>
            <line x1="140" y1="1056" x2="940" y2="1056" stroke="#ffe5a3" stroke-width="1.4" opacity="0.52"/>
            {floor_seams}
            <ellipse id="sh-b32-hearth-pool" cx="540" cy="1072" rx="235" ry="20" fill="url(#sh-reflection-fade)" opacity="0.62"/>
            <!-- Grounded carved stone bench & woven geometric cushion/bolster beneath elder -->
            <g id="sh-b32-bench">
              <ellipse cx="628" cy="{gy + 1}" rx="94" ry="9" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <rect x="546" y="{gy - 22}" width="164" height="22" rx="2" fill="#101b30" stroke="#f4c465" stroke-width="1.2"/>
              <rect x="540" y="{gy - 30}" width="176" height="10" rx="2" fill="#182742" stroke="#ffe5a3" stroke-width="1.2"/>
              <!-- Woven rug drape & bolster pillow -->
              <rect x="556" y="{gy - 37}" width="144" height="9" rx="3" fill="#1e3545" stroke="#d4a24a" stroke-width="1.0"/>
              <ellipse cx="678" cy="{gy - 42}" rx="20" ry="11" fill="#172d3d" stroke="#ffe5a3" stroke-width="1.1"/>
              <line x1="576" y1="{gy - 32}" x2="676" y2="{gy - 32}" stroke="#ffe5a3" stroke-width="0.9" opacity="0.52"/>
            </g>
            <!-- Grounded low brass tray & warm tea/water clay vessel between figures -->
            <g id="sh-b32-tray">
              <ellipse cx="518" cy="{gy + 1}" rx="26" ry="5" fill="url(#sh-shadow-ao)" opacity="0.78"/>
              <ellipse cx="518" cy="{gy - 2}" rx="22" ry="3.5" fill="#182742" stroke="#ffe5a3" stroke-width="1.1"/>
              <path d="M510 {gy - 4} Q508 {gy - 19} 515 {gy - 22} L521 {gy - 22} Q528 {gy - 19} 526 {gy - 4} Z" fill="#8b6232" stroke="#ffe5a3" stroke-width="1.0"/>
              <circle cx="518" cy="{gy - 24}" r="3.2" fill="#132238" stroke="#f4c465" stroke-width="0.9"/>
            </g>
            {_hanging_lantern_svg("sh-b32-lan", 540, 506, 165, 0.90)}
            {motes_svg}
            <!-- Grounded contact AO shadows under both generations -->
            <ellipse cx="460" cy="{gy + 1}" rx="50" ry="8.5" fill="url(#sh-shadow-ao)" opacity="0.76"/>
            <ellipse cx="595" cy="{gy - 30}" rx="44" ry="7" fill="url(#sh-shadow-ao)" opacity="0.68"/>
{build_articulated_figure("sh-b32a", 460, gy, pose="standing", show_arms=True, scale=1.50, rim_color="#ffe5a3", facing="right")}
{build_articulated_figure("sh-b32b", 595, gy - 32, pose="kneeling", show_arms=True, scale=1.34, rim_color="#fde68a", facing="left")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b32-canopy", {{ scaleY: 0.96, transformOrigin: "50% 0%" }}, {{ scaleY: 1.05, transformOrigin: "50% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b32-hearth-pool", t0, dur, period_s=2.35, shift_x=3.0, min_opacity=0.42, max_opacity=0.72, skew_deg=1.2),
        build_pendulum_lantern_tweens("sh-b32-lan", t0, dur, amplitude=2.5),
        build_standing_gesture_tweens("sh-b32a", t0, dur, gesture="heart", facing="right"),
        build_kneeling_devotion_tweens("sh-b32b", t0, dur, sway="dua", facing="left"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_33_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 33 (scales_horizon): Monumental Al-Mizan brass balance with damped pendulum pans, astrolabe & witness."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b33", t0, dur, seed=3333, count=18, x_min=190, x_max=890, y_min=300, y_max=960
    )

    def _pan_cradle_svg(side: str, arm_x: int, orb_count: int) -> str:
        orbs = "".join(
            f'<circle cx="{-22 + j * 22}" cy="176" r="11" fill="#fffbeb" stroke="#f4c465" stroke-width="1.4" opacity="0.88"/>'
            for j in range(orb_count)
        )
        return f"""
                <g transform="translate({arm_x}, 0)">
                  <g id="sh-b33-pan-{side}">
                    <!-- Suspension ring pivoted cleanly at (0, 0) -->
                    <circle cx="0" cy="0" r="7" fill="#0d172a" stroke="#ffe5a3" stroke-width="2.2"/>
                    <line x1="0" y1="6" x2="0" y2="34" stroke="#ffe5a3" stroke-width="2.4"/>
                    <circle cx="0" cy="34" r="5" fill="#f4c465"/>
                    <!-- Tri-chain brass cradle lines -->
                    <line x1="0" y1="34" x2="-68" y2="180" stroke="#f4c465" stroke-width="1.9" opacity="0.85"/>
                    <line x1="0" y1="34" x2="0" y2="180" stroke="#ffe5a3" stroke-width="1.6" opacity="0.65"/>
                    <line x1="0" y1="34" x2="68" y2="180" stroke="#f4c465" stroke-width="1.9" opacity="0.85"/>
                    <!-- Luminous deed orbs resting on pan rim -->
                    <circle cx="0" cy="170" r="52" fill="url(#sh-gold-aura)" opacity="0.58"/>
                    {orbs}
                    <!-- Sculpted hammered-brass scale bowl -->
                    <ellipse cx="0" cy="182" rx="74" ry="8" fill="#18253a" stroke="#ffe5a3" stroke-width="2.0"/>
                    <path d="M-74 182 C-66 226 66 226 74 182 Z" fill="#0e1729" stroke="#f4c465" stroke-width="2.2"/>
                    <path d="M-54 196 Q0 214 54 196" fill="none" stroke="#ffe5a3" stroke-width="1.4" opacity="0.65"/>
                    <circle cx="0" cy="218" r="5" fill="#f4c465"/>
                  </g>
                </g>"""

    markup = f"""
          <!-- Beat 33: Celestial Scales of Al-Mizan — engraved astrolabe dial, carved pillar, damped rocking beam & gravity-leveled pans -->
          <g id="sh-beat-33" opacity="0">
            <circle id="sh-b33-aura" cx="540" cy="540" r="340" fill="url(#sh-gold-aura)" opacity="0.60"/>
            <!-- Background sanctuary framing arch -->
            {build_islamic_arch_svg(540, gy, 375, 760, stroke="#f4c465", fill="none", stroke_width=1.4, opacity=0.32)}
            <!-- Slowly rotating celestial astrolabe ring & degree scale behind fulcrum -->
            <g transform="translate(540, 470)">
              <g id="sh-b33-astrolabe">
                <circle cx="0" cy="0" r="265" fill="none" stroke="#f4c465" stroke-width="1.5" opacity="0.34" stroke-dasharray="10 10"/>
                <circle cx="0" cy="0" r="210" fill="none" stroke="#99f6e4" stroke-width="1.2" opacity="0.28"/>
                {build_astrolabe_ticks_svg(0, 0, 265, step_deg=15, color="#ffe5a3", opacity=0.45)}
              </g>
            </g>
            <!-- Engraved degree arc above fulcrum to track vertical needle alignment -->
            <path d="M475 405 A95 95 0 0 1 605 405" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.58"/>
            {build_astrolabe_ticks_svg(540, 470, 96, step_deg=12, start_deg=-132, end_deg=-40, color="#ffe5a3", opacity=0.72)}

            <!-- Stepped marble pedestal & fluted central brass column -->
            <polygon points="435,{gy} 645,{gy} 625,{gy - 28} 455,{gy - 28}" fill="#0c1526" stroke="#f4c465" stroke-width="2.0"/>
            <polygon points="470,{gy - 28} 610,{gy - 28} 588,{gy - 66} 492,{gy - 66}" fill="#111d33" stroke="#f4c465" stroke-width="1.8"/>
            <path d="M522 {gy - 66} L529 485 L551 485 L558 {gy - 66} Z" fill="#132138" stroke="#f4c465" stroke-width="2.2"/>
            <line x1="540" y1="{gy - 72}" x2="540" y2="495" stroke="#ffe5a3" stroke-width="1.6" opacity="0.48"/>
            <!-- Carved Corinthian-Islamic capital collar + jewel hub -->
            <path d="M506 492 Q540 472 574 492 L564 510 L516 510 Z" fill="#182742" stroke="#ffe5a3" stroke-width="1.8"/>
            <!-- Top finial spire crowning the fulcrum -->
            <line x1="540" y1="455" x2="540" y2="335" stroke="#ffe5a3" stroke-width="3.2" stroke-linecap="round"/>
            <path d="M532 325 A12 12 0 1 0 552 335 A9 9 0 1 1 532 325 Z" fill="#ffe5a3"/>

            <!-- Rocking Filigree Balance Beam pivoted at exact fulcrum (540, 470) -->
            <g id="sh-b33-beam-anchor" transform="translate(540, 470)">
              <g id="sh-b33-beam">
                <!-- Upward equilibrium pointer needle attached rigidly to beam -->
                <polygon points="0,-108 6,-14 -6,-14" fill="#fffbeb" opacity="0.92"/>
                <!-- Sculpted tapering beam arms with filigree scroll tips -->
                <path d="M-245 -3 Q-120 -16 0 -10 Q120 -16 245 -3 L245 4 Q120 11 0 8 Q-120 11 -245 4 Z"
                      fill="#182742" stroke="#ffe5a3" stroke-width="2.4"/>
                <circle cx="-135" cy="0" r="6" fill="none" stroke="#f4c465" stroke-width="1.6" opacity="0.72"/>
                <circle cx="135" cy="0" r="6" fill="none" stroke="#f4c465" stroke-width="1.6" opacity="0.72"/>
                <!-- Fulcrum bearing boss -->
                <circle cx="0" cy="0" r="18" fill="#0d172a" stroke="#ffe5a3" stroke-width="2.6"/>
                <circle cx="0" cy="0" r="7" fill="#fffbeb"/>
{_pan_cradle_svg("l", -245, 3)}
{_pan_cradle_svg("r", 245, 3)}
              </g>
            </g>
            {motes_svg}
{build_articulated_figure("sh-b33", 230, gy, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3", facing="right")}
          </g>"""

    # Realistic 3-phase damped harmonic oscillation + gravity counter-rotation keeping pans horizontal!
    safe_dur = max(0.8, float(dur))
    p1 = round(safe_dur * 0.34, 2)
    p2 = round(safe_dur * 0.24, 2)
    p3 = round(safe_dur * 0.22, 2)
    t1 = round(t0 + p1, 2)
    t2 = round(t1 + p2, 2)
    a_step, a_reps = capped_cycle(safe_dur, 6.0)

    tweens = "\n".join([
        # Main beam damped harmonic rock (-10.5 -> +4.2 -> -1.8 -> 0.0) pinned strictly at fulcrum jewel (0, 0)
        f'      tl.fromTo("#sh-b33-beam", {{ rotation: -10.5, transformOrigin: shLocalOrigin("#sh-b33-beam", 0, 0) }}, {{ rotation: 4.2, transformOrigin: shLocalOrigin("#sh-b33-beam", 0, 0), duration: {p1:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.to("#sh-b33-beam", {{ rotation: -1.8, transformOrigin: shLocalOrigin("#sh-b33-beam", 0, 0), duration: {p2:.2f}, ease: "sine.inOut", immediateRender: false }}, {t1:.2f});',
        f'      tl.to("#sh-b33-beam", {{ rotation: 0.0, transformOrigin: shLocalOrigin("#sh-b33-beam", 0, 0), duration: {p3:.2f}, ease: "power2.out", immediateRender: false }}, {t2:.2f});',
        # Left & right pans counter-rotate around their exact upper-center suspension rings (0, 0) so gravity keeps trays strictly horizontal!
        f'      tl.fromTo("#sh-b33-pan-l", {{ rotation: 10.5, transformOrigin: shLocalOrigin("#sh-b33-pan-l", 0, 0) }}, {{ rotation: -4.2, transformOrigin: shLocalOrigin("#sh-b33-pan-l", 0, 0), duration: {p1:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.to("#sh-b33-pan-l", {{ rotation: 1.8, transformOrigin: shLocalOrigin("#sh-b33-pan-l", 0, 0), duration: {p2:.2f}, ease: "sine.inOut", immediateRender: false }}, {t1:.2f});',
        f'      tl.to("#sh-b33-pan-l", {{ rotation: 0.0, transformOrigin: shLocalOrigin("#sh-b33-pan-l", 0, 0), duration: {p3:.2f}, ease: "power2.out", immediateRender: false }}, {t2:.2f});',
        f'      tl.fromTo("#sh-b33-pan-r", {{ rotation: 10.5, transformOrigin: shLocalOrigin("#sh-b33-pan-r", 0, 0) }}, {{ rotation: -4.2, transformOrigin: shLocalOrigin("#sh-b33-pan-r", 0, 0), duration: {p1:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.to("#sh-b33-pan-r", {{ rotation: 1.8, transformOrigin: shLocalOrigin("#sh-b33-pan-r", 0, 0), duration: {p2:.2f}, ease: "sine.inOut", immediateRender: false }}, {t1:.2f});',
        f'      tl.to("#sh-b33-pan-r", {{ rotation: 0.0, transformOrigin: shLocalOrigin("#sh-b33-pan-r", 0, 0), duration: {p3:.2f}, ease: "power2.out", immediateRender: false }}, {t2:.2f});',
        # Celestial astrolabe & aura breathing
        f'      tl.fromTo("#sh-b33-astrolabe", {{ rotation: -8, transformOrigin: "50% 50%" }}, {{ rotation: 16, transformOrigin: "50% 50%", duration: {a_step:.2f}, repeat: {a_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b33-aura", {{ scale: 0.92, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.76, transformOrigin: "50% 50%", duration: {round(min(2.4, safe_dur), 2):.2f}, repeat: {capped_cycle(safe_dur, 2.4)[1]}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_standing_gesture_tweens("sh-b33", t0, safe_dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_34_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 34 (caravan_hijrah): Moonlit layered dunes, sculpted camel caravan, dust plumes & lantern walker."""
    gy = STAGE_GROUND_Y
    w_step, w_reps = capped_cycle(dur, 2.40)
    d_step, d_reps = capped_cycle(dur, 3.40)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b34", t0, dur, seed=3434, count=16, x_min=90, x_max=990, y_min=360, y_max=955, palette=("#ffe5a3", "#fde68a", "#bae6fd")
    )

    def _sculpted_camel_svg(cx: float, cy: float, sc: float, *, has_rider: bool = False) -> str:
        """Anatomical dromedary silhouette with hump, saddle drape, curved neck, bent legs & moonlit rim."""
        rider_svg = (
            '<path d="M-8 -44 C-10 -56 -2 -62 4 -58 C8 -54 7 -44 6 -36 L-10 -36 Z" fill="#050b16"/>'
            '<circle cx="1" cy="-65" r="5.2" fill="#050b16"/>'
            '<path d="M-3 -67 Q1 -72 6 -66" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.58"/>'
            if has_rider
            else ""
        )
        return f"""
              <g transform="translate({cx:.1f}, {cy:.1f}) scale({sc:.2f})">
                <ellipse cx="0" cy="1.5" rx="34" ry="5.5" fill="url(#sh-shadow-ao)" opacity="0.78"/>
                <!-- Tail -->
                <path d="M-29 -27 Q-38 -20 -36 -8" fill="none" stroke="#060c18" stroke-width="2.4" stroke-linecap="round"/>
                <!-- Far legs -->
                <path d="M-22 -18 L-24 -6 L-27 1 M12 -18 L15 -6 L17 1" fill="none" stroke="#050912" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
                <!-- Near legs with hock bend & padded hooves -->
                <path d="M-16 -19 L-14 -7 L-18 1.2 M18 -19 L19 -7 L23 1.2" fill="none" stroke="#081120" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
                <ellipse cx="-18" cy="1.2" rx="4.2" ry="1.8" fill="#060c18"/>
                <ellipse cx="23" cy="1.2" rx="4.2" ry="1.8" fill="#060c18"/>
                <!-- Sculpted torso, chest, hump & arched S-neck -->
                <path d="M-29 -24 C-31 -34 -22 -42 -12 -43 C-6 -56 8 -57 14 -42 C21 -40 28 -34 32 -29 C38 -31 44 -41 47 -52 C49 -57 54 -60 61 -58 L65 -54 C64 -51 59 -50 55 -50 C52 -37 46 -22 36 -17 C28 -14 19 -14 11 -16 C-2 -14 -16 -14 -25 -18 Z"
                      fill="#07101f"/>
                <!-- Saddle blanket & strapped travel packs -->
                <path d="M-15 -41 C-4 -49 9 -48 15 -39 L13 -27 L-16 -27 Z" fill="#132238" stroke="#f4c465" stroke-width="1.0" opacity="0.92"/>
                <rect x="-12" y="-38" width="10" height="12" rx="2.5" fill="#1d2f49" stroke="#d4a24a" stroke-width="0.9"/>
                <rect x="0" y="-37" width="9" height="10" rx="2.5" fill="#1a2c44" stroke="#d4a24a" stroke-width="0.9"/>
                <path d="M-16 -30 Q0 -26 14 -30" fill="none" stroke="#ffe5a3" stroke-width="0.9" opacity="0.52"/>
                <!-- Ear -->
                <path d="M51 -58 L49 -63 L54 -59 Z" fill="#07101f"/>
                {rider_svg}
                <!-- Moonlit crescent rim highlight (key light from upper-left) -->
                <path d="M-29 -25 C-30 -35 -22 -42 -12 -43 C-6 -56 7 -57 13 -43 M46 -50 C49 -56 54 -60 60 -58"
                      fill="none" stroke="#ffe5a3" stroke-width="1.35" opacity="0.62" stroke-linecap="round"/>
              </g>"""

    # Lead guide silhouette walking ahead of caravan on ridge
    lead_guide_svg = """
              <g transform="translate(868, 868) scale(0.92)">
                <ellipse cx="0" cy="1.5" rx="14" ry="4" fill="url(#sh-shadow-ao)" opacity="0.72"/>
                <path d="M-9 0 C-10 -18 -8 -36 -3 -46 L4 -46 C9 -36 10 -18 9 0 Z" fill="#07101f"/>
                <circle cx="0" cy="-54" r="6.2" fill="#07101f"/>
                <path d="M-4 -57 Q0 -61 5 -56" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.65"/>
                <path d="M3 -38 L14 -32 L12 -2" fill="none" stroke="#111e33" stroke-width="2.0" stroke-linecap="round"/>
                <line x1="16" y1="-58" x2="14" y2="0" stroke="#182742" stroke-width="1.8"/>
                <circle cx="16" cy="-58" r="14" fill="url(#sh-gold-aura)" opacity="0.62"/>
                <circle cx="16" cy="-58" r="2.6" fill="#fffbeb"/>
              </g>"""

    # Grounded foreground desert stones & wind-rippled sand contour arcs
    ripples_mid = (
        '<path d="M60 882 Q210 848 390 866" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.22"/>'
        '<path d="M120 902 Q290 868 480 888" fill="none" stroke="#bae6fd" stroke-width="0.9" opacity="0.16"/>'
        '<path d="M610 896 Q790 868 990 888" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.18"/>'
    )
    ripples_fg = (
        '<path d="M25 978 Q185 936 375 966" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.26"/>'
        '<path d="M160 1004 Q350 968 575 996" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.20"/>'
        '<path d="M510 982 Q725 948 945 978" fill="none" stroke="#bae6fd" stroke-width="1.0" opacity="0.16"/>'
        '<path d="M690 1022 Q865 992 1045 1018" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.18"/>'
    )
    footprints = "".join(
        f'<ellipse cx="{95 + i * 38}" cy="{1062 - (i % 2) * 5}" rx="7.5" ry="2.6" fill="#040812" opacity="{0.20 + i * 0.04:.2f}"/>'
        for i in range(6)
    )
    pebbles = (
        '<g id="sh-b34-pebbles">'
        '<ellipse cx="145" cy="1066" rx="22" ry="6" fill="url(#sh-shadow-ao)" opacity="0.72"/>'
        '<path d="M126 1066 Q135 1051 154 1055 Q166 1058 164 1066 Z" fill="#0c1728" stroke="#ffe5a3" stroke-width="0.9" stroke-opacity="0.45"/>'
        '<ellipse cx="892" cy="1058" rx="34" ry="8" fill="url(#sh-shadow-ao)" opacity="0.76"/>'
        '<path d="M862 1058 Q878 1034 908 1042 Q924 1048 922 1058 Z" fill="#0c1728" stroke="#ffe5a3" stroke-width="0.9" stroke-opacity="0.35"/>'
        '</g>'
    )

    markup = f"""
          <!-- Beat 34: Hijrah Journey Ridge — distant night peaks, crescent moon, sculpted camel caravan, wind-rippled dunes & lantern walker -->
          <g id="sh-beat-34" opacity="0" data-pace="{pace}">
            <!-- Upper-left moon key light glow & feathered atmospheric shaft -->
            <polygon points="105,0 385,0 640,940 20,940" fill="url(#sh-ray-soft-gold)" opacity="0.22"/>
            <circle cx="245" cy="296" r="175" fill="url(#sh-gold-aura)" opacity="0.54"/>
            <path d="M250 240 A56 56 0 1 0 250 352 A42 42 0 1 1 250 240 Z" fill="#fff3c4" opacity="0.94"/>
            <!-- Distant night mountain ridge depth behind desert horizon -->
            <g opacity="0.72">
              {build_layered_mountain_ridge_svg(gy=gy, peaks=[(110, 742), (340, 690), (610, 735), (890, 678)], fill_far="#050b16", fill_mid="#081224", rim_color="#94a3b8", ridge_light="#ffe5a3")}
            </g>
            <!-- Sweeping shooting-star streak -->
            <path id="sh-b34-comet" d="M620 258 Q760 288 885 352" fill="none" stroke="url(#sh-comet-grad)" stroke-width="3" stroke-linecap="round" stroke-dasharray="140 260"/>
            <!-- Far dune crest (moonlit left slope, cool shaded leeward right slope) -->
            <path d="M0 950 Q310 822 650 900 T1080 852 L1080 1094 L0 1094 Z" fill="#091224" opacity="0.92"/>
            <path d="M0 950 Q310 822 650 900 T1080 852" fill="none" stroke="#ffe5a3" stroke-width="1.4" opacity="0.34"/>
            {ripples_mid}
            <!-- Drifting dust plume layer behind caravan -->
            <g id="sh-b34-dust-far" opacity="0.32">
              <ellipse cx="645" cy="878" rx="95" ry="12" fill="url(#sh-gold-aura)"/>
              <ellipse cx="785" cy="884" rx="110" ry="14" fill="url(#sh-gold-aura)"/>
            </g>
            <!-- Sculpted 3-camel Hijrah caravan with saddle packs, catenary lead ropes & guide -->
            <g id="sh-b34-caravan" opacity="0.94">
              <!-- Catenary lead ropes connecting camels to guide -->
              <path d="M684 821 Q704 835 724 830 M781 826 Q799 841 816 838 M848 844 Q856 854 862 845"
                    fill="none" stroke="#d4a24a" stroke-width="1.15" opacity="0.58"/>
              {_sculpted_camel_svg(635, 868, 0.96, has_rider=True)}
              {_sculpted_camel_svg(732, 874, 0.90, has_rider=False)}
              {_sculpted_camel_svg(816, 876, 0.80, has_rider=False)}
              {lead_guide_svg}
            </g>
            <!-- Mid-to-foreground shaded wind-rippled dune plane -->
            <path d="M0 1094 L0 952 Q295 882 595 954 T1080 932 L1080 1094 Z" fill="#0d192b" opacity="0.97"/>
            <path d="M0 952 Q295 882 595 954" fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.52"/>
            <path d="M595 954 Q835 1002 1080 932" fill="none" stroke="#94a3b8" stroke-width="1.1" opacity="0.24"/>
            <!-- Subtle dark floor shade along lower right leeward slope -->
            <polygon points="540,948 1080,932 1080,1094 540,1094" fill="#050b16" opacity="0.34"/>
            {ripples_fg}
            {footprints}
            {pebbles}
            <!-- Drifting low desert sand haze -->
            <g id="sh-b34-dust-near" opacity="0.26">
              <ellipse cx="320" cy="1044" rx="145" ry="18" fill="url(#sh-gold-aura)"/>
              <ellipse cx="690" cy="1056" rx="135" ry="16" fill="url(#sh-gold-aura)"/>
            </g>
            {motes_svg}
            <g id="sh-b34-walker-wrap">
              <!-- Warm localized lantern bounce light illuminating the dune surface under the traveler -->
              <ellipse id="sh-b34-lan-bounce" cx="356" cy="1062" rx="125" ry="22" fill="url(#sh-gold-aura)" opacity="0.58"/>
{build_articulated_figure("sh-b34", 310, gy, pose="walking", carry_lantern=True, scale=1.46, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        build_walking_kinematics_tweens("sh-b34", t0, dur, pace=pace, wrap_id="sh-b34-walker-wrap", start_x=-25, end_x=265, carry_lantern=True),
        f'      tl.fromTo("#sh-b34-caravan", {{ x: -24 }}, {{ x: 42, duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b34-dust-far", {{ x: -38, opacity: 0.18 }}, {{ x: 46, opacity: 0.40, duration: {d_step:.2f}, repeat: {d_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b34-dust-near", {{ x: -52, opacity: 0.14 }}, {{ x: 58, opacity: 0.34, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b34-lan-bounce", t0, dur, period_s=1.90, shift_x=4.0, min_opacity=0.40, max_opacity=0.72, skew_deg=1.5),
        f'      tl.fromTo("#sh-b34-comet", {{ strokeDashoffset: 180, opacity: 0.15 }}, {{ strokeDashoffset: -180, opacity: 0.88, duration: {w_step:.2f}, repeat: {w_reps}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        motes_tw,
    ])
    return markup, tweens


def build_beat_35_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 35 (open_gates): Grand carved mashrabiya double doors, beveled voussoir arch, flank lanterns & golden floor spill."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b35", t0, dur, seed=3535, count=22, x_min=360, x_max=720, y_min=360, y_max=gy - 40, palette=("#fffbeb", "#ffe5a3", "#fde68a")
    )
    step, reps = capped_cycle(dur, 2.20)

    # Radial stone voussoirs marching smoothly around both sides of the pointed portal arch
    def _cubic_pt(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], u: float) -> tuple[float, float]:
        mu = 1.0 - u
        return (
            mu**3 * p0[0] + 3 * mu**2 * u * p1[0] + 3 * mu * u**2 * p2[0] + u**3 * p3[0],
            mu**3 * p0[1] + 3 * mu**2 * u * p1[1] + 3 * mu * u**2 * p2[1] + u**3 * p3[1],
        )

    def _cubic_tan(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], u: float) -> tuple[float, float]:
        mu = 1.0 - u
        tx = 3 * mu**2 * (p1[0] - p0[0]) + 6 * mu * u * (p2[0] - p1[0]) + 3 * u**2 * (p3[0] - p2[0])
        ty = 3 * mu**2 * (p1[1] - p0[1]) + 6 * mu * u * (p2[1] - p1[1]) + 3 * u**2 * (p3[1] - p2[1])
        mag = math.hypot(tx, ty) or 1.0
        return (tx / mag, ty / mag)

    voussoir_parts: list[str] = []
    for side_idx, (p0, p1, p2, p3, nsign) in enumerate((
        ((345.0, 555.0), (345.0, 385.0), (435.0, 305.0), (540.0, 270.0), 1.0),
        ((735.0, 555.0), (735.0, 385.0), (645.0, 305.0), (540.0, 270.0), -1.0),
    )):
        segs = 8
        for k in range(segs):
            u0 = k / segs
            u1 = (k + 1) / segs
            a = _cubic_pt(p0, p1, p2, p3, u0)
            b = _cubic_pt(p0, p1, p2, p3, u1)
            ta = _cubic_tan(p0, p1, p2, p3, u0)
            tb = _cubic_tan(p0, p1, p2, p3, u1)
            # Outward normal
            na = (nsign * ta[1], -nsign * ta[0])
            nb = (nsign * tb[1], -nsign * tb[0])
            depth = 42.0
            ao = (a[0] + na[0] * depth, a[1] + na[1] * depth)
            bo = (b[0] + nb[0] * depth, b[1] + nb[1] * depth)
            shade = "#121e33" if k % 2 == 0 else "#0d1728"
            voussoir_parts.append(
                f'<polygon points="{a[0]:.1f},{a[1]:.1f} {ao[0]:.1f},{ao[1]:.1f} {bo[0]:.1f},{bo[1]:.1f} {b[0]:.1f},{b[1]:.1f}" '
                f'fill="{shade}" stroke="#f4c465" stroke-width="1.2" opacity="0.92"/>'
                f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ffe5a3" stroke-width="1.7" opacity="0.72"/>'
            )

    # Subtle coursed ashlar lines across the framing stone wall surround
    wall_courses: list[str] = []
    for row_i, ry in enumerate(range(120, 1020, 62)):
        wall_courses.append(
            f'<line x1="0" y1="{ry}" x2="310" y2="{ry}" stroke="#1e2f4b" stroke-width="1.0" opacity="0.42"/>'
            f'<line x1="770" y1="{ry}" x2="1080" y2="{ry}" stroke="#1e2f4b" stroke-width="1.0" opacity="0.42"/>'
        )
        off = 44 if row_i % 2 == 0 else 0
        for jx in range(off, 300, 96):
            wall_courses.append(
                f'<line x1="{jx}" y1="{ry}" x2="{jx}" y2="{ry + 62}" stroke="#1e2f4b" stroke-width="1.0" opacity="0.34"/>'
            )
        for jx in range(780 + off, 1080, 96):
            wall_courses.append(
                f'<line x1="{jx}" y1="{ry}" x2="{jx}" y2="{ry + 62}" stroke="#1e2f4b" stroke-width="1.0" opacity="0.34"/>'
            )

    def _mashrabiya_panel_svg(x: int, y: int, w: int, h: int, rows: int) -> str:
        """Recessed geometric diamond mashrabiya lattice with backlit golden interior glimpse."""
        rh = h / rows
        cells = []
        for r in range(rows):
            cy = y + r * rh + rh * 0.5
            mid_x = x + w * 0.5
            cells.append(
                f'<polygon points="{mid_x:.1f},{y + r * rh + 3:.1f} {x + w - 4:.1f},{cy:.1f} {mid_x:.1f},{y + (r + 1) * rh - 3:.1f} {x + 4:.1f},{cy:.1f}" '
                f'fill="none" stroke="#f4c465" stroke-width="1.0" opacity="0.68"/>'
                f'<circle cx="{mid_x:.1f}" cy="{cy:.1f}" r="2.2" fill="#ffe5a3" opacity="0.72"/>'
            )
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#ffe5a3" opacity="0.16"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="none" stroke="#ffe5a3" stroke-width="1.4" opacity="0.74"/>'
            + "".join(cells)
        )

    def _door_leaf_svg(side: str) -> str:
        is_left = side == "l"
        # Hinge edge is outer edge (345 left, 735 right); inner edge recedes slightly upward/downward for hinged depth
        if is_left:
            leaf_pts = "345,1030 442,994 442,482 345,445"
            edge_pts = "442,994 452,990 452,486 442,482"
            px = 366
            hinge_x, hinge_dir = 345, 1
            knocker_x = 422
            stud_xs = (356, 434)
        else:
            leaf_pts = "735,1030 638,994 638,482 735,445"
            edge_pts = "638,994 628,990 628,486 638,482"
            px = 660
            hinge_x, hinge_dir = 735, -1
            knocker_x = 658
            stud_xs = (646, 724)
        hinges = "".join(
            f'<rect x="{hinge_x if is_left else hinge_x - 32}" y="{hy}" width="32" height="9" rx="2" fill="#070d18" stroke="#f4c465" stroke-width="1.0"/>'
            f'<circle cx="{hinge_x + hinge_dir * 27}" cy="{hy + 4.5}" r="2.6" fill="#ffe5a3"/>'
            for hy in (512, 728, 944)
        )
        studs = "".join(
            f'<circle cx="{sx}" cy="{sy}" r="1.8" fill="#ffe5a3" opacity="0.72"/>'
            for sx in stud_xs
            for sy in (545, 615, 685, 765, 845, 925)
        )
        return f"""
            <g id="sh-b35-door-{side}">
              <!-- Hinged perspective door bevel thickness catching inner golden light -->
              <polygon points="{edge_pts}" fill="#261c12" stroke="#ffe5a3" stroke-width="1.2" opacity="0.88"/>
              <!-- Solid carved cedar door leaf -->
              <polygon points="{leaf_pts}" fill="#0c1626" stroke="#f4c465" stroke-width="2.0" opacity="0.96"/>
              <!-- Recessed top & bottom carved mashrabiya latticework panels -->
              {_mashrabiya_panel_svg(px, 534, 54, 152, 4)}
              {_mashrabiya_panel_svg(px, 762, 54, 178, 5)}
              <!-- Forged iron strap hinges & brass studs -->
              {hinges}
              {studs}
              <!-- Ornate brass ring knocker on scalloped rosette plate -->
              <circle cx="{knocker_x}" cy="726" r="10" fill="#182742" stroke="#ffe5a3" stroke-width="1.3"/>
              <circle cx="{knocker_x}" cy="738" r="8.5" fill="none" stroke="#ffe5a3" stroke-width="2.4"/>
            </g>"""

    markup = f"""
          <!-- Beat 35: Open Gates of Mercy — beveled voussoir portal, carved mashrabiya double doors, flank lanterns & golden floor spill -->
          <g id="sh-beat-35" opacity="0">
            <!-- Soft overhead feathered atmospheric wash starting cleanly at y=0 -->
            <polygon points="340,0 740,0 920,1094 160,1094" fill="url(#sh-ray-soft-gold)" opacity="0.28"/>
            <!-- Luminous sanctuary interior behind open gates -->
            <polygon id="sh-b35-flood" points="465,280 615,280 910,1094 170,1094" fill="url(#sh-beam-grad)" opacity="0.78" filter="url(#sh-bokeh-blur)"/>
            <!-- Stone wall surround with staggered coursed ashlar -->
            <path d="M0 1094 L0 0 L1080 0 L1080 1094 L735 1094 L735 555 C735 385 645 305 540 270 C435 305 345 385 345 555 L345 1094 Z"
                  fill="#060c18" opacity="0.93"/>
            {"".join(wall_courses)}
            <!-- Flank carved pilasters grounding portal arch to terrace floor -->
            <g id="sh-b35-pilasters">
              <ellipse cx="322" cy="1064" rx="52" ry="11" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <rect x="292" y="545" width="53" height="487" fill="#0d1728" stroke="#f4c465" stroke-width="1.4"/>
              <rect x="282" y="1024" width="70" height="40" rx="2" fill="#111d33" stroke="#f4c465" stroke-width="1.3"/>
              <rect x="284" y="528" width="66" height="22" rx="2" fill="#16243d" stroke="#ffe5a3" stroke-width="1.3"/>
              <ellipse cx="758" cy="1064" rx="52" ry="11" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <rect x="735" y="545" width="53" height="487" fill="#0d1728" stroke="#f4c465" stroke-width="1.4"/>
              <rect x="728" y="1024" width="70" height="40" rx="2" fill="#111d33" stroke="#f4c465" stroke-width="1.3"/>
              <rect x="730" y="528" width="66" height="22" rx="2" fill="#16243d" stroke="#ffe5a3" stroke-width="1.3"/>
            </g>
            <!-- Radial stone voussoirs framing the pointed arch -->
            {"".join(voussoir_parts)}
            <!-- Proud carved keystone crowning apex (540, 270) -->
            <polygon points="518,274 510,214 570,214 562,274" fill="#182742" stroke="#ffe5a3" stroke-width="2.0"/>
            <polygon points="540,228 552,246 540,262 528,246" fill="none" stroke="#f4c465" stroke-width="1.4"/>
            <circle cx="540" cy="246" r="3.6" fill="#fffbeb"/>
            <!-- Carved ajar mashrabiya double door leaves -->
            {_door_leaf_svg("l")}
            {_door_leaf_svg("r")}
            <!-- Inner brass portal trim molding catching radiant threshold backlight -->
            <path d="M345 1032 L345 555 C345 385 435 305 540 270 C645 305 735 385 735 555 L735 1032"
                  fill="none" stroke="#ffe5a3" stroke-width="2.8" opacity="0.82"/>
            <!-- Flank wrought-iron brackets & swinging brass wall lanterns -->
            <path d="M292 548 L228 548 Q228 564 244 564 L292 580" fill="none" stroke="#f4c465" stroke-width="2.4" stroke-linecap="round"/>
            <path d="M788 548 L852 548 Q852 564 836 564 L788 580" fill="none" stroke="#f4c465" stroke-width="2.4" stroke-linecap="round"/>
            {_hanging_lantern_svg("sh-b35-lan-l", 238, 548, 48, 0.78)}
            {_hanging_lantern_svg("sh-b35-lan-r", 842, 548, 48, 0.78)}
            <!-- Stepped dressed-stone threshold stairs with lit top treads & contact AO -->
            <rect x="336" y="1024" width="408" height="18" fill="#182740" stroke="#ffe5a3" stroke-width="1.4"/>
            <rect x="314" y="1042" width="452" height="20" fill="#111d33" stroke="#f4c465" stroke-width="1.2"/>
            <rect x="284" y="1062" width="512" height="26" fill="#0b1424" stroke="#f4c465" stroke-width="1.1"/>
            <!-- Golden volumetric floor light spilling outward across the stairs -->
            <polygon id="sh-b35-floor-spill" points="442,1024 638,1024 855,1094 225,1094" fill="url(#sh-reflection-fade)" opacity="0.72"/>
            <ellipse id="sh-b35-thresh-ao" cx="540" cy="1052" rx="185" ry="12" fill="url(#sh-gold-aura)" opacity="0.56"/>
            {motes_svg}
{build_articulated_figure("sh-b35", 540, gy - 12, pose="standing", show_arms=True, scale=1.46, rim_color="#fff3c4")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b35-flood", {{ scaleX: 0.88, opacity: 0.56, transformOrigin: "50% 0%" }}, {{ scaleX: 1.14, opacity: 0.90, transformOrigin: "50% 0%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b35-floor-spill", {{ scaleX: 0.90, opacity: 0.48, transformOrigin: "50% 0%" }}, {{ scaleX: 1.12, opacity: 0.82, transformOrigin: "50% 0%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b35-thresh-ao", t0, dur, period_s=2.20, shift_x=2.0, min_opacity=0.38, max_opacity=0.70, skew_deg=1.0),
        f'      tl.fromTo("#sh-b35-door-l", {{ scaleX: 1.0, transformOrigin: "0% 50%" }}, {{ scaleX: 0.84, transformOrigin: "0% 50%", duration: {min(2.4, dur):.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b35-door-r", {{ scaleX: 1.0, transformOrigin: "100% 50%" }}, {{ scaleX: 0.84, transformOrigin: "100% 50%", duration: {min(2.4, dur):.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        build_pendulum_lantern_tweens("sh-b35-lan-l", t0, dur, amplitude=2.8, phase_offset=0.0),
        build_pendulum_lantern_tweens("sh-b35-lan-r", t0, dur, amplitude=2.8, phase_offset=0.35),
        build_standing_gesture_tweens("sh-b35", t0, dur, gesture="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_36_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 36 (quiet_library): Arched scholarly library alcove with book spines, brass oil lamp & seeker."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b36", t0, dur, seed=3636, count=14, x_min=360, x_max=720, y_min=520, y_max=920
    )
    books_parts: list[str] = []
    rng = random.Random(3601)
    for lx in (155, 725):
        for ly in (665, 755, 845, 935):
            books_parts.append(
                f'<rect x="{lx}" y="{ly}" width="200" height="8" rx="2" fill="#132238" stroke="#f4c465" stroke-width="1.0" opacity="0.78"/>'
            )
            bx = lx + 10
            while bx < lx + 185:
                bw = rng.randint(10, 17)
                bh = rng.randint(36, 56)
                books_parts.append(
                    f'<rect x="{bx}" y="{ly - bh}" width="{bw}" height="{bh}" rx="1.5" fill="#0d192c" stroke="#f4c465" stroke-width="0.8" opacity="0.75"/>'
                )
                bx += bw + 4

    fl_step, fl_reps = capped_cycle(dur, 0.65)
    h_step, h_reps = capped_cycle(dur, 1.55)
    markup = f"""
          <!-- Beat 36: Scholarly Sanctuary — arched bookcases, carved reading table, oil lamp & seated seeker -->
          <g id="sh-beat-36" opacity="0">
            {build_islamic_arch_svg(540, gy, 385, 720, stroke="#f4c465", fill="none", stroke_width=1.6, opacity=0.42)}
            <circle id="sh-b36-lamp-halo" cx="585" cy="835" r="205" fill="url(#sh-gold-aura)" opacity="0.68"/>
            {"".join(books_parts)}
            <!-- Carved reading table, open manuscript scroll & brass oil lamp -->
            <rect x="520" y="902" width="135" height="162" rx="4" fill="#091222" stroke="#f4c465" stroke-width="1.3"/>
            <path d="M535 900 Q555 886 575 896 Q595 886 615 900" fill="#fffbeb" stroke="#f4c465" stroke-width="1.4" opacity="0.90"/>
            <path d="M625 902 L645 902 L640 874 L630 874 Z" fill="#f4c465"/>
            <path id="sh-b36-flame" d="M635 846 Q646 862 635 874 Q624 862 635 846 Z" fill="#fffbeb"/>
            {motes_svg}
{build_articulated_figure("sh-b36", 435, gy, pose="kneeling", show_arms=True, scale=1.48, rim_color="#ffe5a3", facing="right")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b36-lamp-halo", {{ scale: 0.90, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.82, transformOrigin: "50% 50%", duration: {h_step:.2f}, repeat: {h_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b36-flame", {{ scaleY: 0.85, rotation: -4, transformOrigin: "50% 100%" }}, {{ scaleY: 1.18, rotation: 4, transformOrigin: "50% 100%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_kneeling_devotion_tweens("sh-b36", t0, dur, sway="recite", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_37_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 37 (bridge_crossing): Twin chasm cliffs joined by masonry arch bridge over swirling canyon mist."""
    gy = STAGE_GROUND_Y
    m_step, m_reps = capped_cycle(dur, 2.50)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b37", t0, dur, seed=3737, count=14, x_min=180, x_max=900, y_min=520, y_max=920
    )
    markup = f"""
          <!-- Beat 37: Bridge Across the Canyon — chasm cliffs, carved voussoir bridge, mist & lantern walker -->
          <g id="sh-beat-37" opacity="0" data-pace="{pace}">
            <circle cx="880" cy="760" r="275" fill="url(#sh-gold-aura)" opacity="0.64"/>
            {build_islamic_arch_svg(880, 940, 48, 175, stroke="#ffe5a3", fill="#0d182b", stroke_width=1.8, opacity=0.90)}
            {build_layered_mountain_ridge_svg(gy=945, peaks=[(160, 825), (890, 795)], fill_far="#050a14", fill_mid="#08101d", rim_color="#334155", ridge_light="#64748b")}
            {build_carved_arch_bridge_svg(deck_y=942, arch_crown_y=990, river_y=1048, rim_color="#f4c465", water_color="#99f6e4")}
            <ellipse id="sh-b37-mist" cx="530" cy="1055" rx="340" ry="56" fill="#94a3b8" opacity="0.18" filter="url(#sh-canopy-blur)"/>
            <ellipse id="sh-b37-mist2" cx="530" cy="1025" rx="220" ry="34" fill="#ffe5a3" opacity="0.10" filter="url(#sh-bokeh-blur)"/>
            {motes_svg}
            <g id="sh-b37-walker-wrap">
{build_articulated_figure("sh-b37", 345, 942, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        build_walking_kinematics_tweens("sh-b37", t0, dur, pace=pace, wrap_id="sh-b37-walker-wrap", start_x=-20, end_x=315, carry_lantern=True),
        f'      tl.fromTo("#sh-b37-mist", {{ x: -28 }}, {{ x: 28, duration: {m_step:.2f}, repeat: {m_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b37-mist2", {{ x: 22 }}, {{ x: -22, duration: {m_step:.2f}, repeat: {m_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        motes_tw,
    ])
    return markup, tweens
