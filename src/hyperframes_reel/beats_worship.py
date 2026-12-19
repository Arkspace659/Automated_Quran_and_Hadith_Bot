"""Eight richly detailed, physics-driven Sacred Worship & Architecture scenes (Beats 22-29).

- Beat 22 (kaaba_dawn): Monumental 3D-beveled Kaaba, Haram colonnade, twin 3-tier minarets, Maqam Ibrahim & flapping doves
- Beat 23 (mushaf_light): Carved wooden rahl, luminous open Mushaf, courtyard arcade, swaying lamp & reciting seeker
- Beat 24 (tahajjud_window): Carved diamond-lattice mashrabiya arch casting floor moonlight, swaying lantern & night worshiper
- Beat 25 (sujood_sanctuary): Fluted domed sanctuary nave, carved prayer threshold, descending sakinah beam & sujood figure
- Beat 26 (madinah_dome): Ribbed emerald Green Dome, clerestory drum, twin 3-tier Nabawi minarets & colonnade arcade
- Beat 27 (lantern_archway): Deep perspective stone colonnade & receding scalloped arches with 3 swinging lanterns
- Beat 28 (tasbih_courtyard): Carved courtyard arcade, octagonal Andalusian marble fountain, 4 water jets & devotee
- Beat 29 (minaret_adhan): Monumental 3-tier carved minaret, golden Adhan resonance waves, real flapping birds & worshiper
"""

from __future__ import annotations

import math

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y, _hanging_lantern_svg
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import (
    build_floating_motes,
    build_islamic_arch_svg,
    build_kneeling_devotion_tweens,
    build_pendulum_lantern_tweens,
    build_ripple_rings_tweens,
    build_shadow_pulse_tweens,
    build_standing_gesture_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_arcade_courtyard_svg,
    build_carved_rahl_mushaf_svg,
    build_flapping_birds_svg_and_tweens,
    build_kaaba_sanctuary_svg,
    build_marble_fountain_svg,
    build_perspective_colonnade_svg,
    build_ribbed_dome_svg,
    build_tiered_minaret_svg,
)


def _arch_voussoirs_svg(
    cx: float,
    spring_y: float,
    rx_in: float,
    ry_in: float,
    thickness: float,
    *,
    count: int = 15,
    rim_color: str = "#f4c465",
    accent: str = "#ffe5a3",
) -> str:
    """Radial ablaq stone voussoirs framing a sanctuary arch with carved central keystone."""
    rx_out = rx_in + thickness
    ry_out = ry_in + thickness
    parts: list[str] = []
    for k in range(count):
        a0 = math.pi + (k / count) * math.pi
        a1 = math.pi + ((k + 1) / count) * math.pi
        p0 = (cx + math.cos(a0) * rx_in, spring_y + math.sin(a0) * ry_in)
        p1 = (cx + math.cos(a1) * rx_in, spring_y + math.sin(a1) * ry_in)
        p2 = (cx + math.cos(a1) * rx_out, spring_y + math.sin(a1) * ry_out)
        p3 = (cx + math.cos(a0) * rx_out, spring_y + math.sin(a0) * ry_out)
        is_key = k == count // 2
        if is_key:
            fill = "#1f2e47"
            stroke = accent
            sw = 1.6
            op = 0.88
        else:
            fill = "#142138" if k % 2 == 0 else "#0c1526"
            stroke = rim_color
            sw = 1.05
            op = 0.56
        parts.append(
            f'<polygon points="{p0[0]:.1f},{p0[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op:.2f}"/>'
        )
    # Carved keystone diamond rosette
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{spring_y - ry_in - thickness * 0.5:.1f}" r="{max(3.2, thickness * 0.22):.1f}" '
        f'fill="none" stroke="{accent}" stroke-width="1.1" opacity="0.82"/>'
    )
    return "".join(parts)


def build_beat_22_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 22 (kaaba_dawn): 3D Kaaba sanctuary, draped Kiswah sheen, Fajr shafts, Mataf marble sheen & doves."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b22", t0, dur, seed=2222, count=16, x_min=180, x_max=900, y_min=380, y_max=980
    )
    bird_specs = [
        (270, 410, 1.15, 110, -48, 0.34),
        (360, 355, 0.96, 125, -56, 0.31),
        (455, 390, 1.05, 105, -42, 0.36),
        (640, 365, 1.08, 115, -52, 0.32),
        (735, 420, 0.92, 95, -38, 0.35),
        (815, 375, 1.12, 100, -46, 0.30),
    ]
    doves_svg, doves_tw = build_flapping_birds_svg_and_tweens(
        "sh-b22", t0, dur, specs=bird_specs, wing_color="#fffbeb", opacity=0.88
    )
    step, reps = capped_cycle(dur, 2.30)
    shaft_step, shaft_reps = capped_cycle(dur, 2.65)
    # Subtle woven Kiswah drape folds across the front Kaaba elevation (x=422..682)
    kiswah_folds = "".join(
        f'<line x1="{fx}" y1="{gy - 302}" x2="{fx + 3}" y2="{gy - 18}" stroke="#1e293b" stroke-width="1.2" opacity="0.28"/>'
        f'<line x1="{fx + 4}" y1="{gy - 302}" x2="{fx + 7}" y2="{gy - 18}" stroke="#ffe5a3" stroke-width="0.6" opacity="0.10"/>'
        for fx in (448, 492, 538, 566, 646, 666)
    )
    # Radial Mataf marble paving joints fanning across the foreground floor
    mataf_joints = "".join(
        f'<line x1="{540 + dx}" y1="{gy - 6}" x2="{540 + dx * 1.38:.1f}" y2="1094" stroke="#ffe5a3" stroke-width="0.8" opacity="0.16"/>'
        for dx in (-320, -210, -105, 0, 105, 210, 320)
    )
    markup = f"""
          <!-- Beat 22: Kaaba Dawn — Sacred Kaaba sanctuary, Fajr volumetric shafts, Masjid al-Haram colonnade & doves -->
          <g id="sh-beat-22" opacity="0">
            <!-- Feathered Fajr dawn shafts anchored cleanly at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b22-shaft-gold" points="475,0 740,0 855,{gy + 4} 335,{gy + 4}" fill="url(#sh-ray-soft-gold)" opacity="0.56"/>
            <polygon id="sh-b22-shaft-teal" points="295,0 495,0 470,910 185,910" fill="url(#sh-ray-soft-teal)" opacity="0.22"/>
            <!-- Soft Makkah valley ridge & warm Fajr horizon haze -->
            <path d="M-20 828 Q165 768 355 802 Q540 762 740 798 Q915 760 1100 806 L1100 865 L-20 865 Z" fill="#0b1526" opacity="0.78"/>
            <circle id="sh-b22-fajr-halo" cx="565" cy="725" r="395" fill="url(#sh-gold-aura)" opacity="0.68"/>
            <!-- Grounded base AO beneath twin minarets and Kaaba plaza -->
            <ellipse cx="165" cy="{gy + 3}" rx="64" ry="12" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="915" cy="{gy + 3}" rx="64" ry="12" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="540" cy="{gy + 5}" rx="395" ry="22" fill="url(#sh-shadow-ao)"/>
            <!-- Marble Mataf paving apron & concentric dawn sheen -->
            <rect x="-20" y="{gy - 8}" width="1120" height="{1094 - gy + 8}" fill="#070f1d" opacity="0.76"/>
            {mataf_joints}
            {build_kaaba_sanctuary_svg(gy=gy, rim_color="#f4c465", accent="#ffe5a3", kiswah_id="sh-b22-kiswah")}
            <!-- Subtle Kiswah vertical drape folds & right-facing Fajr rim specular -->
            <g opacity="0.90">
              {kiswah_folds}
              <line x1="682" y1="{gy - 304}" x2="682" y2="{gy - 16}" stroke="#fffbeb" stroke-width="2.4" opacity="0.72"/>
              <line x1="422" y1="{gy - 304}" x2="682" y2="{gy - 304}" stroke="#fff3c4" stroke-width="1.8" opacity="0.62"/>
            </g>
            <!-- Grounded contact AO around Kaaba, Hijr Ismail & Maqam Ibrahim -->
            <ellipse cx="534" cy="{gy + 3}" rx="176" ry="11" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="325" cy="{gy + 2}" rx="56" ry="8" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="752" cy="{gy + 2}" rx="42" ry="8" fill="url(#sh-shadow-ao)"/>
            <!-- Soft marble reflection dawn sheen across foreground Mataf -->
            <polygon points="390,{gy - 2} 695,{gy - 2} 795,1094 295,1094" fill="url(#sh-reflection-fade)" opacity="0.48"/>
            <ellipse cx="540" cy="{gy + 2}" rx="370" ry="18" fill="url(#sh-gold-aura)" opacity="0.34"/>
            {doves_svg}
            {motes_svg}
            <!-- Worshiper grounded AO & soft leftward cast shadow away from dawn key light -->
            <ellipse cx="245" cy="{gy + 2}" rx="54" ry="10" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b22-cast" points="246,{gy - 2} 238,{gy + 4} 118,{gy + 16} 148,{gy + 3}" fill="#02050c" opacity="0.58"/>
{build_articulated_figure("sh-b22", 245, gy, pose="standing", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b22-fajr-halo", {{ scale: 0.90, opacity: 0.50, transformOrigin: "50% 60%" }}, {{ scale: 1.15, opacity: 0.86, transformOrigin: "50% 60%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b22-shaft-gold", {{ opacity: 0.42 }}, {{ opacity: 0.72, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b22-shaft-teal", {{ opacity: 0.14 }}, {{ opacity: 0.30, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.16:.2f});',
        f'      tl.fromTo("#sh-b22-kiswah", {{ opacity: 0.62 }}, {{ opacity: 0.98, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        doves_tw,
        build_shadow_pulse_tweens("sh-b22-cast", t0, dur, period_s=2.60, shift_x=2.0, min_opacity=0.44, max_opacity=0.68, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b22", t0, dur, gesture="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_23_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 23 (mushaf_light): Carved wooden X-rahl holding luminous Mushaf inside arched hall with hanging lamp."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b23", t0, dur, seed=2323, count=18, x_min=450, x_max=790, y_min=470, y_max=gy - 75
    )
    step, reps = capped_cycle(dur, 2.10)
    markup = f"""
          <!-- Beat 23: Luminous Mushaf on Carved Rahl — sanctuary archways, open gilded Quran & kneeling reciter -->
          <g id="sh-beat-23" opacity="0">
            {build_arcade_courtyard_svg(gy=gy, arch_count=3, rim_color="#f4c465", teal="#99f6e4", fill="#08101e", top_y=520, floor_y=gy, marble_floor=False)}
            {build_islamic_arch_svg(540, gy, 355, 720, stroke="#f4c465", fill="none", stroke_width=1.8, opacity=0.45)}
            <polygon id="sh-b23-light-cone" points="560,415 680,415 745,980 495,980" fill="url(#sh-beam-grad)" opacity="0.60" filter="url(#sh-bokeh-blur)"/>
            {_hanging_lantern_svg("sh-b23-lamp", 620, 120, 175, 0.94)}
            {build_carved_rahl_mushaf_svg(620, gy - 88, rim_color="#f4c465", aura_id="sh-b23-book-aura")}
            {motes_svg}
{build_articulated_figure("sh-b23", 415, gy, pose="kneeling", show_arms=True, scale=1.50, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b23-book-aura", {{ scale: 0.88, opacity: 0.50, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.88, transformOrigin: "50% 50%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_pendulum_lantern_tweens("sh-b23-lamp", t0, dur, amplitude=2.8),
        build_kneeling_devotion_tweens("sh-b23", t0, dur, sway="recite", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_24_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 24 (tahajjud_window): Carved diamond mashrabiya lattice window casting patterned moonlight."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b24", t0, dur, seed=2424, count=14, x_min=330, x_max=760, y_min=360, y_max=980, palette=("#bae6fd", "#e2e8f0", "#ffe5a3")
    )
    # Carved wooden diamond & octagonal mashrabiya grille bars clipped to the arch
    lattice_lines: list[str] = []
    for k in range(-5, 6):
        dx = k * 54
        lattice_lines.append(
            f'<line x1="{540 + dx - 180}" y1="265" x2="{540 + dx + 180}" y2="780" stroke="#060c18" stroke-width="4.2" opacity="0.90"/>'
        )
        lattice_lines.append(
            f'<line x1="{540 + dx + 180}" y1="265" x2="{540 + dx - 180}" y2="780" stroke="#060c18" stroke-width="4.2" opacity="0.90"/>'
        )
    for ry in range(360, 780, 72):
        lattice_lines.append(
            f'<line x1="360" y1="{ry}" x2="720" y2="{ry}" stroke="#060c18" stroke-width="4.5" opacity="0.88"/>'
        )
    step, reps = capped_cycle(dur, 2.40)
    markup = f"""
          <!-- Beat 24: Tahajjud Window — carved mashrabiya lattice sanctuary arch, floor moonlight & worshiper -->
          <g id="sh-beat-24" opacity="0">
            <defs>
              <clipPath id="sh-b24-win-clip">
                <path d="M362 780 L362 490 C362 366 446 292 540 268 C634 292 718 366 718 490 L718 780 Z"/>
              </clipPath>
            </defs>
            <rect x="235" y="230" width="610" height="{gy - 230}" fill="#060c18" stroke="#93c5fd" stroke-width="1.2" opacity="0.84"/>
            <path d="M360 780 L360 490 C360 365 445 290 540 265 C635 290 720 365 720 490 L720 780 Z" fill="#0f2544" opacity="0.86"/>
            <circle cx="605" cy="405" r="95" fill="url(#sh-dome-glow)" opacity="0.54"/>
            <circle cx="605" cy="405" r="38" fill="#fffbeb" opacity="0.92"/>
            <g clip-path="url(#sh-b24-win-clip)">{"".join(lattice_lines)}</g>
            {build_islamic_arch_svg(540, 780, 180, 515, stroke="#93c5fd", fill="none", stroke_width=3.2, opacity=0.86)}
            <rect x="342" y="780" width="396" height="16" rx="3" fill="#0d1b30" stroke="#93c5fd" stroke-width="1.6"/>
            <polygon id="sh-b24-moonwash" points="375,796 705,796 895,1094 185,1094" fill="url(#sh-beam-grad)" opacity="0.38" filter="url(#sh-soft-blur)"/>
            {_hanging_lantern_svg("sh-b24-lantern", 790, 210, 185, 0.88)}
            {motes_svg}
{build_articulated_figure("sh-b24", 460, gy, pose="standing", show_arms=True, scale=1.50, rim_color="#bae6fd")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b24-moonwash", {{ opacity: 0.24 }}, {{ opacity: 0.50, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_pendulum_lantern_tweens("sh-b24-lantern", t0, dur, amplitude=2.6),
        build_standing_gesture_tweens("sh-b24", t0, dur, gesture="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_25_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 25 (sujood_sanctuary): Quiet mihrab prayer hall, woven prayer rug flush on marble floor, teal/gold skylight & sujood figure."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b25", t0, dur, seed=2525, count=18, x_min=350, x_max=730, y_min=390, y_max=gy - 25, palette=("#99f6e4", "#ccfbf1", "#ffe5a3")
    )
    beam_step, beam_reps = capped_cycle(dur, 2.55)
    ripples = [
        f'<ellipse id="sh-b25-rip-{i}" cx="540" cy="{gy + 2}" rx="{165 + i * 32}" ry="{14 + i * 5}" fill="none" stroke="#99f6e4" stroke-width="1.4" opacity="0.48"/>'
        for i in range(2)
    ]
    # Woven fringe tassels lying flush along left and right edges of prayer rug
    rug_fringe = "".join(
        f'<line x1="{338 - (i % 2) * 2}" y1="{gy - 20 + i * 8}" x2="324" y2="{gy - 20 + i * 8}" stroke="#e2d9b8" stroke-width="1.4" opacity="0.72"/>'
        f'<line x1="{742 + (i % 2) * 2}" y1="{gy - 20 + i * 8}" x2="756" y2="{gy - 20 + i * 8}" stroke="#e2d9b8" stroke-width="1.4" opacity="0.72"/>'
        for i in range(5)
    )
    # Marble perspective floor seams
    floor_seams = "".join(
        f'<line x1="{540 + dx}" y1="{gy - 34}" x2="{540 + dx * 1.48:.1f}" y2="1094" stroke="#99f6e4" stroke-width="0.8" opacity="0.14"/>'
        for dx in (-380, -245, -120, 0, 120, 245, 380)
    )
    markup = f"""
          <!-- Beat 25: Sujood Sanctuary — fluted mihrab hall, marble floor reflection, woven prayer rug & sujood figure -->
          <g id="sh-beat-25" opacity="0">
            {build_arcade_courtyard_svg(gy=gy, arch_count=3, rim_color="#99f6e4", teal="#ffe5a3", fill="#07131d", top_y=520, floor_y=gy - 32, marble_floor=False)}
            {build_islamic_arch_svg(540, gy - 32, 360, 710, stroke="#99f6e4", fill="none", stroke_width=2.0, opacity=0.44)}
            {build_islamic_arch_svg(540, gy - 32, 232, 515, stroke="#ffe5a3", fill="#050d16", stroke_width=1.6, opacity=0.82)}
            <!-- Quiet recessed fluted mihrab shell behind worshiper -->
            <path d="M445 {gy - 32} L445 735 C445 645 492 595 540 578 C588 595 635 645 635 735 L635 {gy - 32} Z"
                  fill="#091a26" stroke="#99f6e4" stroke-width="1.4" opacity="0.90"/>
            <line x1="540" y1="580" x2="540" y2="718" stroke="#99f6e4" stroke-width="0.9" opacity="0.28"/>
            <line x1="498" y1="608" x2="522" y2="718" stroke="#99f6e4" stroke-width="0.8" opacity="0.22"/>
            <line x1="582" y1="608" x2="558" y2="718" stroke="#99f6e4" stroke-width="0.8" opacity="0.22"/>
            <line x1="464" y1="660" x2="506" y2="722" stroke="#ffe5a3" stroke-width="0.7" opacity="0.18"/>
            <line x1="616" y1="660" x2="574" y2="722" stroke="#ffe5a3" stroke-width="0.7" opacity="0.18"/>
            <!-- Hanging mihrab brass lamp -->
            {_hanging_lantern_svg("sh-b25-lamp", 540, 290, 155, 0.86)}
            <!-- Smooth feathered skylight shafts starting at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b25-beam" points="425,0 655,0 810,1094 270,1094" fill="url(#sh-ray-soft-teal)" opacity="0.54"/>
            <polygon id="sh-b25-beam-gold" points="485,0 595,0 665,1094 415,1094" fill="url(#sh-ray-soft-gold)" opacity="0.46"/>
            <!-- Dark polished marble prayer hall floor & delicate skylight reflection -->
            <rect x="-20" y="{gy - 34}" width="1120" height="{1094 - gy + 34}" fill="#050c16" stroke="#99f6e4" stroke-width="1.2" opacity="0.96"/>
            {floor_seams}
            <polygon points="415,{gy - 32} 665,{gy - 32} 795,1094 285,1094" fill="url(#sh-reflection-fade)" opacity="0.44"/>
            <ellipse id="sh-b25-halo" cx="540" cy="{gy - 10}" rx="295" ry="38" fill="url(#sh-dome-glow)" opacity="0.62"/>
            <!-- Grounded edge AO & woven geometric Islamic prayer rug (sajjadah) -->
            <ellipse cx="540" cy="{gy + 16}" rx="236" ry="11" fill="url(#sh-shadow-ao)"/>
            <g id="sh-b25-rug">
              <polygon points="338,{gy + 14} 742,{gy + 14} 676,{gy - 24} 404,{gy - 24}" fill="#0b2d32" stroke="#f4c465" stroke-width="1.8"/>
              <polygon points="362,{gy + 8} 718,{gy + 8} 662,{gy - 19} 418,{gy - 19}" fill="#0e383d" stroke="#ffe5a3" stroke-width="1.0" opacity="0.88"/>
              <!-- Geometric woven mihrab medallion inside prayer rug pointing right -->
              <polygon points="445,{gy - 5} 610,{gy - 12} 668,{gy - 5} 610,{gy + 2}" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.66"/>
              <line x1="382" y1="{gy - 5}" x2="435" y2="{gy - 5}" stroke="#99f6e4" stroke-width="0.9" opacity="0.42"/>
              {rug_fringe}
            </g>
            {"".join(ripples)}
            {motes_svg}
            <!-- Grounded AO flush beneath worshiper seated on prayer rug (removed old clip offset +28) -->
            <ellipse cx="498" cy="{gy - 1}" rx="64" ry="10" fill="url(#sh-shadow-ao)"/>
{build_articulated_figure("sh-b25", 495, gy - 4, pose="kneeling", show_arms=True, scale=1.46, rim_color="#99f6e4")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b25-beam", {{ opacity: 0.36 }}, {{ opacity: 0.68, duration: {beam_step:.2f}, repeat: {beam_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b25-beam-gold", {{ opacity: 0.30 }}, {{ opacity: 0.58, duration: {beam_step:.2f}, repeat: {beam_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.14:.2f});',
        build_pendulum_lantern_tweens("sh-b25-lamp", t0, dur, amplitude=2.2, phase_offset=0.0),
        build_kneeling_devotion_tweens("sh-b25", t0, dur, sway="sujood", facing="right"),
        build_ripple_rings_tweens("sh-b25", t0, dur, count=2, ideal_step=2.10, max_scale=1.40),
        motes_tw,
    ])
    return markup, tweens


def build_beat_26_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 26 (madinah_dome): Iconic emerald Green Dome with 3D curvature & dawn rim, twin Nabawi minarets & marble courtyard."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b26", t0, dur, seed=2626, count=18, x_min=220, x_max=860, y_min=360, y_max=gy - 40, palette=("#a7f3d0", "#ffe5a3")
    )
    step, reps = capped_cycle(dur, 2.35)
    shaft_step, shaft_reps = capped_cycle(dur, 2.75)
    # Marble courtyard perspective seams
    paving_seams = "".join(
        f'<line x1="{540 + dx}" y1="{gy - 22}" x2="{540 + dx * 1.42:.1f}" y2="1094" stroke="#a7f3d0" stroke-width="0.8" opacity="0.16"/>'
        for dx in (-360, -240, -120, 0, 120, 240, 360)
    )
    markup = f"""
          <!-- Beat 26: Green Dome of Madinah — emerald ribbed dome, warm Fajr rim, twin tiered minarets & marble courtyard -->
          <g id="sh-beat-26" opacity="0">
            <!-- Feathered Fajr sky shafts anchored at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b26-shaft-gold" points="545,0 795,0 845,860 395,860" fill="url(#sh-ray-soft-gold)" opacity="0.46"/>
            <polygon id="sh-b26-shaft-teal" points="315,0 565,0 595,860 225,860" fill="url(#sh-ray-soft-teal)" opacity="0.34"/>
            <!-- Soft warm dawn horizon glow band behind courtyard parapet -->
            <ellipse cx="565" cy="835" rx="465" ry="96" fill="url(#sh-gold-aura)" opacity="0.30"/>
            <circle id="sh-b26-aura" cx="540" cy="640" r="355" fill="url(#sh-dome-glow)" opacity="0.68"/>
            {build_ribbed_dome_svg(540, 845, radius_x=175, dome_h=245, drum_h=48, fill="#0d4b3f", rim_color="#a7f3d0", ribs=9, arcade_arches=7, fin_h=46)}
            <!-- Sculpted 3D dome shadow crescent (left) & warm dawn rim highlight (right) -->
            <path d="M365 797 C355 655 477 564 540 552 C495 605 462 695 456 797 Z" fill="#052620" opacity="0.52"/>
            <path d="M540 552 C603 564 725 655 715 797" fill="none" stroke="#ffe5a3" stroke-width="2.6" opacity="0.72" stroke-linecap="round"/>
            <path d="M582 574 C638 618 692 698 692 786" fill="none" stroke="#ccfbf1" stroke-width="1.3" opacity="0.42" stroke-linecap="round"/>
            <circle cx="540" cy="508" r="26" fill="url(#sh-gold-aura)" opacity="0.62"/>
            <!-- Grounded courtyard marble paving apron & colonnade base -->
            <rect x="-20" y="{gy - 22}" width="1120" height="{1094 - gy + 22}" fill="#07101c" stroke="#a7f3d0" stroke-width="1.1" opacity="0.96"/>
            {paving_seams}
            <polygon points="365,{gy - 22} 715,{gy - 22} 810,1094 270,1094" fill="url(#sh-reflection-fade)" opacity="0.44"/>
            {build_arcade_courtyard_svg(gy=gy, arch_count=5, rim_color="#a7f3d0", teal="#ffe5a3", fill="#07121e", top_y=845, floor_y=gy - 20, marble_floor=False)}
            <ellipse cx="215" cy="{gy + 2}" rx="56" ry="10" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="865" cy="{gy + 2}" rx="56" ry="10" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="540" cy="{gy - 18}" rx="420" ry="12" fill="url(#sh-shadow-ao)"/>
            {build_tiered_minaret_svg(215, gy, height=660, width=36, rim_color="#a7f3d0", fill="#091524", tiers=3, crescent_r=8.5)}
            {build_tiered_minaret_svg(865, gy, height=660, width=36, rim_color="#a7f3d0", fill="#091524", tiers=3, crescent_r=8.5)}
            <!-- Right-facing Fajr rim glint on minarets -->
            <line x1="233" y1="488" x2="233" y2="{gy - 92}" stroke="#ffe5a3" stroke-width="1.3" opacity="0.42"/>
            <line x1="883" y1="488" x2="883" y2="{gy - 92}" stroke="#ffe5a3" stroke-width="1.5" opacity="0.54"/>
            {motes_svg}
            <!-- Worshiper grounded AO & soft leftward cast shadow away from upper-right Fajr key light -->
            <ellipse cx="540" cy="{gy + 2}" rx="54" ry="10" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b26-cast" points="540,{gy - 2} 532,{gy + 4} 408,{gy + 16} 438,{gy + 3}" fill="#02050c" opacity="0.58"/>
{build_articulated_figure("sh-b26", 540, gy, pose="standing", show_arms=True, scale=1.45, rim_color="#a7f3d0")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b26-aura", {{ scale: 0.90, opacity: 0.48, transformOrigin: "50% 60%" }}, {{ scale: 1.15, opacity: 0.82, transformOrigin: "50% 60%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b26-shaft-gold", {{ opacity: 0.34 }}, {{ opacity: 0.62, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b26-shaft-teal", {{ opacity: 0.24 }}, {{ opacity: 0.46, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.20:.2f});',
        build_shadow_pulse_tweens("sh-b26-cast", t0, dur, period_s=2.60, shift_x=2.0, min_opacity=0.44, max_opacity=0.68, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b26", t0, dur, gesture="heart", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_27_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 27 (lantern_archway): Deep perspective stone colonnade, radial voussoir arches, 5 pierced lanterns & floor light pools."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b27", t0, dur, seed=2727, count=14, x_min=220, x_max=860, y_min=360, y_max=960
    )
    shaft_step, shaft_reps = capped_cycle(dur, 2.50)
    arches = [
        build_islamic_arch_svg(540, gy, 405 - i * 54, 860 - i * 42, stroke="#f4c465", fill="none", stroke_width=max(1.2, 2.4 - i * 0.25), opacity=max(0.24, 0.60 - i * 0.08))
        for i in range(5)
    ]
    # Stone radial voussoirs on the foreground and mid arch crowns for rich masonry depth
    voussoirs_outer = _arch_voussoirs_svg(540, 588, 396, 384, 30, count=17, rim_color="#f4c465", accent="#ffe5a3")
    voussoirs_inner = _arch_voussoirs_svg(540, 628, 294, 340, 22, count=13, rim_color="#f4c465", accent="#fff3c4")
    # Perspective diamond floor inlay guiding eye toward the golden portal
    floor_diamonds = (
        f'<polygon points="540,{gy - 165} 592,{gy - 125} 540,{gy - 85} 488,{gy - 125}" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.28"/>'
        f'<polygon points="540,{gy - 78} 620,{gy - 22} 540,{gy + 22} 460,{gy - 22}" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.34"/>'
    )
    markup = f"""
          <!-- Beat 27: Lantern Arcade — radial voussoir stone colonnade, 5 swinging fanous lanterns & warm floor light pools -->
          <g id="sh-beat-27" opacity="0">
            <!-- Feathered golden corridor shaft anchored at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b27-shaft" points="410,0 670,0 820,{gy + 4} 260,{gy + 4}" fill="url(#sh-ray-soft-gold)" opacity="0.44"/>
            <circle cx="540" cy="680" r="350" fill="url(#sh-gold-aura)" opacity="0.56"/>
            {build_perspective_colonnade_svg(gy=gy, rim_color="#f4c465", accent="#ffe5a3")}
            {"".join(arches)}
            {voussoirs_inner}
            {voussoirs_outer}
            <!-- Perspective floor light pools beneath hanging lanterns & diamond stone inlay -->
            {floor_diamonds}
            <polygon points="245,{gy - 30} 355,{gy - 30} 410,1094 190,1094" fill="url(#sh-reflection-fade)" opacity="0.34"/>
            <polygon points="455,{gy - 40} 625,{gy - 40} 725,1094 355,1094" fill="url(#sh-reflection-fade)" opacity="0.52"/>
            <polygon points="725,{gy - 30} 835,{gy - 30} 890,1094 670,1094" fill="url(#sh-reflection-fade)" opacity="0.34"/>
            <!-- Grounded AO under foreground stone colonnade plinths -->
            <ellipse cx="139" cy="{gy + 2}" rx="42" ry="9" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="941" cy="{gy + 2}" rx="42" ry="9" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="258" cy="{gy - 12}" rx="34" ry="8" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="822" cy="{gy - 12}" rx="34" ry="8" fill="url(#sh-shadow-ao)"/>
            <!-- 5 receding hanging pierced brass lanterns for rich perspective depth -->
            {_hanging_lantern_svg("sh-b27-lan-3", 408, 430, 108, 0.66)}
            {_hanging_lantern_svg("sh-b27-lan-4", 672, 430, 108, 0.66)}
            {_hanging_lantern_svg("sh-b27-lan-0", 300, 310, 140, 0.88)}
            {_hanging_lantern_svg("sh-b27-lan-1", 540, 225, 125, 0.96)}
            {_hanging_lantern_svg("sh-b27-lan-2", 780, 310, 140, 0.88)}
            {motes_svg}
            <ellipse cx="540" cy="{gy + 2}" rx="56" ry="10" fill="url(#sh-shadow-ao)"/>
{build_articulated_figure("sh-b27", 540, gy, pose="standing", show_arms=True, scale=1.46, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b27-shaft", {{ opacity: 0.30 }}, {{ opacity: 0.56, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_pendulum_lantern_tweens("sh-b27-lan-0", t0, dur, amplitude=3.2, phase_offset=0.0),
        build_pendulum_lantern_tweens("sh-b27-lan-1", t0, dur, amplitude=-2.6, phase_offset=0.16),
        build_pendulum_lantern_tweens("sh-b27-lan-2", t0, dur, amplitude=2.8, phase_offset=0.28),
        build_pendulum_lantern_tweens("sh-b27-lan-3", t0, dur, amplitude=-2.0, phase_offset=0.22),
        build_pendulum_lantern_tweens("sh-b27-lan-4", t0, dur, amplitude=2.2, phase_offset=0.10),
        build_standing_gesture_tweens("sh-b27", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_28_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 28 (tasbih_courtyard): Carved courtyard arcade, octagonal Andalusian marble fountain & water jets."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b28", t0, dur, seed=2828, count=12, x_min=440, x_max=860, y_min=760, y_max=gy - 20, palette=("#ccfbf1", "#99f6e4")
    )
    j_step, j_reps = capped_cycle(dur, 1.15)
    markup = f"""
          <!-- Beat 28: Tasbih Courtyard — carved Islamic courtyard arcade, octagonal fountain, 4 jets & kneeling devotee -->
          <g id="sh-beat-28" opacity="0">
            {build_arcade_courtyard_svg(gy=gy, arch_count=5, rim_color="#5eead4", teal="#ffe5a3", fill="#091525", top_y=620, floor_y=gy, marble_floor=False)}
            <ellipse cx="640" cy="{gy - 12}" rx="295" ry="72" fill="url(#sh-dome-glow)" opacity="0.54"/>
            {build_marble_fountain_svg(640, gy, prefix="sh-b28", rim_color="#5eead4", water_color="#99f6e4", ripple_count=3)}
            <path id="sh-b28-jet-l" d="M640 {gy - 142} Q595 {gy - 220} 540 {gy - 44}" fill="none" stroke="#ccfbf1" stroke-width="2.5" opacity="0.76" stroke-dasharray="16 10"/>
            <path id="sh-b28-jet-r" d="M640 {gy - 142} Q685 {gy - 220} 740 {gy - 44}" fill="none" stroke="#ccfbf1" stroke-width="2.5" opacity="0.76" stroke-dasharray="16 10"/>
            <path id="sh-b28-jet-il" d="M640 {gy - 142} Q616 {gy - 188} 588 {gy - 44}" fill="none" stroke="#5eead4" stroke-width="1.8" opacity="0.62" stroke-dasharray="12 10"/>
            <path id="sh-b28-jet-ir" d="M640 {gy - 142} Q664 {gy - 188} 692 {gy - 44}" fill="none" stroke="#5eead4" stroke-width="1.8" opacity="0.62" stroke-dasharray="12 10"/>
            {motes_svg}
{build_articulated_figure("sh-b28", 335, gy, pose="kneeling", show_arms=True, scale=1.48, rim_color="#99f6e4")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b28-jet-l", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -52, duration: {j_step:.2f}, repeat: {j_reps}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b28-jet-r", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -52, duration: {j_step:.2f}, repeat: {j_reps}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b28-jet-il", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -44, duration: {j_step:.2f}, repeat: {j_reps}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b28-jet-ir", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -44, duration: {j_step:.2f}, repeat: {j_reps}, ease: "none", immediateRender: false }}, {t0:.2f});',
        build_ripple_rings_tweens("sh-b28", t0, dur, count=3, ideal_step=1.95, max_scale=1.45),
        build_kneeling_devotion_tweens("sh-b28", t0, dur, sway="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_29_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 29 (minaret_adhan): Monumental 3-tier carved minaret with 3D Fajr rim, balcony resonance waves & flapping dawn birds."""
    gy = STAGE_GROUND_Y
    balcony_y = 467  # Matches build_tiered_minaret_svg(height=765, tiers=3) top shurfa balcony
    motes_svg, motes_tw = build_floating_motes(
        "sh-b29", t0, dur, seed=2929, count=12, x_min=200, x_max=880, y_min=300, y_max=920
    )
    waves = [
        f'<circle id="sh-b29-wave-{i}" cx="540" cy="{balcony_y}" r="74" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.62"/>'
        for i in range(4)
    ]
    # Directional flanking acoustic arcs reinforcing the Adhan call radiating across the dawn horizon
    sound_arcs = [
        f'<path id="sh-b29-arc-l-{i}" d="M{472 - i * 28} {balcony_y - 34 - i * 16} Q{432 - i * 32} {balcony_y} {472 - i * 28} {balcony_y + 34 + i * 16}" '
        f'fill="none" stroke="#fff3c4" stroke-width="1.8" stroke-linecap="round" opacity="{0.60 - i * 0.14:.2f}"/>'
        f'<path id="sh-b29-arc-r-{i}" d="M{608 + i * 28} {balcony_y - 34 - i * 16} Q{648 + i * 32} {balcony_y} {608 + i * 28} {balcony_y + 34 + i * 16}" '
        f'fill="none" stroke="#fff3c4" stroke-width="1.8" stroke-linecap="round" opacity="{0.60 - i * 0.14:.2f}"/>'
        for i in range(3)
    ]
    bird_specs = [
        (225, 360, 1.10, 95, -40, 0.34),
        (335, 315, 0.94, 110, -48, 0.31),
        (680, 325, 1.05, 105, -44, 0.35),
        (785, 370, 0.92, 95, -36, 0.32),
        (865, 320, 1.08, 100, -42, 0.36),
    ]
    birds_svg, birds_tw = build_flapping_birds_svg_and_tweens(
        "sh-b29", t0, dur, specs=bird_specs, wing_color="#ffe5a3", opacity=0.86
    )
    w_step, w_reps = capped_cycle(dur, 1.95)
    shaft_step, shaft_reps = capped_cycle(dur, 2.70)
    markup = f"""
          <!-- Beat 29: Minaret of the Dawn Adhan — 3-tier sculpted minaret, balcony resonance waves & flapping dawn birds -->
          <g id="sh-beat-29" opacity="0">
            <!-- Feathered Fajr sky shafts anchored at y=0 (zero new heavy blur filters) -->
            <polygon id="sh-b29-shaft-gold" points="515,0 790,0 870,920 390,920" fill="url(#sh-ray-soft-gold)" opacity="0.48"/>
            <ellipse cx="640" cy="835" rx="440" ry="110" fill="url(#sh-gold-aura)" opacity="0.34"/>
            <!-- Flanking distant city rooftop & small dome silhouettes framing the courtyard -->
            <path d="M-20 865 L-20 795 L55 795 L55 772 Q92 732 130 772 L130 806 L210 806 L210 865 Z" fill="#070e1a" opacity="0.88"/>
            <path d="M870 865 L870 802 L935 802 L935 768 Q978 726 1020 768 L1020 792 L1100 792 L1100 865 Z" fill="#070e1a" opacity="0.88"/>
            <path d="M870 802 L935 802 L935 768 Q978 726 1020 768" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.34"/>
            <circle cx="540" cy="{balcony_y}" r="295" fill="url(#sh-gold-aura)" opacity="0.60"/>
            {"".join(waves)}
            {"".join(sound_arcs)}
            <!-- Courtyard paving apron & arcade base -->
            <rect x="-20" y="{gy - 22}" width="1120" height="{1094 - gy + 22}" fill="#060c17" stroke="#f4c465" stroke-width="1.1" opacity="0.96"/>
            <polygon points="365,{gy - 22} 715,{gy - 22} 810,1094 270,1094" fill="url(#sh-reflection-fade)" opacity="0.38"/>
            {build_arcade_courtyard_svg(gy=gy, arch_count=5, rim_color="#f4c465", teal="#99f6e4", fill="#07101d", top_y=845, floor_y=gy - 20, marble_floor=False)}
            <!-- Monumental 3-tier minaret with 3D Fajr light/shadow relief overlay -->
            <ellipse cx="540" cy="{gy + 3}" rx="86" ry="13" fill="url(#sh-shadow-ao)"/>
            {build_tiered_minaret_svg(540, gy, height=765, width=90, rim_color="#ffe5a3", fill="#07101e", tiers=3, crescent_r=11.0)}
            <polygon points="495,{gy - 107} 540,{gy - 107} 540,383 508,383" fill="#03060d" opacity="0.44"/>
            <line x1="585" y1="{gy - 107}" x2="572" y2="383" stroke="#fffbeb" stroke-width="2.2" opacity="0.68" stroke-linecap="round"/>
            <line x1="595" y1="{balcony_y - 14}" x2="595" y2="{balcony_y}" stroke="#fffbeb" stroke-width="2.0" opacity="0.72"/>
            {birds_svg}
            {motes_svg}
            <!-- Grounded AO & soft leftward cast shadow away from Fajr key light -->
            <ellipse cx="315" cy="{gy + 2}" rx="54" ry="10" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b29-cast" points="316,{gy - 2} 308,{gy + 4} 182,{gy + 16} 212,{gy + 3}" fill="#02050c" opacity="0.58"/>
{build_articulated_figure("sh-b29", 315, gy, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b29-shaft-gold", {{ opacity: 0.34 }}, {{ opacity: 0.64, duration: {shaft_step:.2f}, repeat: {shaft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *[
            f'      tl.fromTo("#sh-b29-wave-{i}", {{ scale: 0.72, opacity: 0.70, transformOrigin: "50% 50%" }}, {{ scale: 2.38, opacity: 0.0, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, ease: "power1.out", immediateRender: false }}, {t0 + i * 0.35:.2f});'
            for i in range(4)
        ],
        *[
            f'      tl.fromTo("#sh-b29-arc-{side}-{i}", {{ scale: 0.88, opacity: 0.68, transformOrigin: "{"100%" if side == "l" else "0%"} 50%" }}, {{ scale: 1.24, opacity: 0.0, transformOrigin: "{"100%" if side == "l" else "0%"} 50%", duration: {w_step:.2f}, repeat: {w_reps}, ease: "power1.out", immediateRender: false }}, {t0 + i * 0.32:.2f});'
            for i in range(3)
            for side in ("l", "r")
        ],
        birds_tw,
        build_shadow_pulse_tweens("sh-b29-cast", t0, dur, period_s=2.60, shift_x=2.0, min_opacity=0.44, max_opacity=0.68, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b29", t0, dur, gesture="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens
