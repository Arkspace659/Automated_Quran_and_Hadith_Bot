"""Ten richly detailed, physics-driven Heart States, Sunnah & Hereafter scenes (Beats 73-82).

- Beat 73 (tawbah_rain_window): Stone sanctuary arch opening onto rain streaks & warm hopeful golden dawn
- Beat 74 (sadaqah_well): Marble roadside fountain basin with expanding ripples & full-stride lantern walker
- Beat 75 (dhikr_dawn_birds): Soft Fajr turquoise-gold sky with 9 soaring dawn birds & heartfelt worshipper
- Beat 76 (orphan_shelter): Arched courtyard with swaying twin lanterns & guardian beside smaller child figure
- Beat 77 (humble_prostration): Fluted mosque nave columns bathed in diagonal Fajr sunbeam over bowed worshipper
- Beat 78 (forgiving_bridge): Twin stone chasm cliffs joined by golden arch as TWO full-gait walkers converge
- Beat 79 (hourglass_dunya): Celestial brass hourglass with draining top sand, falling stream & rising bottom sand cone
- Beat 80 (book_of_deeds): Luminous open scroll with rising barakah motes beneath starry dome & reciting devotee
- Beat 81 (kawthar_basin): Pearl-marble celestial pool rimmed by twinkling star chalices & expanding golden ripples
- Beat 82 (salam_meadow): Peaceful emerald Jannah meadow beneath swaying twin lanterns & full biomechanical walker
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
    build_rain_sheet_tweens,
    build_ripple_rings_tweens,
    build_shadow_pulse_tweens,
    build_spray_burst_tweens,
    build_standing_gesture_tweens,
    build_walking_kinematics_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_arcade_courtyard_svg,
    build_carved_arch_bridge_svg,
    build_carved_rahl_mushaf_svg,
    build_flapping_birds_svg_and_tweens,
    build_marble_fountain_svg,
    build_perspective_colonnade_svg,
    build_sculpted_tree_svg,
    build_stone_well_pavilion_svg,
)


def _cubic_pt_and_outward_normal(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float, float, float]:
    """Return ``(x, y, nx, ny)`` with outward normal pointing away from arch interior."""
    u = 1.0 - t
    x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
    dx = 3 * u**2 * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
    dy = 3 * u**2 * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
    mag = max(1e-6, math.hypot(dx, dy))
    # Tangent runs clockwise (up-left -> crown -> down-right), so outward normal is (dy, -dx).
    return x, y, dy / mag, -dx / mag


def _build_arch_voussoirs_svg() -> str:
    """Carved stone voussoir blocks, raised crown keystone, and ashlar jamb courses for Beat 73."""
    left_seg = ((335.0, 585.0), (335.0, 430.0), (425.0, 360.0), (540.0, 360.0))
    right_seg = ((540.0, 360.0), (655.0, 360.0), (745.0, 430.0), (745.0, 585.0))
    samples: list[tuple[float, float, float, float]] = []
    half_n = 7
    for k in range(half_n):
        samples.append(_cubic_pt_and_outward_normal(*left_seg, k / half_n))
    for k in range(half_n + 1):
        samples.append(_cubic_pt_and_outward_normal(*right_seg, k / half_n))

    parts: list[str] = ["<g>"]
    # Left & right vertical ashlar jamb stone blocks flanking the window opening down to sill y=880
    jamb_rows = [(585, 642), (642, 700), (700, 758), (758, 818), (818, 880)]
    for idx, (y0, y1) in enumerate(jamb_rows):
        shade_l = "#101c31" if idx % 2 == 0 else "#15233c"
        shade_r = "#14243e" if idx % 2 == 0 else "#192c4a"
        w_l = 36 if idx % 2 == 0 else 44
        w_r = 44 if idx % 2 == 0 else 36
        # Left jamb inner face catches subtle warm dawn bounce along right edge (x=335)
        parts.append(
            f'<rect x="{335 - w_l}" y="{y0 + 1}" width="{w_l}" height="{y1 - y0 - 2}" '
            f'fill="{shade_l}" stroke="#273a5a" stroke-width="1.0"/>'
            f'<line x1="335" y1="{y0 + 2}" x2="335" y2="{y1 - 2}" stroke="#ffe5a3" stroke-width="1.8" opacity="0.64"/>'
        )
        # Right jamb inner face catches dawn light along left edge (x=745)
        parts.append(
            f'<rect x="745" y="{y0 + 1}" width="{w_r}" height="{y1 - y0 - 2}" '
            f'fill="{shade_r}" stroke="#273a5a" stroke-width="1.0"/>'
            f'<line x1="745" y1="{y0 + 2}" x2="745" y2="{y1 - 2}" stroke="#ffe5a3" stroke-width="1.8" opacity="0.64"/>'
        )

    # Radial voussoir blocks around the arch curve (indices 6 & 7 straddle crown keystone)
    n_blocks = len(samples) - 1
    for i in range(n_blocks):
        x0, y0, nx0, ny0 = samples[i]
        x1, y1, nx1, ny1 = samples[i + 1]
        is_keystone = i in (n_blocks // 2 - 1, n_blocks // 2)
        depth = 42.0 if is_keystone else (34.0 if i % 2 == 0 else 28.0)
        ox0, oy0 = x0 + nx0 * depth, y0 + ny0 * depth
        ox1, oy1 = x1 + nx1 * depth, y1 + ny1 * depth
        fill = "#1e2e49" if is_keystone else ("#122038" if i % 2 == 0 else "#182844")
        stroke = "#ffe5a3" if is_keystone else "#f4c465"
        st_op = "0.78" if is_keystone else "0.42"
        parts.append(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {ox1:.1f},{oy1:.1f} {ox0:.1f},{oy0:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.1" stroke-opacity="{st_op}"/>'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#ffe5a3" stroke-width="2.0" opacity="0.72"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def build_beat_73_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 73 (tawbah_rain_window): Carved arched sanctuary window opening onto rain & clearing golden dawn."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.25)
    drop_step, drop_reps = capped_cycle(dur, 1.35)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b73", t0, dur, seed=7373, count=14, x_min=350, x_max=730, y_min=420, y_max=980
    )

    # Seeded 2-plane diagonal rain outside the arched window (even=far slower/dimmer, odd=near faster/brighter)
    rng = random.Random(7301)
    rain_count = 24
    rain_lines: list[str] = []
    for i in range(rain_count):
        is_near = (i % 2) == 1
        rx = rng.randint(330, 785)
        ry = rng.randint(340, 820)
        length = rng.randint(38, 54) if is_near else rng.randint(22, 34)
        dx = -length * 0.22
        dy = length
        stroke = "#fff3c4" if is_near and i % 3 == 0 else ("#e2e8f0" if is_near else "#99f6e4")
        sw = 1.5 if is_near else 1.0
        op = 0.66 if is_near else 0.36
        rain_lines.append(
            f'<line id="sh-b73-rain-{i}" x1="{rx}" y1="{ry}" x2="{rx + dx:.1f}" y2="{ry + dy:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
        )
    rain_tw = build_rain_sheet_tweens(
        "sh-b73", t0, dur, count=rain_count, fall_y=120.0, slant_x=-26.0, period_s=0.95
    )

    # Raindrop glints on the deep stone window sill ledge (y=886..896)
    drop_xs = (372, 448, 526, 614, 692)
    drops_svg = "".join(
        f'<ellipse id="sh-b73-drop-{i}" cx="{dx}" cy="{889 + (i % 2) * 5}" rx="{5.5 + (i % 2) * 2.0:.1f}" ry="1.8" '
        f'fill="#fff3c4" opacity="0.58"/>'
        for i, dx in enumerate(drop_xs)
    )
    drops_tw = [
        f'      tl.fromTo("#sh-b73-drop-{i}", {{ opacity: 0.22 }}, {{ opacity: 0.88, duration: {drop_step:.2f}, repeat: {drop_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.19:.2f});'
        for i in range(len(drop_xs))
    ]

    arch_opening_d = "M335 880 L335 585 C335 430 425 360 540 360 C655 360 745 430 745 585 L745 880 Z"
    markup = f"""
          <!-- Beat 73: Window of Repentance (Tawbah) — carved stone arch, exterior 2-plane rain & clearing golden dawn -->
          <g id="sh-beat-73" opacity="0">
            <defs>
              <clipPath id="sh-b73-arch-clip">
                <path d="{arch_opening_d}"/>
              </clipPath>
            </defs>
            <ellipse id="sh-b73-glow" cx="540" cy="610" rx="305" ry="275" fill="url(#sh-gold-aura)" opacity="0.66"/>
            <!-- Exterior horizon haze, clearing dawn sky & 2-plane diagonal rain clipped strictly inside arch opening -->
            <g clip-path="url(#sh-b73-arch-clip)">
              <rect x="330" y="355" width="420" height="530" fill="url(#sh-ray-soft-gold)" opacity="0.34"/>
              <ellipse cx="540" cy="840" rx="220" ry="110" fill="url(#sh-gold-aura)" opacity="0.52"/>
              <path d="M330 880 L330 822 Q435 796 540 818 T750 806 L750 880 Z" fill="#0d1829" opacity="0.74"/>
              {"".join(rain_lines)}
              <!-- Subtle wooden mullion & transom silhouette inside window frame (in front of exterior rain) -->
              <rect x="535.5" y="362" width="9" height="518" fill="#060b14" opacity="0.90"/>
              <line x1="544.5" y1="364" x2="544.5" y2="880" stroke="#ffe5a3" stroke-width="1.0" opacity="0.46"/>
              <rect x="335" y="608" width="410" height="8" fill="#060b14" opacity="0.88"/>
              <line x1="335" y1="616" x2="745" y2="616" stroke="#ffe5a3" stroke-width="0.9" opacity="0.42"/>
              <path d="M438 608 L438 410 M642 608 L642 410" fill="none" stroke="#060b14" stroke-width="5.5" opacity="0.82"/>
              <path d="M362 560 Q450 475 540 475 Q630 475 718 560" fill="none" stroke="#060b14" stroke-width="5.0" opacity="0.78"/>
              <path d="M362 562 Q450 477 540 477 Q630 477 718 562" fill="none" stroke="#ffe5a3" stroke-width="0.9" opacity="0.30"/>
            </g>
            <!-- Interior sanctuary masonry wall framing the window opening down to sill y=880 -->
            <path d="M0 1094 L0 260 L1080 260 L1080 1094 L745 1094 L745 880 L745 585 C745 430 655 360 540 360 C425 360 335 430 335 585 L335 880 L335 1094 Z" fill="#070d19" stroke="#f4c465" stroke-width="2.0"/>
            <rect x="0" y="880" width="1080" height="214" fill="#060b15"/>
            <line x1="0" y1="960" x2="1080" y2="960" stroke="#f4c465" stroke-width="1.0" opacity="0.28"/>
            <line x1="185" y1="960" x2="115" y2="1094" stroke="#f4c465" stroke-width="0.8" opacity="0.18"/>
            <line x1="895" y1="960" x2="965" y2="1094" stroke="#f4c465" stroke-width="0.8" opacity="0.18"/>
            {_build_arch_voussoirs_svg()}
            {build_islamic_arch_svg(540, 880, 205, 520, stroke="#ffe5a3", fill="none", stroke_width=2.0, opacity=0.68)}
            <!-- Deep carved stone window sill with beveled top surface & raindrop glints -->
            <polygon points="316,880 764,880 788,904 292,904" fill="#17263f" stroke="#ffe5a3" stroke-width="1.3"/>
            <rect x="292" y="904" width="496" height="20" rx="2" fill="#0f1b2e" stroke="#f4c465" stroke-width="1.1"/>
            <rect x="304" y="924" width="472" height="10" fill="#03060d" opacity="0.72"/>
            {drops_svg}
            <!-- Smooth #sh-ray-soft-gold dawn floor wedge framed by stone jambs (zero feGaussianBlur) -->
            <polygon id="sh-b73-ray" points="328,890 752,890 885,1094 195,1094" fill="url(#sh-ray-soft-gold)" opacity="0.46"/>
            <polygon points="385,540 695,540 805,1094 275,1094" fill="url(#sh-ray-soft-gold)" opacity="0.18"/>
            {motes_svg}
            <!-- Witness cast shadow forward-left away from dawn arch + contact AO ellipse -->
            <polygon id="sh-b73-cast-shadow" points="396,1054 474,1054 344,1094 218,1094" fill="#02050c" opacity="0.54"/>
            <ellipse cx="435" cy="{gy - 6}" rx="64" ry="13" fill="url(#sh-shadow-ao)" opacity="0.80"/>
{build_articulated_figure("sh-b73", 435, gy - 8, pose="kneeling", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b73-glow", {{ opacity: 0.44 }}, {{ opacity: 0.84, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b73-ray", {{ opacity: 0.30 }}, {{ opacity: 0.60, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b73-cast-shadow", t0, dur, period_s=4.50, shift_x=2.5, min_opacity=0.40, max_opacity=0.62, skew_deg=1.5),
        rain_tw,
        *drops_tw,
        build_kneeling_devotion_tweens("sh-b73", t0, dur, sway="dua"),
        motes_tw,
    ])


def build_beat_74_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 74 (sadaqah_well): Coursed stone roadside well pavilion with ripples & lantern walker."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 1.95)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b74", t0, dur, seed=7474, count=12, x_min=520, x_max=840, y_min=620, y_max=920, palette=("#ccfbf1", "#ffe5a3")
    )
    markup = f"""
          <!-- Beat 74: Ongoing Charity Fountain (Sadaqah Jariyah) — coursed stone well pavilion & lantern walker -->
          <g id="sh-beat-74" opacity="0" data-pace="{pace}">
            <ellipse cx="640" cy="830" rx="255" ry="175" fill="url(#sh-dome-glow)" opacity="0.56"/>
            <path d="M0 1094 L0 950 L1080 950 L1080 1094 Z" fill="#07101c" stroke="#99f6e4" stroke-width="1.2"/>
            {build_stone_well_pavilion_svg(705, gy - 8, prefix="sh-b74", rim_color="#99f6e4", water_color="#ccfbf1", ripple_count=2)}
            {motes_svg}
            <g id="sh-b74-walk-wrap">
{build_articulated_figure("sh-b74", 315, gy - 8, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b74-bucket", {{ y: 10 }}, {{ y: -10, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_ripple_rings_tweens("sh-b74", t0, dur, count=2, ideal_step=1.95, max_scale=1.55),
        build_walking_kinematics_tweens("sh-b74", t0, dur, pace=pace, wrap_id="sh-b74-walk-wrap", start_x=-24, end_x=185, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens


def build_beat_75_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 75 (dhikr_dawn_birds): Layered Fajr ridges, glowing rising sun & depth-scaled flapping dawn flock."""
    gy = STAGE_GROUND_Y
    r_step, r_reps = capped_cycle(dur, 2.30)
    # Depth-scaled flock: distant smaller/faster wingbeat -> mid -> near larger/slower wingbeat
    bird_specs = [
        # Distant horizon birds (small scale, fast wingbeat)
        (295, 565, 0.56, 46, -22, 0.18),
        (548, 535, 0.62, 52, -26, 0.20),
        (745, 578, 0.58, 48, -24, 0.19),
        # Mid-sky birds (medium scale, medium wingbeat)
        (205, 455, 0.86, 72, -36, 0.28),
        (465, 430, 0.94, 78, -40, 0.30),
        (690, 468, 0.90, 74, -38, 0.29),
        # Near foreground birds (large scale, slower graceful wingbeat)
        (315, 365, 1.24, 98, -50, 0.40),
        (595, 345, 1.36, 112, -58, 0.44),
        (825, 392, 1.20, 94, -48, 0.42),
    ]
    birds_svg, birds_tw = build_flapping_birds_svg_and_tweens(
        "sh-b75", t0, dur, specs=bird_specs, wing_color="#ffe5a3", opacity=0.92
    )
    # Fanning #sh-ray-soft-gold dawn rays radiating UP from horizon sun disc (540, 885) via rotate(180 + ang)
    ray_angles = (-62, -44, -26, -8, 10, 28, 46, 64)
    ray_wedges = "".join(
        f'<g transform="translate(540, 885) rotate({180 + ang})">'
        f'<polygon points="-14,0 14,0 {58 + (i % 2) * 18},640 {-58 - (i % 2) * 18},640" '
        f'fill="url(#sh-ray-soft-gold)" opacity="{0.30 + (i % 2) * 0.14:.2f}"/>'
        f'</g>'
        for i, ang in enumerate(ray_angles)
    )
    markup = f"""
          <!-- Beat 75: Dawn Chorus of Dhikr — layered Fajr ridges, rising sun rays, mist & depth-scaled bird flock -->
          <g id="sh-beat-75" opacity="0">
            <ellipse cx="540" cy="790" rx="450" ry="260" fill="url(#sh-gold-aura)" opacity="0.58"/>
            <ellipse cx="540" cy="885" rx="310" ry="125" fill="url(#sh-ember-glow)" opacity="0.42"/>
            <!-- Fanning volumetric #sh-ray-soft-gold dawn sunbeams (zero feGaussianBlur) -->
            <g id="sh-b75-rays" opacity="0.62">
              {ray_wedges}
            </g>
            <!-- Glowing rising Fajr horizon sun disc behind ridge saddle -->
            <circle cx="540" cy="885" r="108" fill="url(#sh-gold-aura)" opacity="0.78"/>
            <circle cx="540" cy="885" r="56" fill="#fff3c4" opacity="0.92"/>
            <circle cx="540" cy="885" r="36" fill="#fffbeb" opacity="0.96"/>
            <!-- Distant misty Fajr ridge silhouette (atmospheric fade) -->
            <path d="M0 950 L0 805 L145 768 L285 812 L435 776 L540 832 L675 772 L835 808 L965 762 L1080 796 L1080 950 Z" fill="#0d1e33" opacity="0.64" stroke="#99f6e4" stroke-width="0.9" stroke-opacity="0.34"/>
            <!-- Soft low valley mist band drifting across horizon pass -->
            <g id="sh-b75-mist" opacity="0.32">
              <ellipse cx="540" cy="898" rx="520" ry="42" fill="url(#sh-barzakh-veil)"/>
            </g>
            <!-- Mid backlit ridge silhouette framing the valley sun pass -->
            <path d="M0 965 L0 822 L155 796 L325 846 L468 892 L540 902 L612 890 L768 836 L935 786 L1080 820 L1080 965 Z" fill="#091526" stroke="#ffe5a3" stroke-width="1.3" stroke-opacity="0.54"/>
            {birds_svg}
            <!-- Foreground meadow hill crest -->
            <path d="M0 1094 L0 935 Q540 905 1080 935 L1080 1094 Z" fill="#081220" stroke="#f4c465" stroke-width="1.2"/>
            <!-- Long soft shadow cast behind witness toward foreground + contact AO ellipse -->
            <polygon id="sh-b75-cast-shadow" points="468,1054 522,1054 536,1094 378,1094" fill="#02050c" opacity="0.58"/>
            <ellipse cx="495" cy="{gy - 6}" rx="56" ry="12" fill="url(#sh-shadow-ao)" opacity="0.78"/>
{build_articulated_figure("sh-b75", 495, gy - 8, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b75-rays", {{ opacity: 0.44 }}, {{ opacity: 0.80, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b75-mist", {{ x: -20 }}, {{ x: 20, duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b75-cast-shadow", t0, dur, period_s=4.60, shift_x=2.0, min_opacity=0.46, max_opacity=0.70, skew_deg=1.4),
        birds_tw,
        build_standing_gesture_tweens("sh-b75", t0, dur, gesture="dua"),
    ])


def build_beat_76_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 76 (orphan_shelter): Carved courtyard alcove with timber beam, lanterns, hospitality props & pair."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b76", t0, dur, seed=7676, count=14, x_min=280, x_max=800, y_min=460, y_max=960
    )
    # Short woven mat fringes along left and right edges of floor runner
    mat_fringes = "".join(
        f'<line x1="382" y1="{fy:.1f}" x2="374" y2="{fy:.1f}" stroke="#ffe5a3" stroke-width="1.2" opacity="0.62"/>'
        f'<line x1="658" y1="{fy:.1f}" x2="666" y2="{fy:.1f}" stroke="#ffe5a3" stroke-width="1.2" opacity="0.62"/>'
        for fy in (1048, 1054, 1060, 1066)
    )
    # Subtle coursed ashlar mortar joints on flanking alcove piers
    pier_courses = "".join(
        f'<line x1="250" y1="{py}" x2="274" y2="{py}" stroke="#050b16" stroke-width="1.2" opacity="0.62"/>'
        f'<line x1="806" y1="{py}" x2="830" y2="{py}" stroke="#050b16" stroke-width="1.2" opacity="0.62"/>'
        for py in range(440, 960, 56)
    )
    markup = f"""
          <!-- Beat 76: Shelter of Compassion (Kafil al-Yatim) — carved courtyard alcove, timber beam, lanterns, props & pair -->
          <g id="sh-beat-76" opacity="0">
            <!-- Feathered overhead golden skylight shafts starting cleanly at y=0 (zero blur filter) -->
            <polygon points="355,0 725,0 850,968 230,968" fill="url(#sh-ray-soft-gold)" opacity="0.34"/>
            <polygon points="465,0 615,0 680,1060 400,1060" fill="url(#sh-ray-soft-gold)" opacity="0.28"/>
            <circle cx="540" cy="760" r="290" fill="url(#sh-gold-aura)" opacity="0.58"/>
            {build_arcade_courtyard_svg(gy=gy, arch_count=5, rim_color="#f4c465", teal="#99f6e4", fill="#081221", top_y=640, floor_y=960, marble_floor=True)}
            <!-- Protective courtyard liwan ashlar piers & carved timber lantern beam -->
            <g>
              <rect x="248" y="372" width="26" height="588" fill="#0d182b" stroke="#f4c465" stroke-width="1.4"/>
              <rect x="264" y="374" width="9" height="584" fill="#182b47" opacity="0.72"/>
              <rect x="806" y="372" width="26" height="588" fill="#0d182b" stroke="#f4c465" stroke-width="1.4"/>
              <rect x="807" y="374" width="9" height="584" fill="#182b47" opacity="0.72"/>
              {pier_courses}
              <!-- Stepped pier plinths seated flush on courtyard floor with #sh-shadow-ao -->
              <ellipse cx="261" cy="962" rx="30" ry="6" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <ellipse cx="819" cy="962" rx="30" ry="6" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <rect x="242" y="942" width="38" height="20" rx="2" fill="#14243d" stroke="#ffe5a3" stroke-width="1.2"/>
              <rect x="800" y="942" width="38" height="20" rx="2" fill="#14243d" stroke="#ffe5a3" stroke-width="1.2"/>
              <!-- Carved walnut overhead tie-beam & knee braces anchoring both swinging lanterns -->
              <rect x="240" y="370" width="600" height="16" rx="2" fill="#1c1610" stroke="#f4c465" stroke-width="1.4"/>
              <line x1="244" y1="372.5" x2="836" y2="372.5" stroke="#ffe5a3" stroke-width="1.0" opacity="0.56"/>
              <polygon points="274,424 274,386 314,386 300,398" fill="#17130e" stroke="#f4c465" stroke-width="1.1"/>
              <polygon points="806,424 806,386 766,386 780,398" fill="#17130e" stroke="#f4c465" stroke-width="1.1"/>
              <circle cx="320" cy="383" r="3.4" fill="#ffe5a3"/>
              <circle cx="760" cy="383" r="3.4" fill="#ffe5a3"/>
            </g>
            {build_islamic_arch_svg(540, 960, 290, 600, stroke="#ffe5a3", fill="none", stroke_width=2.2, opacity=0.72)}
            {build_islamic_arch_svg(540, 960, 272, 578, stroke="#99f6e4", fill="none", stroke_width=1.0, opacity=0.32)}
            <!-- Warm floor light spill reflecting overhead arch & lanterns (#sh-reflection-fade) -->
            <ellipse id="sh-b76-spill" cx="540" cy="1032" rx="275" ry="62" fill="url(#sh-reflection-fade)" opacity="0.52"/>
            <!-- Grounded woven hospitality floor mat directly beneath guardian & child -->
            <g>
              <polygon points="396,1040 644,1040 662,1072 378,1072" fill="url(#sh-shadow-ao)" opacity="0.72"/>
              <polygon points="398,1042 642,1042 658,1069 382,1069" fill="#0d3138" stroke="#f4c465" stroke-width="1.35"/>
              <polygon points="410,1046 630,1046 644,1065 396,1065" fill="#12454c" stroke="#ffe5a3" stroke-width="0.9" opacity="0.78"/>
              <polygon points="520,1049 532,1055.5 520,1062 508,1055.5" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.74"/>
              <polygon points="458,1050 468,1055.5 458,1061 448,1055.5" fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.56"/>
              <polygon points="582,1050 592,1055.5 582,1061 572,1055.5" fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.56"/>
              {mat_fringes}
            </g>
            <!-- Grounded carved wooden courtyard bench with draped cushion, bread platter & brass cup -->
            <g>
              <ellipse cx="732" cy="1058" rx="82" ry="9" fill="url(#sh-shadow-ao)" opacity="0.88"/>
              <rect x="666" y="1024" width="12" height="33" rx="1.5" fill="#171e2d" stroke="#f4c465" stroke-width="1.1"/>
              <rect x="786" y="1024" width="12" height="33" rx="1.5" fill="#1c2537" stroke="#f4c465" stroke-width="1.1"/>
              <rect x="656" y="1014" width="152" height="11" rx="2" fill="#231b12" stroke="#ffe5a3" stroke-width="1.3"/>
              <!-- Folded woven teal-gold cushion -->
              <rect x="666" y="1001" width="54" height="13" rx="4" fill="#104952" stroke="#99f6e4" stroke-width="1.0"/>
              <line x1="674" y1="1007.5" x2="712" y2="1007.5" stroke="#ffe5a3" stroke-width="0.9" opacity="0.62"/>
              <!-- Low brass hospitality tray, warm domed bread & small brass cup -->
              <ellipse cx="754" cy="1013.5" rx="30" ry="3.5" fill="#d4a24a" stroke="#fff3c4" stroke-width="1.0"/>
              <path d="M733 1013 Q746 997 759 1013 Z" fill="#b47533" stroke="#ffe5a3" stroke-width="1.0"/>
              <path d="M766 1013 L768 999 L778 999 L780 1013 Z" fill="#d4a24a" stroke="#fffbeb" stroke-width="0.95"/>
              <ellipse cx="773" cy="999" rx="5" ry="1.6" fill="#fff3c4"/>
            </g>
            {_hanging_lantern_svg("sh-b76-lan-l", 320, 380, 210, 0.88)}
            {_hanging_lantern_svg("sh-b76-lan-r", 760, 380, 210, 0.88)}
            {motes_svg}
            <!-- Grounded #sh-shadow-ao contact shadows beneath guardian & child -->
            <ellipse cx="475" cy="{gy - 6}" rx="42" ry="8.5" fill="url(#sh-shadow-ao)" opacity="0.84"/>
            <ellipse cx="575" cy="{gy - 6}" rx="32" ry="7.0" fill="url(#sh-shadow-ao)" opacity="0.82"/>
{build_articulated_figure("sh-b76a", 475, gy - 8, pose="standing", show_arms=True, scale=1.45, rim_color="#ffe5a3", facing="right")}
{build_articulated_figure("sh-b76b", 575, gy - 8, pose="standing", show_arms=True, scale=1.02, rim_color="#99f6e4", facing="left")}
          </g>"""

    return markup, "\n".join([
        build_pendulum_lantern_tweens("sh-b76-lan-l", t0, dur, amplitude=2.5),
        build_pendulum_lantern_tweens("sh-b76-lan-r", t0, dur, amplitude=-2.5, phase_offset=0.14),
        build_shadow_pulse_tweens("sh-b76-spill", t0, dur, period_s=4.20, shift_x=0.0, min_opacity=0.40, max_opacity=0.66, skew_deg=0.0),
        build_standing_gesture_tweens("sh-b76a", t0, dur, gesture="heart", facing="right"),
        build_standing_gesture_tweens("sh-b76b", t0 + 0.14, max(0.35, dur - 0.14), gesture="gaze", facing="left"),
        motes_tw,
    ])


def build_beat_77_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 77 (humble_prostration): Fluted sanctuary hall, woven prayer rug & feathered cool/gold skylight."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.35)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b77", t0, dur, seed=7777, count=16, x_min=340, x_max=740, y_min=260, y_max=990, palette=("#ccfbf1", "#fff3c4", "#ffe5a3")
    )
    # Fine cotton tassel fringes at top and bottom of woven prayer rug
    rug_fringes = "".join(
        f'<line x1="{rx}" y1="1070" x2="{rx}" y2="1077" stroke="#fde68a" stroke-width="1.3" opacity="0.62"/>'
        for rx in range(418, 678, 12)
    )
    markup = f"""
          <!-- Beat 77: Humble Sanctuary Hall (Khushu) — fluted colonnade nave, feathered skylight & woven prayer rug -->
          <g id="sh-beat-77" opacity="0">
            {build_perspective_colonnade_svg(gy=gy, rim_color="#f4c465", accent="#ffe5a3")}
            <!-- Foreground fluted stone sanctuary framing pilasters grounded with #sh-shadow-ao -->
            <g>
              <ellipse cx="86" cy="1070" rx="34" ry="7" fill="url(#sh-shadow-ao)" opacity="0.86"/>
              <ellipse cx="994" cy="1070" rx="34" ry="7" fill="url(#sh-shadow-ao)" opacity="0.86"/>
              <rect x="68" y="180" width="36" height="888" fill="#09111f" stroke="#f4c465" stroke-width="1.3" opacity="0.90"/>
              <line x1="80" y1="190" x2="80" y2="1058" stroke="#99f6e4" stroke-width="0.8" opacity="0.22"/>
              <line x1="92" y1="190" x2="92" y2="1058" stroke="#ffe5a3" stroke-width="0.9" opacity="0.34"/>
              <rect x="976" y="180" width="36" height="888" fill="#09111f" stroke="#f4c465" stroke-width="1.3" opacity="0.90"/>
              <line x1="988" y1="190" x2="988" y2="1058" stroke="#ffe5a3" stroke-width="0.9" opacity="0.34"/>
              <line x1="1000" y1="190" x2="1000" y2="1058" stroke="#99f6e4" stroke-width="0.8" opacity="0.22"/>
              <rect x="60" y="1050" width="52" height="18" rx="2" fill="#13223b" stroke="#f4c465" stroke-width="1.2"/>
              <rect x="968" y="1050" width="52" height="18" rx="2" fill="#13223b" stroke="#f4c465" stroke-width="1.2"/>
            </g>
            <!-- Serene overhead skylight: cool-teal outer veil + warm-gold inner shaft from y=0 (zero blur filter) -->
            <polygon points="365,0 715,0 815,1072 265,1072" fill="url(#sh-ray-soft-teal)" opacity="0.28"/>
            <polygon id="sh-b77-ray" points="440,0 640,0 715,1068 365,1068" fill="url(#sh-ray-soft-gold)" opacity="0.54"/>
            <!-- Subtle marble floor reflection pool mirroring skylight -->
            <ellipse cx="545" cy="1032" rx="225" ry="44" fill="url(#sh-reflection-fade)" opacity="0.44"/>
            <!-- Intricately bordered woven prayer rug (sajjadah) seated flush on marble runway -->
            <g>
              <polygon points="462,1021 628,1021 694,1074 398,1074" fill="url(#sh-shadow-ao)" opacity="0.78"/>
              <polygon points="466,1022 624,1022 686,1070 406,1070" fill="#072b34" stroke="#f4c465" stroke-width="1.7"/>
              <polygon points="480,1027 610,1027 666,1064 426,1064" fill="#0d444d" stroke="#ffe5a3" stroke-width="1.15" opacity="0.92"/>
              <!-- Woven pointed mihrab arch niche motif pointing toward sanctuary horizon -->
              <path d="M498 1061 L516 1038 Q545 1028 574 1038 L592 1061 Z" fill="#072a33" stroke="#ffe5a3" stroke-width="1.2" opacity="0.86"/>
              <circle cx="545" cy="1036" r="2.2" fill="#ffe5a3" opacity="0.84"/>
              <polygon points="460,1034 468,1038 460,1042 452,1038" fill="#f4c465" opacity="0.56"/>
              <polygon points="630,1034 638,1038 630,1042 622,1038" fill="#f4c465" opacity="0.56"/>
              {rug_fringes}
            </g>
            {motes_svg}
            <!-- Grounded #sh-shadow-ao contact shadow pulsed gently beneath bowed worshipper -->
            <ellipse id="sh-b77-rug-shadow" cx="545" cy="{gy - 6}" rx="64" ry="12" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b77", 545, gy - 8, pose="kneeling", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b77-ray", {{ opacity: 0.36 }}, {{ opacity: 0.68, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b77-rug-shadow", t0, dur, period_s=4.70, shift_x=0.0, min_opacity=0.68, max_opacity=0.92, skew_deg=0.0),
        build_kneeling_devotion_tweens("sh-b77", t0, dur, sway="sujood"),
        motes_tw,
    ])


def build_beat_78_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 78 (forgiving_bridge): Carved masonry arch bridge uniting TWO full-gait converging walkers."""
    motes_svg, motes_tw = build_floating_motes(
        "sh-b78", t0, dur, seed=7878, count=14, x_min=240, x_max=840, y_min=520, y_max=900
    )
    markup = f"""
          <!-- Beat 78: Bridge of Reconciliation (Al-Afw) — coursed stone arch bridge & converging companions -->
          <g id="sh-beat-78" opacity="0" data-pace="{pace}">
            <ellipse cx="540" cy="790" rx="295" ry="185" fill="url(#sh-gold-aura)" opacity="0.54"/>
            {build_carved_arch_bridge_svg(deck_y=924, arch_crown_y=978, river_y=1020, rim_color="#f4c465", water_color="#99f6e4")}
            {motes_svg}
            <g id="sh-b78-left-wrap">
{build_articulated_figure("sh-b78a", 345, 924, pose="walking", carry_lantern=True, scale=1.38, rim_color="#ffe5a3", facing="right")}
            </g>
            <g id="sh-b78-right-wrap">
{build_articulated_figure("sh-b78b", 735, 924, pose="walking", scale=1.38, rim_color="#99f6e4", facing="left")}
            </g>
          </g>"""

    tweens = "\n".join([
        build_walking_kinematics_tweens("sh-b78a", t0, dur, pace=pace, wrap_id="sh-b78-left-wrap", start_x=-24, end_x=110, carry_lantern=True, facing="right"),
        build_walking_kinematics_tweens("sh-b78b", t0, dur, pace=pace, wrap_id="sh-b78-right-wrap", start_x=24, end_x=-110, carry_lantern=False, facing="left"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_79_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 79 (hourglass_dunya): Celestial hourglass with glass-clipped draining upper sand & rising lower mound."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 1.35)
    grains = [
        f'<circle id="sh-b79-gr-{i}" cx="{540 + (i % 3 - 1)}" cy="{652 + i * 24}" r="2.2" fill="#fff3c4" opacity="0.86"/>'
        for i in range(5)
    ]
    grains_tw = [
        f'      tl.fromTo("#sh-b79-gr-{i}", {{ y: -10, opacity: 0.35 }}, {{ y: 34, opacity: 0.96, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: false, ease: "none", immediateRender: false }}, {t0 + i * 0.18:.2f});'
        for i in range(5)
    ]
    markup = f"""
          <!-- Beat 79: Hourglass of Time (Al-Asr) — clipped interior bulbs, draining upper level, steady stream & rising cone -->
          <g id="sh-beat-79" opacity="0">
            <defs>
              <clipPath id="sh-b79-top-clip">
                <polygon points="450,474 630,474 547,637 533,637"/>
              </clipPath>
              <clipPath id="sh-b79-bot-clip">
                <polygon points="533,643 547,643 630,806 450,806"/>
              </clipPath>
            </defs>
            <circle cx="540" cy="640" r="255" fill="url(#sh-gold-aura)" opacity="0.50"/>
            <g transform="translate(540, 640)" opacity="0.45">
              <circle cx="0" cy="0" r="215" fill="none" stroke="#f4c465" stroke-width="1.2" stroke-dasharray="8 8"/>
              {build_astrolabe_ticks_svg(0, 0, 215, step_deg=15, color="#ffe5a3", opacity=0.45)}
            </g>
            <!-- Twin brass support columns flanking the glass bulbs -->
            <line x1="436" y1="470" x2="436" y2="810" stroke="#f4c465" stroke-width="3.2" opacity="0.68"/>
            <line x1="644" y1="470" x2="644" y2="810" stroke="#f4c465" stroke-width="3.2" opacity="0.68"/>
            <path d="M445 470 L635 470 L552 640 L635 810 L445 810 L528 640 Z" fill="#0b1424" stroke="#f4c465" stroke-width="2.4" opacity="0.92"/>
            <!-- Subtle glass specular highlight -->
            <path d="M460 482 L526 626 M460 798 L526 654" fill="none" stroke="#e2e8f0" stroke-width="1.4" opacity="0.24" stroke-linecap="round"/>
            <!-- Upper sand draining flush inside tapered top bulb -->
            <g clip-path="url(#sh-b79-top-clip)">
              <path id="sh-b79-top-sand" d="M430 508 Q540 522 650 508 L650 660 L430 660 Z" fill="#ffe5a3" opacity="0.90"/>
            </g>
            <!-- Continuous sand stream + growing conical pile flush inside lower bulb -->
            <g clip-path="url(#sh-b79-bot-clip)">
              <line id="sh-b79-stream" x1="540" y1="640" x2="540" y2="806" stroke="#fff3c4" stroke-width="2.6" stroke-dasharray="10 6" opacity="0.92"/>
              {"".join(grains)}
              <path id="sh-b79-bot-sand" d="M442 806 Q540 698 638 806 L638 910 L442 910 Z" fill="#f4c465" opacity="0.90"/>
            </g>
            <!-- Outer glass rim crisp re-stroke + carved wooden plates -->
            <path d="M445 470 L635 470 L552 640 L635 810 L445 810 L528 640 Z" fill="none" stroke="#f4c465" stroke-width="2.4"/>
            <line x1="425" y1="470" x2="655" y2="470" stroke="#ffe5a3" stroke-width="5"/>
            <line x1="425" y1="810" x2="655" y2="810" stroke="#ffe5a3" stroke-width="5"/>
            <path d="M0 1094 L0 945 Q540 915 1080 945 L1080 1094 Z" fill="#070c17"/>
{build_articulated_figure("sh-b79", 345, gy - 8, pose="standing", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b79-top-sand", {{ y: 0 }}, {{ y: 108, duration: {dur:.2f}, ease: "power1.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b79-bot-sand", {{ y: 78 }}, {{ y: 0, duration: {dur:.2f}, ease: "power1.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b79-stream", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -96, duration: {b_step:.2f}, repeat: {b_reps}, ease: "none", immediateRender: false }}, {t0:.2f});',
        *grains_tw,
        build_standing_gesture_tweens("sh-b79", t0, dur, gesture="gaze"),
    ])


def build_beat_80_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 80 (book_of_deeds): Luminous open celestial scroll beneath starry dome & rising sparks."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b80", t0, dur, seed=8080, count=14, x_min=420, x_max=700, y_min=610, y_max=850
    )
    markup = f"""
          <!-- Beat 80: Illuminated Scroll of Deeds (Kitab Marqum) — carved wooden rahl folio grounded on stone plinth & reciting devotee -->
          <g id="sh-beat-80" opacity="0">
            <circle cx="560" cy="790" r="275" fill="url(#sh-gold-aura)" opacity="0.58"/>
            {build_islamic_arch_svg(540, 950, 260, 580, stroke="#f4c465", fill="#070e1b", stroke_width=1.8, opacity=0.58)}
            <rect x="0" y="950" width="1080" height="144" fill="#070d19" stroke="#f4c465" stroke-width="1.2"/>
            <!-- Grounded carved stepped stone plinth supporting the X-rahl flush on the terrace -->
            <g>
              <ellipse cx="560" cy="{gy - 6}" rx="126" ry="12" fill="url(#sh-shadow-ao)" opacity="0.90"/>
              <rect x="456" y="1042" width="208" height="16" rx="2" fill="#0a1322" stroke="#f4c465" stroke-width="1.3"/>
              <line x1="458" y1="1043.5" x2="662" y2="1043.5" stroke="#ffe5a3" stroke-width="0.9" opacity="0.46"/>
              <rect x="472" y="972" width="176" height="70" fill="#0f1c32" stroke="#f4c465" stroke-width="1.3"/>
              <rect x="492" y="984" width="136" height="46" rx="2" fill="#091220" stroke="#f4c465" stroke-width="0.95" opacity="0.72"/>
              <polygon points="560,994 574,1007 560,1020 546,1007" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.54"/>
              <rect x="606" y="973" width="41" height="68" fill="#182c4a" opacity="0.34"/>
              <rect x="458" y="958" width="204" height="14" rx="2" fill="#15253e" stroke="#ffe5a3" stroke-width="1.4"/>
              <line x1="460" y1="959.5" x2="660" y2="959.5" stroke="#fffbeb" stroke-width="1.0" opacity="0.52"/>
            </g>
            {build_carved_rahl_mushaf_svg(560, 868, rim_color="#ffe5a3")}
            {motes_svg}
{build_articulated_figure("sh-b80", 345, gy - 8, pose="kneeling", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([build_kneeling_devotion_tweens("sh-b80", t0, dur, sway="recite"), motes_tw])


def _build_golden_chalice_svg(chalice_id: str, cx: float, cy: float, *, scale: float = 1.0) -> str:
    """Ornate stemmed golden Kawthar chalice seated on a grounded contact AO shadow."""
    return (
        f'<g transform="translate({cx:.1f}, {cy:.1f}) scale({scale:.2f})">'
        # Contact AO shadow ellipse flush directly beneath the flared pedestal base (local y=16)
        f'<ellipse cx="0" cy="16.5" rx="14.5" ry="3.2" fill="url(#sh-shadow-ao)" opacity="0.86"/>'
        f'<g id="{chalice_id}" opacity="0.92">'
        f'<circle cx="0" cy="-14" r="22" fill="url(#sh-gold-aura)" opacity="0.52"/>'
        # Flared stepped pedestal base
        f'<path d="M-11 16 L11 16 L7 12 L-7 12 Z" fill="#b45309" stroke="#ffe5a3" stroke-width="1.1"/>'
        f'<ellipse cx="0" cy="16" rx="11.5" ry="2.6" fill="#d4a24a" stroke="#fff3c4" stroke-width="0.9"/>'
        # Slender waisted stem with ornamental knop bead
        f'<path d="M-2.2 12 L-1.6 -2 L1.6 -2 L2.2 12 Z" fill="#d4a24a" stroke="#ffe5a3" stroke-width="0.9"/>'
        f'<ellipse cx="0" cy="5" rx="3.8" ry="2.2" fill="#ffe5a3"/>'
        # Sculpted lotus chalice bowl + luminous Kawthar rim
        f'<path d="M-12 -18 C-11 -6 -6 -1 0 -1 C6 -1 11 -6 12 -18 Z" fill="#231908" stroke="#ffe5a3" stroke-width="1.5"/>'
        f'<path d="M-9 -17 C-8 -8 -4 -3 0 -3 C4 -3 8 -8 9 -17 Z" fill="#d4a24a" opacity="0.68"/>'
        f'<ellipse cx="0" cy="-18" rx="12" ry="3.2" fill="#ccfbf1" stroke="#fff3c4" stroke-width="1.1" opacity="0.92"/>'
        # Crisp specular glint + 4-point star twinkle on rim
        f'<path d="M5 -14 Q7 -8 3 -4" fill="none" stroke="#fffbeb" stroke-width="1.4" stroke-linecap="round" opacity="0.90"/>'
        f'<path d="M9 -23 L9 -17 M6 -20 L12 -20" stroke="#fffbeb" stroke-width="1.1" stroke-linecap="round" opacity="0.94"/>'
        f'</g></g>'
    )


def _build_stepped_marble_ledge_svg(
    *,
    outer_x: float,
    inner_x: float,
    base_y: float,
    outer_top_y: float,
    inner_top_y: float,
    side: str,
) -> str:
    """Carved two-tier stepped marble credence ledge / circular tray plinth resting flush on ``base_y``."""
    # outer_x is the edge further from the fountain; inner_x is closer to the fountain
    ox0, ox1 = (outer_x, inner_x) if side == "left" else (inner_x, outer_x)
    mid_x = (outer_x + inner_x) * 0.5
    if side == "left":
        low_l, low_r = ox0, mid_x + 2
        high_l, high_r = mid_x - 2, ox1
    else:
        high_l, high_r = ox0, mid_x + 2
        low_l, low_r = mid_x - 2, ox1
    low_cx = (low_l + low_r) * 0.5
    high_cx = (high_l + high_r) * 0.5
    low_w = low_r - low_l
    high_w = high_r - high_l
    return (
        f'<g>'
        # Floor contact AO shadow ellipse under full stepped marble plinth
        f'<ellipse cx="{mid_x:.1f}" cy="{base_y + 1:.1f}" rx="{(ox1 - ox0) * 0.56:.1f}" ry="9" fill="url(#sh-shadow-ao)" opacity="0.82"/>'
        # Lower outer marble plinth pier + stepped base + carved recessed panel
        f'<rect x="{low_l - 4:.1f}" y="{base_y - 10:.1f}" width="{low_w + 8:.1f}" height="10" rx="2" fill="#0b182c" stroke="#ffe5a3" stroke-width="1.2"/>'
        f'<rect x="{low_l + 4:.1f}" y="{outer_top_y + 8:.1f}" width="{low_w - 8:.1f}" height="{base_y - outer_top_y - 18:.1f}" fill="#102139" stroke="#f4c465" stroke-width="1.15"/>'
        f'<rect x="{low_l + 11:.1f}" y="{outer_top_y + 15:.1f}" width="{low_w - 22:.1f}" height="{max(12.0, base_y - outer_top_y - 32):.1f}" fill="#0a1628" stroke="#99f6e4" stroke-width="0.8" stroke-opacity="0.42"/>'
        f'<path d="M{low_l + 12:.1f} {outer_top_y + 20:.1f} Q{low_cx:.1f} {outer_top_y + 38:.1f} {low_r - 12:.1f} {base_y - 20:.1f}" fill="none" stroke="#e2e8f0" stroke-width="0.85" opacity="0.22"/>'
        # Beveled top marble slab & circular tray rim lip (top surface EXACTLY at outer_top_y)
        f'<rect x="{low_l - 3:.1f}" y="{outer_top_y:.1f}" width="{low_w + 6:.1f}" height="9" rx="2" fill="#172d4c" stroke="#ffe5a3" stroke-width="1.3"/>'
        f'<ellipse cx="{low_cx:.1f}" cy="{outer_top_y:.1f}" rx="{low_w * 0.49:.1f}" ry="4.4" fill="#1f3b5f" stroke="#fff3c4" stroke-width="1.1"/>'
        # Higher inner marble plinth pier + stepped base + carved recessed panel
        f'<rect x="{high_l - 4:.1f}" y="{base_y - 10:.1f}" width="{high_w + 8:.1f}" height="10" rx="2" fill="#0d1b31" stroke="#ffe5a3" stroke-width="1.25"/>'
        f'<rect x="{high_l + 4:.1f}" y="{inner_top_y + 8:.1f}" width="{high_w - 8:.1f}" height="{base_y - inner_top_y - 18:.1f}" fill="#142947" stroke="#ffe5a3" stroke-width="1.2"/>'
        f'<rect x="{high_l + 11:.1f}" y="{inner_top_y + 15:.1f}" width="{high_w - 22:.1f}" height="{max(16.0, base_y - inner_top_y - 32):.1f}" fill="#0b182c" stroke="#99f6e4" stroke-width="0.85" stroke-opacity="0.46"/>'
        f'<path d="M{high_l + 12:.1f} {inner_top_y + 24:.1f} C{high_cx - 6:.1f} {inner_top_y + 44:.1f} {high_cx + 8:.1f} {inner_top_y + 56:.1f} {high_r - 12:.1f} {base_y - 22:.1f}" fill="none" stroke="#ccfbf1" stroke-width="0.9" opacity="0.24"/>'
        # Beveled top marble slab & circular tray rim lip (top surface EXACTLY at inner_top_y)
        f'<rect x="{high_l - 3:.1f}" y="{inner_top_y:.1f}" width="{high_w + 6:.1f}" height="9" rx="2" fill="#1c3558" stroke="#ffe5a3" stroke-width="1.35"/>'
        f'<ellipse cx="{high_cx:.1f}" cy="{inner_top_y:.1f}" rx="{high_w * 0.49:.1f}" ry="4.6" fill="#25466f" stroke="#fff3c4" stroke-width="1.15"/>'
        f'</g>'
    )


def build_beat_81_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 81 (kawthar_basin): Sanctuary courtyard Hawd al-Kawthar pool, stepped marble plinths with grounded chalices & dual ripples."""
    gy = STAGE_GROUND_Y
    floor_y = 948.0
    plinth_base_y = gy - 6  # 1058, flush with fountain plinth & marble floor plane
    outer_top_y = 988.0
    inner_top_y = 958.0
    b_step, b_reps = capped_cycle(dur, 2.00)
    v_step, v_reps = capped_cycle(dur, 2.65)
    g_step, g_reps = capped_cycle(dur, 2.20)
    j_step, j_reps = capped_cycle(dur, 1.10)

    # All 8 ornate golden chalices rest FLUSH on top of the carved marble plinth surfaces:
    # bottom of chalice base sits at local y=16 -> cy = ledge_top_y - 16 * scale
    chalice_specs = [
        # Left outer lower tray (x=198..276, top=988)
        (219, outer_top_y - 16.0 * 0.94, 0.94),
        (255, outer_top_y - 16.0 * 0.94, 0.94),
        # Left inner raised tray (x=272..350, top=958)
        (293, inner_top_y - 16.0 * 0.98, 0.98),
        (329, inner_top_y - 16.0 * 0.98, 0.98),
        # Right inner raised tray (x=730..808, top=958)
        (751, inner_top_y - 16.0 * 0.98, 0.98),
        (787, inner_top_y - 16.0 * 0.98, 0.98),
        # Right outer lower tray (x=804..882, top=988)
        (825, outer_top_y - 16.0 * 0.94, 0.94),
        (861, outer_top_y - 16.0 * 0.94, 0.94),
    ]
    chalices = [
        _build_golden_chalice_svg(f"sh-b81-cup-{i}", cx, cy, scale=sc)
        for i, (cx, cy, sc) in enumerate(chalice_specs)
    ]
    chalices_tw = [
        f'      tl.fromTo("#sh-b81-cup-{i}", {{ opacity: 0.72 }}, {{ opacity: 1.0, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.14:.2f});'
        for i in range(len(chalice_specs))
    ]
    jet_tw = [
        f'      tl.fromTo("#sh-b81-fjet-{i}", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {-44 if i >= 8 else -36}, duration: {j_step:.2f}, repeat: {j_reps}, ease: "none", immediateRender: false }}, {t0 + (i % 4) * 0.12:.2f});'
        for i in range(10)
    ]
    motes_svg, motes_tw = build_floating_motes(
        "sh-b81", t0, dur, seed=8181, count=14, x_min=360, x_max=720, y_min=680, y_max=960, palette=("#ccfbf1", "#fff3c4", "#99f6e4"), rise=56.0
    )
    markup = f"""
          <!-- Beat 81: Basin of Al-Kawthar — marble sanctuary arcade, twin lanterns, tiered fountain & grounded chalices -->
          <g id="sh-beat-81" opacity="0">
            <!-- Luminous carved marble sanctuary courtyard arcade enclosing the scene (5 bays centered on x=540) -->
            {build_arcade_courtyard_svg(gy=gy, arch_count=5, rim_color="#ffe5a3", teal="#99f6e4", fill="#081426", top_y=520, floor_y=floor_y, marble_floor=True)}
            <!-- Delicate inner sanctuary highlight arch strictly inside center Bay 2 (x=476..604) -->
            {build_islamic_arch_svg(540, floor_y, 64, 388, stroke="#ccfbf1", fill="none", stroke_width=1.4, opacity=0.38)}
            <!-- Feathered #sh-ray-soft-teal starlight column pouring smoothly from y=0 onto fountain -->
            <polygon points="452,0 628,0 742,1022 338,1022" fill="url(#sh-ray-soft-teal)" opacity="0.28"/>
            <ellipse cx="540" cy="842" rx="410" ry="190" fill="url(#sh-dome-glow)" opacity="0.60"/>
            <ellipse cx="540" cy="895" rx="220" ry="102" fill="url(#sh-gold-aura)" opacity="0.34"/>
            <!-- Soft marble floor sheen & reflection shimmer tiles below fountain + bounce wash behind witness -->
            <rect x="0" y="{floor_y + 1:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="#0d2238" opacity="0.24"/>
            <rect x="358" y="{floor_y + 4:.1f}" width="364" height="140" fill="url(#sh-reflection-fade)" opacity="0.34"/>
            <ellipse cx="368" cy="968" rx="92" ry="16" fill="url(#sh-gold-aura)" opacity="0.30"/>
            <ellipse cx="712" cy="968" rx="92" ry="16" fill="url(#sh-gold-aura)" opacity="0.30"/>
            <ellipse cx="146" cy="974" rx="108" ry="118" fill="url(#sh-dome-glow)" opacity="0.34"/>
            <ellipse cx="140" cy="1054" rx="94" ry="16" fill="url(#sh-gold-aura)" opacity="0.22"/>
            <!-- Soft upward luminescent vapor haze rising above lotus nozzle -->
            <g id="sh-b81-vapor-0" opacity="0.36">
              <ellipse cx="540" cy="885" rx="96" ry="44" fill="url(#sh-dome-glow)"/>
            </g>
            <g id="sh-b81-vapor-1" opacity="0.30">
              <ellipse cx="534" cy="838" rx="72" ry="32" fill="url(#sh-gold-aura)"/>
            </g>
            <!-- Twin swaying brass sanctuary lanterns hung from Bay 1 & Bay 3 arch crowns (x=368, 712) -->
            {_hanging_lantern_svg("sh-b81-lan-l", 368, 532, 134, 0.86)}
            {_hanging_lantern_svg("sh-b81-lan-r", 712, 532, 134, 0.86)}
            <!-- Carved stepped marble credence ledges flanking the pool + symmetric outward cast shadows away from center basin -->
            <polygon points="198,1058 348,1058 214,1082 114,1076" fill="#02050c" opacity="0.44"/>
            <polygon points="732,1058 882,1058 966,1076 866,1082" fill="#02050c" opacity="0.44"/>
            {_build_stepped_marble_ledge_svg(outer_x=198, inner_x=350, base_y=plinth_base_y, outer_top_y=outer_top_y, inner_top_y=inner_top_y, side="left")}
            {_build_stepped_marble_ledge_svg(outer_x=882, inner_x=730, base_y=plinth_base_y, outer_top_y=outer_top_y, inner_top_y=inner_top_y, side="right")}
            <!-- Rich multi-tier octagonal marble fountain centered in middle arcade bay -->
            {build_marble_fountain_svg(540, plinth_base_y, prefix="sh-b81", rim_color="#ffe5a3", water_color="#ccfbf1", ripple_count=2, include_jets=True, include_crown_jets=True, spray_count=10)}
            <!-- Secondary expanding golden glint ripple ring complementing turquoise ripple_count=2 -->
            <ellipse id="sh-b81-gold-rip" cx="540" cy="{plinth_base_y - 44}" rx="108" ry="15" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.86"/>
            <!-- All 8 ornate golden chalices resting FLUSH on the stepped marble plinth tops -->
            {"".join(chalices)}
            {motes_svg}
            <!-- Witness cast shadow left away from radiant basin + contact AO -->
            <polygon id="sh-b81-cast-shadow" points="104,1054 152,1054 34,1088 -8,1080" fill="#02050c" opacity="0.58"/>
            <ellipse cx="128" cy="{gy - 6}" rx="50" ry="10.5" fill="url(#sh-shadow-ao)" opacity="0.82"/>
{build_articulated_figure("sh-b81", 128, gy - 8, pose="standing", show_arms=True, scale=1.28, rim_color="#ccfbf1")}
          </g>"""

    return markup, "\n".join([
        *chalices_tw,
        *jet_tw,
        build_spray_burst_tweens("sh-b81", t0, dur, count=10, lift_y=-28.0, spread_x=24.0, period_s=1.20),
        build_pendulum_lantern_tweens("sh-b81-lan-l", t0, dur, amplitude=5.5),
        build_pendulum_lantern_tweens("sh-b81-lan-r", t0, dur, amplitude=-5.5, phase_offset=0.16),
        f'      tl.fromTo("#sh-b81-gold-rip", {{ scale: 0.48, opacity: 0.88, transformOrigin: "50% 50%" }}, {{ scale: 1.56, opacity: 0.0, transformOrigin: "50% 50%", duration: {g_step:.2f}, repeat: {g_reps}, ease: "power1.out", immediateRender: false }}, {t0 + 0.55:.2f});',
        f'      tl.fromTo("#sh-b81-vapor-0", {{ y: 22, opacity: 0.14 }}, {{ y: -56, opacity: 0.50, duration: {v_step:.2f}, repeat: {v_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b81-vapor-1", {{ y: 28, opacity: 0.12 }}, {{ y: -70, opacity: 0.42, duration: {v_step:.2f}, repeat: {v_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.45:.2f});',
        build_shadow_pulse_tweens("sh-b81-cast-shadow", t0, dur, period_s=3.80, shift_x=2.5, min_opacity=0.42, max_opacity=0.68, skew_deg=1.5),
        build_ripple_rings_tweens("sh-b81", t0, dur, count=2, ideal_step=2.00, max_scale=1.50),
        build_standing_gesture_tweens("sh-b81", t0, dur, gesture="dua"),
        motes_tw,
    ])


def build_beat_82_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 82 (salam_meadow): Peaceful emerald Jannah meadow beneath pendulum lanterns & biomechanical walker."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b82", t0, dur, seed=8282, count=16, x_min=160, x_max=920, y_min=420, y_max=920
    )
    markup = f"""
          <!-- Beat 82: Meadow of Eternal Peace (Dar as-Salam) — sculpted meadow trees, lanterns & walker -->
          <g id="sh-beat-82" opacity="0" data-pace="{pace}">
            <ellipse cx="540" cy="680" rx="430" ry="225" fill="url(#sh-gold-aura)" opacity="0.62"/>
            {build_sculpted_tree_svg(160, 920, trunk_h=240, trunk_w=18, canopy_r=120, rim_color="#5eead4")}
            {build_sculpted_tree_svg(920, 920, trunk_h=240, trunk_w=18, canopy_r=120, rim_color="#5eead4")}
            <path d="M0 1094 L0 885 Q320 825 620 885 T1080 865 L1080 1094 Z" fill="#0b2025" stroke="#5eead4" stroke-width="1.1"/>
            {_hanging_lantern_svg("sh-b82-lan-l", 230, 310, 270, 0.92)}
            {_hanging_lantern_svg("sh-b82-lan-r", 850, 310, 270, 0.92)}
            {motes_svg}
            <g id="sh-b82-walk-wrap">
{build_articulated_figure("sh-b82", 340, gy - 8, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        build_pendulum_lantern_tweens("sh-b82-lan-l", t0, dur, amplitude=2.5),
        build_pendulum_lantern_tweens("sh-b82-lan-r", t0, dur, amplitude=-2.5, phase_offset=0.14),
        build_walking_kinematics_tweens("sh-b82", t0, dur, pace=pace, wrap_id="sh-b82-walk-wrap", start_x=-24, end_x=245, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens
