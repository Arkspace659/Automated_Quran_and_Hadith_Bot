"""Ten richly detailed, physics-driven Sacred Places, Seasons & Rituals scenes (Beats 53-62).

- Beat 53 (arafat_plain): Layered desert plain, sculpted Jabal ar-Rahmah boulder ridge, white summit pillar, tents & pilgrim
- Beat 54 (safa_marwa): Vaulted marble Mas'a colonnade with voussoir bevels, Safa & Marwa granite crests, emerald markers & walker
- Beat 55 (ramadan_hilal): Sculpted hilal crescent with terminator relief, mosque dome skyline, string lights, terrace & dua viewer
- Beat 56 (laylatul_qadr): Luminous serene night sanctuary, descending soft gold/teal shafts from y=0, gilded arch & devotee
- Beat 57 (eid_dawn): Warm Fajr sunrise glow, feathered rays from y=0, festooned arches, swaying banners & celebratory courtyard
- Beat 58 (muzdalifah_night): Vast starlit valley plain, layered Hijaz peaks, distant camp glows, grounded pebbles & resting pilgrim
- Beat 59 (hira_summit): Sculpted basalt cliffs of Jabal an-Nur framing Cave of Hira, Makkah valley lights & revelation shaft
- Beat 60 (quba_courtyard): Whitewashed voussoir colonnade, bright sunlit/dawn domes, marble paving reflection & ablution basin
- Beat 61 (badr_horizon): Sweeping historic dune ridge, crescent horizon glow, fluttering woven banners & lantern walker
- Beat 62 (uhud_valley): Monumental amber-rose faceted massif of Mount Uhud, valley palms & heartfelt witness
"""

from __future__ import annotations

import math
import random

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
    build_walking_kinematics_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_layered_mountain_ridge_svg,
    build_ribbed_dome_svg,
    build_sculpted_tree_svg,
    build_tiered_minaret_svg,
)


def _sculpted_rock_ridge_svg(
    *,
    gy: float,
    peaks: list[tuple[float, float]],
    far_fill: str = "#09111f",
    shadow_fill: str = "#0e192d",
    lit_fill: str = "#22324d",
    rim_color: str = "#f4c465",
    strata_color: str = "#fde68a",
    key_side: str = "right",
    seed: int = 1,
) -> str:
    """Multi-plane sculpted boulder/basalt ridge obeying single directional key-light."""
    rng = random.Random(seed)
    far_pts = [f"M-30 {gy + 30:.1f}", f"L-30 {gy - 135:.1f}"]
    for i in range(6):
        fx = 90 + i * 185 + rng.randint(-28, 28)
        fy = gy - rng.randint(145, 255)
        far_pts.append(f"L{fx:.1f} {fy:.1f}")
    far_pts.extend([f"L1110 {gy - 125:.1f}", f"L1110 {gy + 30:.1f} Z"])

    mid_pts = [f"M-30 {gy + 30:.1f}", f"L-30 {gy - 90:.1f}"]
    facets: list[str] = []
    strata: list[str] = []
    for i, (px, py) in enumerate(peaks):
        mid_pts.append(f"L{px:.1f} {py:.1f}")
        next_x = peaks[i + 1][0] if i + 1 < len(peaks) else 1110.0
        next_y = peaks[i + 1][1] if i + 1 < len(peaks) else gy - 95.0
        prev_x = peaks[i - 1][0] if i > 0 else -30.0
        prev_y = peaks[i - 1][1] if i > 0 else gy - 90.0
        if i + 1 < len(peaks):
            vx = (px + next_x) * 0.5 + rng.randint(-22, 22)
            vy = max(py, next_y) + rng.randint(52, 92)
            mid_pts.append(f"L{vx:.1f} {min(gy - 18, vy):.1f}")
        # Directional sunlit vs shadowed slope facets
        drop_y = min(gy + 4, py + rng.randint(135, 220))
        ridge_x = px + (-12 if key_side == "right" else 12)
        if key_side == "right":
            lit_x1 = min(1110.0, (px + next_x) * 0.5 + 12)
            lit_y1 = min(gy + 4, max(py + 65, next_y + 30))
            sh_x1 = max(-30.0, (px + prev_x) * 0.5 - 8)
            sh_y1 = min(gy + 4, max(py + 70, prev_y + 35))
        else:
            lit_x1 = max(-30.0, (px + prev_x) * 0.5 - 12)
            lit_y1 = min(gy + 4, max(py + 65, prev_y + 30))
            sh_x1 = min(1110.0, (px + next_x) * 0.5 + 8)
            sh_y1 = min(gy + 4, max(py + 70, next_y + 35))
        facets.append(
            f'<polygon points="{px:.1f},{py:.1f} {lit_x1:.1f},{lit_y1:.1f} {ridge_x:.1f},{drop_y:.1f}" '
            f'fill="{lit_fill}" opacity="0.46"/>'
        )
        facets.append(
            f'<polygon points="{px:.1f},{py:.1f} {sh_x1:.1f},{sh_y1:.1f} {ridge_x:.1f},{drop_y:.1f}" '
            f'fill="#060b14" opacity="0.42"/>'
        )
        facets.append(
            f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{ridge_x:.1f}" y2="{drop_y:.1f}" '
            f'stroke="{rim_color}" stroke-width="1.2" opacity="0.38"/>'
        )
        # Subtle geological strata lines on lower slope
        for s in range(2):
            sy = py + 52 + s * 46
            if sy < gy - 18:
                sx_l = px - 38 - s * 18
                sx_r = px + 44 + s * 22
                strata.append(
                    f'<path d="M{sx_l:.1f} {sy + 8:.1f} Q{px:.1f} {sy - 6:.1f} {sx_r:.1f} {sy + 12:.1f}" '
                    f'fill="none" stroke="{strata_color}" stroke-width="0.9" opacity="0.18"/>'
                )
    mid_pts.extend([f"L1110 {gy - 92:.1f}", f"L1110 {gy + 30:.1f} Z"])
    return (
        "<g>"
        f'<path d="{" ".join(far_pts)}" fill="{far_fill}" opacity="0.78"/>'
        f'<path d="{" ".join(mid_pts)}" fill="{shadow_fill}" stroke="{rim_color}" stroke-width="1.4"/>'
        + "".join(facets)
        + "".join(strata)
        + "</g>"
    )


def _voussoir_arch_bay_svg(
    cx: float,
    floor_y: float,
    half_w: float,
    top_y: float,
    *,
    fill_wall: str = "#0b1526",
    fill_opening: str = "#060d19",
    voussoir_light: str = "#d7e0ec",
    voussoir_dark: str = "#162640",
    rim_color: str = "#ffe5a3",
    accent_color: str = "#99f6e4",
    voussoir_count: int = 9,
    rosette: bool = True,
) -> str:
    """Single pointed Islamic arch bay with alternating radial ablaq voussoirs, keystone & soffit."""
    spring_y = top_y + (floor_y - top_y) * 0.34
    arch_h = spring_y - top_y
    outer_l = cx - half_w
    outer_r = cx + half_w
    lines: list[str] = [
        # Recessed bay opening
        f'<path d="M{outer_l:.1f} {floor_y:.1f} L{outer_l:.1f} {spring_y:.1f} '
        f'Q{outer_l + half_w * 0.22:.1f} {top_y + 10:.1f} {cx:.1f} {top_y:.1f} '
        f'Q{outer_r - half_w * 0.22:.1f} {top_y + 10:.1f} {outer_r:.1f} {spring_y:.1f} '
        f'L{outer_r:.1f} {floor_y:.1f} Z" fill="{fill_opening}" stroke="{rim_color}" stroke-width="1.5"/>',
        # Inner soffit shadow lip for masonry depth
        f'<path d="M{outer_l + 9:.1f} {floor_y:.1f} L{outer_l + 9:.1f} {spring_y + 5:.1f} '
        f'Q{cx:.1f} {top_y + 18:.1f} {outer_r - 9:.1f} {spring_y + 5:.1f} '
        f'L{outer_r - 9:.1f} {floor_y:.1f} Z" fill="{fill_wall}" opacity="0.54" stroke="{accent_color}" stroke-width="0.7"/>',
    ]
    # Alternating radial stone voussoir wedges hugging the arch crown
    band_thick = max(9.0, half_w * 0.14)
    n = max(5, voussoir_count)
    for k in range(n):
        t0 = k / n
        t1 = (k + 1) / n
        ang0 = math.pi * (1.0 - t0)
        ang1 = math.pi * (1.0 - t1)
        x0i = cx + math.cos(ang0) * (half_w * 0.94)
        y0i = spring_y - math.sin(ang0) * arch_h * 0.92
        x1i = cx + math.cos(ang1) * (half_w * 0.94)
        y1i = spring_y - math.sin(ang1) * arch_h * 0.92
        x0o = cx + math.cos(ang0) * (half_w * 0.94 + band_thick)
        y0o = spring_y - math.sin(ang0) * (arch_h * 0.92 + band_thick * 0.92)
        x1o = cx + math.cos(ang1) * (half_w * 0.94 + band_thick)
        y1o = spring_y - math.sin(ang1) * (arch_h * 0.92 + band_thick * 0.92)
        is_key = k == n // 2
        v_fill = rim_color if is_key else (voussoir_light if k % 2 == 0 else voussoir_dark)
        v_op = "0.86" if is_key else ("0.36" if k % 2 == 0 else "0.88")
        lines.append(
            f'<polygon points="{x0i:.1f},{y0i:.1f} {x1i:.1f},{y1i:.1f} {x1o:.1f},{y1o:.1f} {x0o:.1f},{y0o:.1f}" '
            f'fill="{v_fill}" opacity="{v_op}" stroke="{rim_color}" stroke-width="0.6"/>'
        )
    if rosette:
        for sx in (outer_l + half_w * 0.22, outer_r - half_w * 0.22):
            lines.append(
                f'<circle cx="{sx:.1f}" cy="{top_y + 10:.1f}" r="5.2" fill="none" stroke="{rim_color}" stroke-width="0.9" opacity="0.58"/>'
                f'<circle cx="{sx:.1f}" cy="{top_y + 10:.1f}" r="1.8" fill="{rim_color}" opacity="0.52"/>'
            )
    return "".join(lines)


def _crescent_hilal_svg(cx: float, cy: float, r: float = 48.0, *, glow_id: str | None = None) -> str:
    """Sculpted Ramadan hilal crescent with sunlit limb, soft earthshine & terminator relief."""
    gid = f' id="{glow_id}"' if glow_id else ""
    inner_r = r * 0.78
    return (
        "<g>"
        f'<circle{gid} cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 3.4:.1f}" fill="url(#sh-gold-aura)" opacity="0.64"/>'
        # Faint earthshine disc for realistic nocturnal depth
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.94:.1f}" fill="#14233c" stroke="#ffe5a3" stroke-width="0.6" opacity="0.34"/>'
        # Main warm luminous crescent
        f'<path d="M{cx - r * 0.14:.1f} {cy - r:.1f} A{r:.1f} {r:.1f} 0 1 0 {cx + r * 0.96:.1f} {cy + r * 0.24:.1f} '
        f'A{inner_r:.1f} {inner_r:.1f} 0 1 1 {cx - r * 0.14:.1f} {cy - r:.1f} Z" '
        f'fill="#fff3c4" stroke="#ffe5a3" stroke-width="1.0"/>'
        # Subtle bright outer sunlit limb highlight
        f'<path d="M{cx - r * 0.14:.1f} {cy - r:.1f} A{r:.1f} {r:.1f} 0 0 0 {cx + r * 0.72:.1f} {cy + r * 0.66:.1f}" '
        f'fill="none" stroke="#fffbeb" stroke-width="2.0" opacity="0.82" stroke-linecap="round"/>'
        # Delicate inner terminator bevel tint
        f'<path d="M{cx - r * 0.05:.1f} {cy - r * 0.88:.1f} A{inner_r * 1.04:.1f} {inner_r * 1.04:.1f} 0 0 0 {cx + r * 0.82:.1f} {cy + r * 0.26:.1f}" '
        f'fill="none" stroke="#f4c465" stroke-width="1.6" opacity="0.48"/>'
        "</g>"
    )


def _marble_paving_svg(floor_y: float, *, rim_color: str = "#f4c465", teal: str = "#99f6e4", base_fill: str = "#070e1b", refl_opacity: float = 0.34) -> str:
    """Grounded perspective marble courtyard floor with inlaid slab seams & soft reflection sheen."""
    lines: list[str] = [
        f'<rect x="0" y="{floor_y:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="{base_fill}"/>',
        f'<line x1="0" y1="{floor_y:.1f}" x2="1080" y2="{floor_y:.1f}" stroke="{rim_color}" stroke-width="1.5" opacity="0.72"/>',
        # Soft directional floor bounce sheen
        f'<polygon points="290,{floor_y:.1f} 790,{floor_y:.1f} 960,1094 120,1094" fill="url(#sh-reflection-fade)" opacity="{refl_opacity:.2f}"/>',
    ]
    for dx in range(-450, 490, 90):
        x_top = 540 + dx
        x_bot = 540 + dx * 1.72
        lines.append(
            f'<line x1="{x_top:.1f}" y1="{floor_y:.1f}" x2="{x_bot:.1f}" y2="1094" stroke="{rim_color}" stroke-width="0.9" opacity="0.22"/>'
        )
    for frac in (0.18, 0.40, 0.66, 0.90):
        ry = floor_y + (1094 - floor_y) * frac
        lines.append(
            f'<line x1="0" y1="{ry:.1f}" x2="1080" y2="{ry:.1f}" stroke="{teal}" stroke-width="0.85" opacity="{0.14 + frac * 0.12:.2f}"/>'
        )
    return "".join(lines)


def _whitewashed_colonnade_svg(
    *,
    arch_count: int = 5,
    top_y: float = 690.0,
    floor_y: float = 948.0,
    rim_color: str = "#ffe5a3",
    teal: str = "#99f6e4",
) -> str:
    """Whitewashed stone courtyard colonnade with ablaq voussoirs, capitals & grounded AO."""
    left_x, right_x = 96.0, 984.0
    span = (right_x - left_x) / max(1, arch_count)
    lines: list[str] = [
        "<g>",
        # Sunlit warm-slate upper parapet & backing facade (harmonized with night/dawn sky)
        f'<rect x="{left_x - 30:.1f}" y="{top_y - 34:.1f}" width="{right_x - left_x + 60:.1f}" height="{floor_y - top_y + 34:.1f}" '
        f'fill="#122136" stroke="{rim_color}" stroke-width="1.3" opacity="0.94"/>',
        f'<rect x="{left_x - 36:.1f}" y="{top_y - 48:.1f}" width="{right_x - left_x + 72:.1f}" height="20" '
        f'fill="#1e324e" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<line x1="{left_x - 36:.1f}" y1="{top_y - 47:.1f}" x2="{right_x + 36:.1f}" y2="{top_y - 47:.1f}" stroke="#fff3c4" stroke-width="1.4" opacity="0.58"/>',
    ]
    # Stepped crenellated merlons across roofline
    for mx in range(int(left_x - 24), int(right_x + 22), 34):
        lines.append(
            f'<polygon points="{mx},{top_y - 48:.1f} {mx + 12},{top_y - 63:.1f} {mx + 24},{top_y - 48:.1f}" '
            f'fill="#1d304b" stroke="#cbd5e1" stroke-width="0.95" opacity="0.86"/>'
        )
    # Recessed voussoir arches
    for i in range(arch_count):
        ax = left_x + i * span
        cx = ax + span * 0.5
        lines.append(
            _voussoir_arch_bay_svg(
                cx,
                floor_y,
                span * 0.42,
                top_y + 8,
                fill_wall="#172840",
                fill_opening="#081220",
                voussoir_light="#e2e8f0",
                voussoir_dark="#1c2f4a",
                rim_color=rim_color,
                accent_color=teal,
                voussoir_count=9,
            )
        )
    # Grounded fluted piers with plinths, sunlit right bevel, muqarnas capitals & #sh-shadow-ao
    for j in range(arch_count + 1):
        px = left_x + j * span
        lines.extend([
            f'<ellipse cx="{px:.1f}" cy="{floor_y + 2:.1f}" rx="20" ry="5.5" fill="url(#sh-shadow-ao)" opacity="0.84"/>',
            f'<rect x="{px - 11:.1f}" y="{floor_y - 16:.1f}" width="22" height="16" fill="#223552" stroke="#cbd5e1" stroke-width="1.0"/>',
            f'<rect x="{px - 7.5:.1f}" y="{top_y + 56:.1f}" width="15" height="{floor_y - top_y - 72:.1f}" fill="#1a2c47" stroke="#cbd5e1" stroke-width="1.0"/>',
            f'<line x1="{px + 6.0:.1f}" y1="{top_y + 56:.1f}" x2="{px + 6.0:.1f}" y2="{floor_y - 16:.1f}" stroke="{rim_color}" stroke-width="1.3" opacity="0.62"/>',
            f'<polygon points="{px - 13:.1f},{top_y + 38:.1f} {px + 13:.1f},{top_y + 38:.1f} {px + 8.5:.1f},{top_y + 56:.1f} {px - 8.5:.1f},{top_y + 56:.1f}" '
            f'fill="#263b5a" stroke="{rim_color}" stroke-width="1.1"/>',
        ])
    lines.append("</g>")
    return "".join(lines)


def build_beat_53_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 53 (arafat_plain): Layered desert plain, Jabal ar-Rahmah boulder ridge, summit pillar & tents."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.20)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b53", t0, dur, seed=5353, count=18, x_min=150, x_max=930, y_min=360, y_max=920, palette=("#fffbeb", "#ffe5a3", "#fde68a")
    )
    # Feathered zenith #sh-ray-soft-gold shafts starting cleanly at y=0
    rays_svg = "".join([
        '<polygon id="sh-b53-ray-0" points="465,0 615,0 740,860 340,860" fill="url(#sh-ray-soft-gold)" opacity="0.46"/>',
        '<polygon id="sh-b53-ray-1" points="295,0 415,0 490,940 165,940" fill="url(#sh-ray-soft-gold)" opacity="0.24"/>',
        '<polygon id="sh-b53-ray-2" points="650,0 775,0 915,940 595,940" fill="url(#sh-ray-soft-gold)" opacity="0.28"/>',
    ])
    # Grounded pilgrim tents with sunlit right face, shaded left face, ridge pole & flush AO
    tent_specs = [
        (82, 956, 128, 56, 0.88),
        (246, 974, 152, 66, 0.94),
        (430, 952, 118, 48, 0.80),
        (658, 954, 134, 58, 0.86),
        (816, 978, 162, 70, 0.95),
        (954, 958, 112, 48, 0.82),
    ]
    tents: list[str] = []
    for idx, (tx, ty, tw, th, op) in enumerate(tent_specs):
        hw = tw * 0.5
        tents.append(
            f'<g opacity="{op:.2f}">'
            f'<ellipse cx="{tx:.1f}" cy="{ty + 2:.1f}" rx="{hw * 1.12:.1f}" ry="8.5" fill="url(#sh-shadow-ao)" opacity="0.82"/>'
            # Shaded left slope
            f'<polygon points="{tx - hw:.1f},{ty:.1f} {tx:.1f},{ty - th:.1f} {tx - 4:.1f},{ty:.1f}" fill="#142239" stroke="#d9b469" stroke-width="0.9"/>'
            # Sunlit right slope (single upper-right key light)
            f'<polygon points="{tx - 4:.1f},{ty:.1f} {tx:.1f},{ty - th:.1f} {tx + hw:.1f},{ty:.1f}" fill="#283d5c" stroke="#ffe5a3" stroke-width="1.2"/>'
            # Warm entrance lantern slit glow
            f'<polygon points="{tx - 7:.1f},{ty:.1f} {tx:.1f},{ty - th * 0.42:.1f} {tx + 8:.1f},{ty:.1f}" fill="#f4c465" opacity="0.34"/>'
            f'<line x1="{tx:.1f}" y1="{ty - th:.1f}" x2="{tx:.1f}" y2="{ty - th - 8:.1f}" stroke="#ffe5a3" stroke-width="1.4" stroke-linecap="round"/>'
            f'<line x1="{tx - hw:.1f}" y1="{ty:.1f}" x2="{tx - hw - 14:.1f}" y2="{ty + 5:.1f}" stroke="#ffe5a3" stroke-width="0.8" opacity="0.45"/>'
            f'<line x1="{tx + hw:.1f}" y1="{ty:.1f}" x2="{tx + hw + 14:.1f}" y2="{ty + 5:.1f}" stroke="#ffe5a3" stroke-width="0.8" opacity="0.45"/>'
            "</g>"
        )
    # Distant grounded standing pilgrims near the hill foot
    distant_pilgrims = "".join([
        f'<g opacity="0.62">'
        f'<ellipse cx="{px}" cy="942" rx="11" ry="3.2" fill="url(#sh-shadow-ao)"/>'
        f'<path d="M{px - 6} 941 Q{px - 5} 916 {px} 914 Q{px + 5} 916 {px + 6} 941 Z" fill="#0d1829" stroke="#ffe5a3" stroke-width="0.7"/>'
        f'<circle cx="{px}" cy="909" r="3.4" fill="#0d1829" stroke="#ffe5a3" stroke-width="0.7"/>'
        "</g>"
        for px in (495, 520, 562, 590, 622)
    ])
    markup = f"""
          <!-- Beat 53: Plain of Arafat & Jabal ar-Rahmah — sculpted boulder hill, white pillar, feathered zenith rays & pilgrim tents -->
          <g id="sh-beat-53" opacity="0" data-pace="{pace}">
            <ellipse id="sh-b53-mercy" cx="540" cy="520" rx="400" ry="235" fill="url(#sh-gold-aura)" opacity="0.62"/>
            {rays_svg}
            {_sculpted_rock_ridge_svg(gy=942, peaks=[(185, 818), (395, 762), (540, 668), (685, 756), (905, 812)], far_fill="#08101e", shadow_fill="#0e192d", lit_fill="#263854", rim_color="#f4c465", strata_color="#fde68a", key_side="right", seed=5301)}
            <!-- Broad sculpted Jabal ar-Rahmah granite summit plateau & anchored boulder slopes (zero floating ellipses) -->
            <path d="M404 940 L432 764 L468 700 L492 658 L588 658 L614 700 L650 762 L678 940 Z" fill="#0f1b30" stroke="#f4c465" stroke-width="1.3"/>
            <polygon points="492,658 588,658 614,700 650,762 678,940 538,940 542,742" fill="#233552" opacity="0.58"/>
            <polygon points="492,658 542,742 538,940 404,940 432,764 468,700" fill="#08101e" opacity="0.52"/>
            <!-- Anchored boulder ledges embedded into the granite shoulders -->
            <path d="M446 762 L462 706 L496 688 L526 704 L518 764 Z" fill="#132138" stroke="#f4c465" stroke-width="1.0" opacity="0.92"/>
            <path d="M554 706 L588 686 L622 706 L640 764 L562 766 Z" fill="#20334f" stroke="#ffe5a3" stroke-width="1.1" opacity="0.94"/>
            <path d="M476 742 Q540 726 606 744" fill="none" stroke="#fde68a" stroke-width="0.9" opacity="0.24"/>
            <!-- Grounded stepped plinth + white Jabal ar-Rahmah summit pillar seated solidly inside the 96px plateau -->
            <ellipse cx="540" cy="660" rx="44" ry="7.5" fill="url(#sh-shadow-ao)" opacity="0.90"/>
            <rect x="506" y="644" width="68" height="16" rx="2" fill="#94a3b8" stroke="#ffe5a3" stroke-width="1.2"/>
            <rect x="518" y="632" width="44" height="13" rx="2" fill="#cbd5e1" stroke="#ffe5a3" stroke-width="1.1"/>
            <rect x="528" y="570" width="24" height="63" rx="2.5" fill="#d8e0eb" stroke="#ffe5a3" stroke-width="1.4"/>
            <rect x="528" y="570" width="10" height="63" rx="1.5" fill="#94a3b8" opacity="0.55"/>
            <rect x="524" y="564" width="32" height="7" rx="1.5" fill="#f1f5f9" stroke="#fff3c4" stroke-width="1.1"/>
            <!-- Sweeping layered desert plain drawn before tents/figures -->
            <path d="M0 1094 L0 936 Q320 912 640 932 T1080 924 L1080 1094 Z" fill="#091222" stroke="#f4c465" stroke-width="1.1"/>
            <path d="M0 1094 L0 988 Q420 966 780 990 T1080 978 L1080 1094 Z" fill="#060d18" opacity="0.84"/>
            <polygon points="340,928 740,928 910,1094 170,1094" fill="url(#sh-reflection-fade)" opacity="0.22"/>
            <path d="M120 1018 Q540 998 960 1022" fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.20"/>
            <path d="M60 1056 Q540 1038 1020 1058" fill="none" stroke="#f4c465" stroke-width="0.8" opacity="0.16"/>
            {distant_pilgrims}
            {"".join(tents)}
            {motes_svg}
            <g id="sh-b53-walk-wrap">
              <ellipse id="sh-b53-ao" cx="360" cy="{gy - 4}" rx="56" ry="10" fill="url(#sh-shadow-ao)" opacity="0.84"/>
{build_articulated_figure("sh-b53", 360, gy - 8, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b53-mercy", {{ scale: 0.92, opacity: 0.46, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: 0.80, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b53-ray-0", {{ opacity: 0.30 }}, {{ opacity: 0.62, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b53-ray-1", {{ opacity: 0.14 }}, {{ opacity: 0.36, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        f'      tl.fromTo("#sh-b53-ray-2", {{ opacity: 0.18 }}, {{ opacity: 0.42, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.32:.2f});',
        build_shadow_pulse_tweens("sh-b53-ao", t0, dur, period_s=2.20, shift_x=2.5, min_opacity=0.62, max_opacity=0.88),
        build_walking_kinematics_tweens("sh-b53", t0, dur, pace=pace, wrap_id="sh-b53-walk-wrap", start_x=-20, end_x=220, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens


def build_beat_54_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 54 (safa_marwa): Marble Mas'a gallery, Safa & Marwa granite crests, emerald markers & walker."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.00)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b54", t0, dur, seed=5454, count=14, x_min=150, x_max=930, y_min=380, y_max=920, palette=("#99f6e4", "#ccfbf1", "#ffe5a3")
    )
    # Sculpted granite hills (Safa left, Marwa right) visible through corridor ends
    safa_crest = (
        '<path d="M-20 966 L-20 790 L76 742 L152 778 L216 838 L244 966 Z" fill="#182233" stroke="#99f6e4" stroke-width="1.2" opacity="0.88"/>'
        '<polygon points="76,742 152,778 118,864 62,850" fill="#2c3e58" opacity="0.46"/>'
    )
    marwa_crest = (
        '<path d="M840 966 L878 830 L946 756 L1022 726 L1100 784 L1100 966 Z" fill="#1a2639" stroke="#ffe5a3" stroke-width="1.2" opacity="0.88"/>'
        '<polygon points="1022,726 1100,784 1030,868 972,852" fill="#324663" opacity="0.48"/>'
    )
    # Perspective marble colonnade arches with alternating voussoirs & glowing emerald markers
    gallery_bays: list[str] = []
    span = 212.0
    for i in range(4):
        cx = 222.0 + i * span
        gallery_bays.append(
            _voussoir_arch_bay_svg(
                cx,
                962,
                84,
                505,
                fill_wall="#102033",
                fill_opening="#06101c",
                voussoir_light="#cbd5e1",
                voussoir_dark="#14293d",
                rim_color="#f4c465",
                accent_color="#10b981",
                voussoir_count=9,
            )
        )
        # Glowing green-teal Sa'i marker arch band over each bay
        gallery_bays.append(
            f'<path id="sh-b54-em-{i}" d="M{cx - 94:.1f} 492 Q{cx:.1f} 396 {cx + 94:.1f} 492" '
            f'fill="none" stroke="#10b981" stroke-width="4.4" opacity="0.78" stroke-linecap="round"/>'
            f'<path d="M{cx - 94:.1f} 492 Q{cx:.1f} 396 {cx + 94:.1f} 492" '
            f'fill="none" stroke="#99f6e4" stroke-width="1.5" opacity="0.62" stroke-linecap="round"/>'
        )
    # Grounded marble pilasters with emerald inlay strips & #sh-shadow-ao
    pilasters: list[str] = []
    for j in range(5):
        px = 116.0 + j * span
        pilasters.append(
            f'<ellipse cx="{px:.1f}" cy="964" rx="22" ry="6" fill="url(#sh-shadow-ao)" opacity="0.86"/>'
            f'<rect x="{px - 14:.1f}" y="942" width="28" height="22" fill="#21344f" stroke="#f4c465" stroke-width="1.1"/>'
            f'<rect x="{px - 9.5:.1f}" y="532" width="19" height="410" fill="#152840" stroke="#cbd5e1" stroke-width="1.1"/>'
            # Glowing emerald guide strip down the face of each pier
            f'<rect x="{px - 2.2:.1f}" y="556" width="4.4" height="362" rx="2" fill="#10b981" opacity="0.66"/>'
            f'<polygon points="{px - 16:.1f},510 {px + 16:.1f},510 {px + 10:.1f},532 {px - 10:.1f},532" fill="#263c5a" stroke="#ffe5a3" stroke-width="1.2"/>'
        )
    markup = f"""
          <!-- Beat 54: Safa & Marwa Mas'a Corridor — marble voussoir gallery, granite hill crests, emerald marker arches & pilgrim -->
          <g id="sh-beat-54" opacity="0" data-pace="{pace}">
            <ellipse id="sh-b54-green" cx="540" cy="480" rx="390" ry="180" fill="url(#sh-dome-glow)" opacity="0.58"/>
            <polygon points="360,0 720,0 885,962 195,962" fill="url(#sh-ray-soft-teal)" opacity="0.34"/>
            <polygon points="480,0 600,0 660,962 420,962" fill="url(#sh-ray-soft-gold)" opacity="0.16"/>
            <!-- Backing gallery entablature wall + Safa/Marwa granite crests -->
            <rect x="82" y="454" width="916" height="510" fill="#081322" opacity="0.88"/>
            <rect x="74" y="438" width="932" height="24" fill="#14273e" stroke="#f4c465" stroke-width="1.4"/>
            <line x1="74" y1="450" x2="1006" y2="450" stroke="#10b981" stroke-width="2.0" opacity="0.72"/>
            {"".join(gallery_bays)}
            {safa_crest}
            {marwa_crest}
            {"".join(pilasters)}
            {_marble_paving_svg(962, rim_color="#f4c465", teal="#5eead4", base_fill="#07101c", refl_opacity=0.40)}
            {motes_svg}
            <g id="sh-b54-walk-wrap">
              <ellipse id="sh-b54-ao" cx="310" cy="{gy - 4}" rx="54" ry="9.5" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b54", 310, gy - 8, pose="walking", carry_lantern=False, scale=1.42, rim_color="#99f6e4")}
            </g>
          </g>"""

    em_tw = [
        f'      tl.fromTo("#sh-b54-em-{i}", {{ opacity: 0.48 }}, {{ opacity: 0.96, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.16:.2f});'
        for i in range(4)
    ]
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b54-green", {{ opacity: 0.38 }}, {{ opacity: 0.80, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *em_tw,
        build_shadow_pulse_tweens("sh-b54-ao", t0, dur, period_s=2.00, shift_x=2.2, min_opacity=0.64, max_opacity=0.88),
        build_walking_kinematics_tweens("sh-b54", t0, dur, pace=pace, wrap_id="sh-b54-walk-wrap", start_x=-24, end_x=265, carry_lantern=False),
        motes_tw,
    ])
    return markup, tweens


def build_beat_55_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 55 (ramadan_hilal): Sculpted crescent hilal, mosque dome skyline, string lights & rooftop terrace."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.30)
    rng = random.Random(5502)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b55", t0, dur, seed=5555, count=14, x_min=150, x_max=930, y_min=340, y_max=880, palette=("#fffbeb", "#ffe5a3", "#f4c465")
    )
    stars_svg = "".join([
        f'<circle id="sh-b55-st-{i}" cx="{rng.randint(70, 990)}" cy="{rng.randint(120, 480)}" r="{round(rng.uniform(1.2, 2.8), 1)}" fill="#fffbeb" opacity="0.64"/>'
        for i in range(14)
    ])
    stars_tw = [
        f'      tl.fromTo("#sh-b55-st-{i}", {{ opacity: 0.24 }}, {{ opacity: 0.94, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.18:.2f});'
        for i in range(14)
    ]
    # Catenary string-light arch draped between twin minaret shoulders
    string_bulbs: list[str] = []
    for i in range(11):
        t = i / 10.0
        bx = 212 + t * 508
        by = 540 + 4 * 96 * t * (1.0 - t)
        string_bulbs.append(
            f'<circle id="sh-b55-bulb-{i}" cx="{bx:.1f}" cy="{by:.1f}" r="4.0" fill="#fff3c4" opacity="0.88"/>'
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="11" fill="url(#sh-gold-aura)" opacity="0.34"/>'
        )
    bulb_tw = [
        f'      tl.fromTo("#sh-b55-bulb-{i}", {{ opacity: 0.56 }}, {{ opacity: 1.0, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 4) * 0.22:.2f});'
        for i in range(11)
    ]
    # Distant rooftop crenellations + parapet bays
    merlons = "".join([
        f'<polygon points="{mx},866 {mx + 14},850 {mx + 28},866" fill="#101d32" stroke="#f4c465" stroke-width="0.9" opacity="0.86"/>'
        for mx in range(84, 996, 38)
    ])
    markup = f"""
          <!-- Beat 55: Ramadan Hilal Crescent — sculpted hilal terminator relief, mosque skyline, string lights & rooftop terrace -->
          <g id="sh-beat-55" opacity="0">
            <polygon points="620,0 795,0 620,948 310,948" fill="url(#sh-ray-soft-gold)" opacity="0.28"/>
            {stars_svg}
            {_crescent_hilal_svg(695, 385, r=48.0, glow_id="sh-b55-moon-glow")}
            <!-- Distant mosque dome & twin tiered minaret skyline -->
            {build_tiered_minaret_svg(198, 946, height=445, width=32, rim_color="#f4c465", tiers=2, crescent_r=7.5)}
            {build_ribbed_dome_svg(378, 946, radius_x=118, dome_h=112, drum_h=34, fill="#0c1b30", rim_color="#ffe5a3", ribs=7, arcade_arches=5, fin_h=36)}
            {build_ribbed_dome_svg(560, 946, radius_x=64, dome_h=62, drum_h=24, fill="#0a1729", rim_color="#f4c465", ribs=5, arcade_arches=3, fin_h=22)}
            {build_tiered_minaret_svg(730, 946, height=475, width=34, rim_color="#ffe5a3", tiers=2, crescent_r=7.5)}
            <!-- String-light arch draped across skyline -->
            <path d="M212 540 Q466 732 720 540" fill="none" stroke="#d4a24a" stroke-width="1.3" opacity="0.62"/>
            {"".join(string_bulbs)}
            <!-- Rooftop parapet wall with rim-light & arched recesses -->
            <rect x="74" y="866" width="932" height="82" fill="#0c1728" stroke="#f4c465" stroke-width="1.3"/>
            <line x1="74" y1="867" x2="1006" y2="867" stroke="#fff3c4" stroke-width="1.8" opacity="0.64"/>
            {merlons}
            {"".join(_voussoir_arch_bay_svg(185 + i * 176, 948, 56, 884, fill_wall="#0f1d32", fill_opening="#060d18", rim_color="#f4c465", accent_color="#99f6e4", voussoir_count=5, rosette=False) for i in range(5))}
            {_marble_paving_svg(948, rim_color="#f4c465", teal="#99f6e4", base_fill="#070e1b", refl_opacity=0.34)}
            <ellipse cx="220" cy="956" rx="44" ry="8" fill="url(#sh-shadow-ao)" opacity="0.62"/>
            <ellipse cx="860" cy="956" rx="44" ry="8" fill="url(#sh-shadow-ao)" opacity="0.62"/>
            {_hanging_lantern_svg("sh-b55-lan-l", 220, 290, 295, 0.96)}
            {_hanging_lantern_svg("sh-b55-lan-r", 860, 290, 295, 0.96)}
            {motes_svg}
            <ellipse id="sh-b55-ao" cx="450" cy="{gy - 4}" rx="56" ry="10" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b55", 450, gy - 8, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b55-moon-glow", {{ scale: 0.90, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.82, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *stars_tw,
        *bulb_tw,
        build_pendulum_lantern_tweens("sh-b55-lan-l", t0, dur, amplitude=2.8),
        build_pendulum_lantern_tweens("sh-b55-lan-r", t0, dur, amplitude=-2.8, phase_offset=0.14),
        build_shadow_pulse_tweens("sh-b55-ao", t0, dur, period_s=2.30, shift_x=2.0, min_opacity=0.66, max_opacity=0.88),
        build_standing_gesture_tweens("sh-b55", t0, dur, gesture="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_56_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 56 (laylatul_qadr): Luminous serene sanctuary, soft y=0 shafts, gilded arch & constellation night."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.25)
    rng = random.Random(5602)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b56", t0, dur, seed=5656, count=22, x_min=150, x_max=930, y_min=280, y_max=950, palette=("#fffbeb", "#ffe5a3", "#ccfbf1")
    )
    # Constellation hairlines + twinkling stars in upper sanctuary vault
    c_pts = [(220, 210), (288, 178), (352, 224), (420, 192), (710, 186), (784, 218), (852, 176)]
    const_lines = (
        '<polyline points="220,210 288,178 352,224 420,192" fill="none" stroke="#ccfbf1" stroke-width="0.8" opacity="0.28"/>'
        '<polyline points="710,186 784,218 852,176" fill="none" stroke="#ffe5a3" stroke-width="0.8" opacity="0.28"/>'
    )
    stars_svg = "".join([
        f'<circle id="sh-b56-st-{i}" cx="{cx}" cy="{cy}" r="2.6" fill="#fffbeb" opacity="0.72"/>'
        for i, (cx, cy) in enumerate(c_pts)
    ] + [
        f'<circle id="sh-b56-st-{i + len(c_pts)}" cx="{rng.randint(80, 1000)}" cy="{rng.randint(110, 440)}" r="{round(rng.uniform(1.1, 2.5), 1)}" fill="#fffbeb" opacity="0.54"/>'
        for i in range(12)
    ])
    stars_tw = [
        f'      tl.fromTo("#sh-b56-st-{i}", {{ opacity: 0.20 }}, {{ opacity: 0.96, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.17:.2f});'
        for i in range(len(c_pts) + 12)
    ]
    # Feathered #sh-ray-soft-gold / #sh-ray-soft-teal descending shafts ALL starting at y=0 (zero blur filters!)
    shaft_specs = [
        (135, 225, 290, 80, "url(#sh-ray-soft-teal)", 0.26),
        (295, 405, 465, 240, "url(#sh-ray-soft-gold)", 0.34),
        (455, 625, 705, 375, "url(#sh-ray-soft-gold)", 0.48),
        (675, 785, 845, 615, "url(#sh-ray-soft-teal)", 0.30),
        (855, 945, 1005, 795, "url(#sh-ray-soft-gold)", 0.26),
    ]
    curtains = "".join([
        f'<polygon id="sh-b56-ray-{i}" points="{tx1},0 {tx2},0 {bx2},958 {bx1},958" fill="{grad}" opacity="{op:.2f}"/>'
        for i, (tx1, tx2, bx2, bx1, grad, op) in enumerate(shaft_specs)
    ])
    curtains_tw = [
        f'      tl.fromTo("#sh-b56-ray-{i}", {{ opacity: {max(0.12, op - 0.16):.2f}, y: -14 }}, {{ opacity: {min(0.68, op + 0.18):.2f}, y: 8, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.18:.2f});'
        for i, (_, _, _, _, _, op) in enumerate(shaft_specs)
    ]
    markup = f"""
          <!-- Beat 56: Laylatul Qadr — luminous serene night sanctuary, y=0 soft gold/teal shafts, gilded arch & kneeling devotee -->
          <g id="sh-beat-56" opacity="0">
            <ellipse cx="540" cy="460" rx="410" ry="270" fill="url(#sh-gold-aura)" opacity="0.46"/>
            {const_lines}
            {stars_svg}
            {_crescent_hilal_svg(540, 260, r=28.0, glow_id="sh-b56-crescent-glow")}
            <!-- Backing sanctuary arcade -->
            <rect x="86" y="612" width="908" height="346" fill="#060d19" opacity="0.88"/>
            {"".join(_voussoir_arch_bay_svg(186 + i * 177, 956, 72, 650, fill_wall="#0a1628", fill_opening="#050b16", voussoir_light="#d4a24a", voussoir_dark="#0d1b30", rim_color="#f4c465", accent_color="#99f6e4", voussoir_count=7) for i in range(5))}
            <!-- Grand gilded framing arch silhouette -->
            {build_islamic_arch_svg(540, 956, 365, 595, stroke="#ffe5a3", fill="none", stroke_width=2.6, opacity=0.72)}
            {curtains}
            {_marble_paving_svg(956, rim_color="#ffe5a3", teal="#ccfbf1", base_fill="#060c18", refl_opacity=0.46)}
            <ellipse cx="540" cy="968" rx="220" ry="18" fill="url(#sh-gold-aura)" opacity="0.28"/>
            {_hanging_lantern_svg("sh-b56-lan-l", 240, 310, 280, 0.90)}
            {_hanging_lantern_svg("sh-b56-lan-r", 840, 310, 280, 0.90)}
            {motes_svg}
            <ellipse id="sh-b56-ao" cx="540" cy="{gy - 4}" rx="64" ry="11" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b56", 540, gy - 8, pose="kneeling", show_arms=True, scale=1.45, rim_color="#fff3c4")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b56-crescent-glow", {{ opacity: 0.42, scale: 0.92, transformOrigin: "50% 50%" }}, {{ opacity: 0.80, scale: 1.14, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *stars_tw,
        *curtains_tw,
        build_pendulum_lantern_tweens("sh-b56-lan-l", t0, dur, amplitude=2.2),
        build_pendulum_lantern_tweens("sh-b56-lan-r", t0, dur, amplitude=-2.2, phase_offset=0.16),
        build_shadow_pulse_tweens("sh-b56-ao", t0, dur, period_s=2.25, shift_x=1.5, min_opacity=0.68, max_opacity=0.90),
        build_kneeling_devotion_tweens("sh-b56", t0, dur, sway="dua"),
        motes_tw,
    ])


def build_beat_57_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 57 (eid_dawn): Warm Fajr sunrise glow, feathered y=0 rays, festooned arches & swaying banners."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.10)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b57", t0, dur, seed=5757, count=16, x_min=160, x_max=920, y_min=360, y_max=920, palette=("#fffbeb", "#ffe5a3", "#5eead4")
    )
    # Feathered Fajr sunrise shafts starting cleanly at y=0
    rays_svg = "".join([
        '<polygon id="sh-b57-ray-0" points="420,0 660,0 820,948 260,948" fill="url(#sh-ray-soft-gold)" opacity="0.44"/>',
        '<polygon id="sh-b57-ray-1" points="180,0 320,0 440,948 80,948" fill="url(#sh-ray-soft-gold)" opacity="0.24"/>',
        '<polygon id="sh-b57-ray-2" points="760,0 900,0 1000,948 640,948" fill="url(#sh-ray-soft-teal)" opacity="0.22"/>',
    ])
    # Distant silhouette skyline domes & minarets above arcade parapet
    skyline = (
        build_ribbed_dome_svg(320, 668, radius_x=64, dome_h=58, drum_h=20, fill="#112036", rim_color="#ffe5a3", ribs=5, arcade_arches=3, fin_h=20)
        + build_tiered_minaret_svg(215, 672, height=195, width=20, rim_color="#f4c465", fill="#0f1d32", tiers=1, crescent_r=5.5)
        + build_ribbed_dome_svg(760, 668, radius_x=72, dome_h=64, drum_h=22, fill="#12223a", rim_color="#ffe5a3", ribs=5, arcade_arches=3, fin_h=22)
        + build_tiered_minaret_svg(872, 672, height=210, width=21, rim_color="#f4c465", fill="#101f36", tiers=1, crescent_r=5.5)
    )
    # Festive catenary pennant garland
    pennants = [
        f'<polygon points="{118 + i * 86},{418 + abs(4.5 - i) * 10} {156 + i * 86},{418 + abs(4.5 - i) * 10} {137 + i * 86},{460 + abs(4.5 - i) * 10}" '
        f'fill="{"#ffe5a3" if i % 3 == 0 else ("#5eead4" if i % 3 == 1 else "#fff3c4")}" opacity="0.88" stroke="#0c1729" stroke-width="0.6"/>'
        for i in range(10)
    ]
    # Vertical woven ceremonial banners flanking central portal
    banner_l = (
        '<g transform="translate(278, 526)"><g id="sh-b57-ban-l">'
        '<line x1="-22" y1="0" x2="22" y2="0" stroke="#ffe5a3" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M-18 2 L18 2 L18 118 L0 100 L-18 118 Z" fill="#0f4c54" stroke="#ffe5a3" stroke-width="1.3"/>'
        '<path d="M-11 26 L0 16 L11 26 L0 36 Z" fill="#ffe5a3" opacity="0.82"/>'
        '<circle cx="0" cy="64" r="7" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.72"/>'
        '</g></g>'
    )
    banner_r = (
        '<g transform="translate(802, 526)"><g id="sh-b57-ban-r">'
        '<line x1="-22" y1="0" x2="22" y2="0" stroke="#ffe5a3" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M-18 2 L18 2 L18 118 L0 100 L-18 118 Z" fill="#172d4a" stroke="#ffe5a3" stroke-width="1.3"/>'
        '<path d="M-11 26 L0 16 L11 26 L0 36 Z" fill="#5eead4" opacity="0.82"/>'
        '<circle cx="0" cy="64" r="7" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.72"/>'
        '</g></g>'
    )
    markup = f"""
          <!-- Beat 57: Joyous Eid Dawn — warm Fajr sunrise, y=0 rays, festooned arches, swaying banners & skyline domes -->
          <g id="sh-beat-57" opacity="0">
            <circle id="sh-b57-sun-glow" cx="540" cy="680" r="320" fill="url(#sh-gold-aura)" opacity="0.68"/>
            <circle cx="540" cy="680" r="165" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.24"/>
            <circle cx="540" cy="680" r="240" fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.16"/>
            {rays_svg}
            {skyline}
            {_whitewashed_colonnade_svg(arch_count=5, top_y=650, floor_y=948, rim_color="#ffe5a3", teal="#5eead4")}
            {build_islamic_arch_svg(540, 948, 340, 645, stroke="#ffe5a3", fill="none", stroke_width=2.2, opacity=0.58)}
            <path d="M108 416 Q540 486 972 416" fill="none" stroke="#f4c465" stroke-width="2.0" opacity="0.74"/>
            <g id="sh-b57-garland">{"".join(pennants)}</g>
            {banner_l}
            {banner_r}
            {_marble_paving_svg(948, rim_color="#ffe5a3", teal="#5eead4", base_fill="#08111f", refl_opacity=0.42)}
            {_hanging_lantern_svg("sh-b57-lan-l", 195, 290, 260, 0.95)}
            {_hanging_lantern_svg("sh-b57-lan-r", 885, 290, 260, 0.95)}
            {motes_svg}
            <ellipse id="sh-b57-ao" cx="540" cy="{gy - 4}" rx="56" ry="10" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b57", 540, gy - 8, pose="standing", show_arms=True, carry_lantern=True, scale=1.45, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b57-sun-glow", {{ scale: 0.92, opacity: 0.52, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.82, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b57-ray-0", {{ opacity: 0.28 }}, {{ opacity: 0.58, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b57-ray-1", {{ opacity: 0.14 }}, {{ opacity: 0.34, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        f'      tl.fromTo("#sh-b57-ray-2", {{ opacity: 0.12 }}, {{ opacity: 0.30, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.28:.2f});',
        f'      tl.fromTo("#sh-b57-garland", {{ y: -3, rotation: -0.6, transformOrigin: "50% 0%" }}, {{ y: 5, rotation: 0.6, transformOrigin: "50% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b57-ban-l", {{ rotation: -3.2, skewX: -2.0, transformOrigin: "50% 0%" }}, {{ rotation: 3.2, skewX: 2.0, transformOrigin: "50% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b57-ban-r", {{ rotation: 3.2, skewX: 2.0, transformOrigin: "50% 0%" }}, {{ rotation: -3.2, skewX: -2.0, transformOrigin: "50% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        build_pendulum_lantern_tweens("sh-b57-lan-l", t0, dur, amplitude=2.6),
        build_pendulum_lantern_tweens("sh-b57-lan-r", t0, dur, amplitude=-2.6, phase_offset=0.14),
        build_shadow_pulse_tweens("sh-b57-ao", t0, dur, period_s=2.10, shift_x=2.0, min_opacity=0.66, max_opacity=0.88),
        build_standing_gesture_tweens("sh-b57", t0, dur, gesture="extend", facing="right", carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens


def build_beat_58_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 58 (muzdalifah_night): Vast starlit valley plain, layered ridges, camp glows & grounded pebbles."""
    rng = random.Random(5858)
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.00)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b58", t0, dur, seed=5859, count=10, x_min=160, x_max=920, y_min=360, y_max=900, palette=("#fffbeb", "#cbd5e1", "#99f6e4")
    )
    stars_svg = "".join([
        f'<circle id="sh-b58-st-{i}" cx="{rng.randint(60, 1020)}" cy="{rng.randint(110, 620)}" '
        f'r="{round(rng.uniform(1.1, 3.1), 1)}" fill="{"#fffbeb" if i % 3 else "#ccfbf1"}" opacity="0.68"/>'
        for i in range(30)
    ])
    stars_tw = [
        f'      tl.fromTo("#sh-b58-st-{i}", {{ opacity: 0.22 }}, {{ opacity: 0.96, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.16:.2f});'
        for i in range(30)
    ]
    # Distant subtle camp lantern glows tucked along base of Hijaz ridges
    camp_specs = [(145, 892), (218, 902), (310, 886), (765, 888), (855, 896), (945, 884)]
    camps_svg = "".join([
        f'<circle id="sh-b58-camp-{i}" cx="{cx}" cy="{cy}" r="14" fill="url(#sh-gold-aura)" opacity="0.46"/>'
        f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="#fff3c4" opacity="0.88"/>'
        for i, (cx, cy) in enumerate(camp_specs)
    ])
    camps_tw = [
        f'      tl.fromTo("#sh-b58-camp-{i}", {{ opacity: 0.26 }}, {{ opacity: 0.64, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.18:.2f});'
        for i in range(len(camp_specs))
    ]
    # Grounded rounded Muzdalifah pebbles with sunlit rim + flush #sh-shadow-ao
    pebble_specs = [
        (332, gy - 8, 12, 6.5),
        (376, gy + 2, 10, 5.8),
        (428, gy - 6, 13.5, 7.2),
        (472, gy + 4, 9.5, 5.2),
        (618, gy - 5, 13, 6.8),
        (666, gy + 3, 11, 5.6),
        (718, gy - 8, 12.5, 6.4),
        (764, gy + 1, 9.8, 5.0),
    ]
    pebbles = "".join([
        f'<ellipse cx="{px:.1f}" cy="{py + ry * 0.72:.1f}" rx="{rx * 1.28:.1f}" ry="{ry * 0.56:.1f}" fill="url(#sh-shadow-ao)" opacity="0.86"/>'
        f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#1a273d" stroke="#94a3b8" stroke-width="0.9"/>'
        f'<path d="M{px - rx * 0.58:.1f} {py - ry * 0.26:.1f} Q{px:.1f} {py - ry * 0.85:.1f} {px + rx * 0.62:.1f} {py - ry * 0.15:.1f}" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.58"/>'
        for px, py, rx, ry in pebble_specs
    ])
    markup = f"""
          <!-- Beat 58: Night at Muzdalifah — vast starlit valley plain, layered ridges, distant camp glows, pebbles & resting pilgrim -->
          <g id="sh-beat-58" opacity="0">
            <polygon points="340,0 740,0 820,960 260,960" fill="url(#sh-ray-soft-teal)" opacity="0.18"/>
            <ellipse cx="540" cy="790" rx="340" ry="175" fill="url(#sh-gold-aura)" opacity="0.30"/>
            <polyline points="250,260 328,224 415,255 480,210" fill="none" stroke="#99f6e4" stroke-width="0.7" opacity="0.22"/>
            {stars_svg}
            {_sculpted_rock_ridge_svg(gy=936, peaks=[(155, 764), (370, 718), (610, 752), (825, 710), (985, 748)], far_fill="#060c18", shadow_fill="#0a1324", lit_fill="#1e2d47", rim_color="#94a3b8", strata_color="#cbd5e1", key_side="right", seed=5801)}
            <!-- Vast starlit valley plain drawn before camps, pebbles & pilgrim -->
            <path d="M0 1094 L0 888 Q360 854 720 884 T1080 870 L1080 1094 Z" fill="#070e1c" stroke="#475569" stroke-width="1.0"/>
            <path d="M0 1094 L0 976 Q420 948 760 978 T1080 960 L1080 1094 Z" fill="#050a14" opacity="0.88"/>
            <path d="M90 1018 Q540 996 990 1022" fill="none" stroke="#94a3b8" stroke-width="0.8" opacity="0.16"/>
            {camps_svg}
            <!-- Subtle woven resting mat seated flush under pilgrim -->
            <ellipse cx="540" cy="{gy - 2}" rx="86" ry="13" fill="url(#sh-shadow-ao)" opacity="0.88"/>
            <polygon points="484,{gy - 12} 596,{gy - 12} 612,{gy - 2} 468,{gy - 2}" fill="#14233b" stroke="#f4c465" stroke-width="1.0" opacity="0.88"/>
            {pebbles}
            {motes_svg}
            <ellipse id="sh-b58-ao" cx="540" cy="{gy - 5}" rx="56" ry="9.5" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b58", 540, gy - 10, pose="kneeling", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        *stars_tw,
        *camps_tw,
        build_shadow_pulse_tweens("sh-b58-ao", t0, dur, period_s=2.25, shift_x=1.5, min_opacity=0.68, max_opacity=0.90),
        build_kneeling_devotion_tweens("sh-b58", t0, dur, sway="dua"),
        motes_tw,
    ])


def build_beat_59_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 59 (hira_summit): Basalt cliffs of Jabal an-Nur, arched cave opening, Makkah valley lights & y=0 revelation shaft."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.30)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b59", t0, dur, seed=5959, count=16, x_min=520, x_max=840, y_min=360, y_max=900, palette=("#fffbeb", "#ffe5a3", "#ccfbf1")
    )
    # Makkah valley twinkling lantern cluster nestled deep below the left escarpment
    valley_specs = [
        (115, 868, 2.6), (158, 884, 2.2), (205, 858, 2.8), (242, 892, 2.0),
        (288, 874, 2.7), (326, 902, 2.1), (368, 882, 2.5), (412, 896, 2.2),
        (455, 876, 2.4), (178, 906, 1.9), (264, 908, 2.2), (344, 866, 2.3),
    ]
    valley_lights = "".join([
        f'<circle cx="{vx}" cy="{vy}" r="10" fill="url(#sh-gold-aura)" opacity="0.34"/>'
        f'<circle id="sh-b59-vl-{i}" cx="{vx}" cy="{vy}" r="{vr}" fill="#ffe5a3" opacity="0.78"/>'
        for i, (vx, vy, vr) in enumerate(valley_specs)
    ])
    valley_tw = [
        f'      tl.fromTo("#sh-b59-vl-{i}", {{ opacity: 0.28 }}, {{ opacity: 0.96, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.14:.2f});'
        for i in range(len(valley_specs))
    ]
    markup = f"""
          <!-- Beat 59: Summit of Jabal an-Nur (Cave of Hira) — basalt cliffs, Makkah valley cluster & luminous first-revelation shaft -->
          <g id="sh-beat-59" opacity="0">
            <!-- Feathered first-revelation beam descending from y=0 onto the cave arch -->
            <polygon id="sh-b59-beam-gold" points="610,0 795,0 855,912 525,912" fill="url(#sh-ray-soft-gold)" opacity="0.50"/>
            <polygon points="565,0 665,0 640,860 440,860" fill="url(#sh-ray-soft-teal)" opacity="0.18"/>
            <ellipse id="sh-b59-cave-glow" cx="695" cy="790" rx="205" ry="155" fill="url(#sh-gold-aura)" opacity="0.64"/>
            <!-- Distant Makkah valley depth silhouette behind cliff shoulder -->
            <path d="M-20 940 L-20 845 Q180 822 380 852 T610 838 L610 940 Z" fill="#08101e" opacity="0.88"/>
            <polygon points="80,842 465,842 525,940 20,940" fill="url(#sh-reflection-fade)" opacity="0.18"/>
            {valley_lights}
            <!-- Dramatic sculpted basalt massif of Jabal an-Nur -->
            {_sculpted_rock_ridge_svg(gy=956, peaks=[(445, 738), (578, 598), (705, 535), (868, 598), (1025, 682)], far_fill="#070d19", shadow_fill="#0c1526", lit_fill="#253652", rim_color="#f4c465", strata_color="#fde68a", key_side="right", seed=5902)}
            <!-- Framed arched Cave of Hira opening with fractured basalt overhang lips -->
            <ellipse cx="695" cy="918" rx="108" ry="16" fill="url(#sh-shadow-ao)" opacity="0.88"/>
            <path d="M582 918 L592 786 Q632 694 695 686 Q764 694 798 788 L810 918 Z" fill="#101b30" stroke="#ffe5a3" stroke-width="2.0"/>
            <path d="M608 918 L616 798 Q646 720 695 714 Q748 720 774 800 L784 918 Z" fill="#1d2c46" opacity="0.78" stroke="#f4c465" stroke-width="1.2"/>
            <path d="M636 918 C636 756 754 756 754 918 Z" fill="#2c3a52" opacity="0.54"/>
            <polygon points="622,918 768,918 825,1094 565,1094" fill="url(#sh-reflection-fade)" opacity="0.28"/>
            <!-- Grounded foreground basalt summit ledge -->
            <path d="M0 1094 L0 936 Q280 902 520 924 Q740 906 1080 918 L1080 1094 Z" fill="#09111f" stroke="#f4c465" stroke-width="1.2"/>
            <path d="M40 982 Q360 956 680 978" fill="none" stroke="#fde68a" stroke-width="0.9" opacity="0.20"/>
            <!-- Small grounded basalt rocks on ledge -->
            <ellipse cx="290" cy="952" rx="34" ry="8" fill="url(#sh-shadow-ao)" opacity="0.86"/>
            <path d="M262 952 L274 926 L306 928 L318 952 Z" fill="#142238" stroke="#f4c465" stroke-width="1.0"/>
            <ellipse cx="892" cy="948" rx="40" ry="9" fill="url(#sh-shadow-ao)" opacity="0.86"/>
            <path d="M858 948 L874 918 L912 922 L926 948 Z" fill="#1c2c46" stroke="#ffe5a3" stroke-width="1.0"/>
            {motes_svg}
            <ellipse id="sh-b59-ao" cx="475" cy="{gy - 8}" rx="56" ry="10" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b59", 475, gy - 14, pose="standing", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b59-beam-gold", {{ opacity: 0.34 }}, {{ opacity: 0.66, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b59-cave-glow", {{ scale: 0.90, opacity: 0.44, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.80, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *valley_tw,
        build_shadow_pulse_tweens("sh-b59-ao", t0, dur, period_s=2.30, shift_x=2.0, min_opacity=0.66, max_opacity=0.90),
        build_standing_gesture_tweens("sh-b59", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_60_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 60 (quba_courtyard): Whitewashed voussoir colonnade, bright sunlit domes, marble sheen & ablution basin."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.20)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b60", t0, dur, seed=6060, count=14, x_min=200, x_max=880, y_min=440, y_max=920, palette=("#ccfbf1", "#ffe5a3", "#fffbeb")
    )
    ripples = "".join([
        f'<ellipse id="sh-b60-rip-{i}" cx="540" cy="982" rx="{142 + i * 26}" ry="{16 + i * 4.5}" fill="none" stroke="#99f6e4" stroke-width="1.9" opacity="0.68"/>'
        for i in range(2)
    ])
    markup = f"""
          <!-- Beat 60: Masjid Quba Courtyard — whitewashed voussoir colonnade, sunlit dawn domes, marble paving sheen & ablution basin -->
          <g id="sh-beat-60" opacity="0">
            <ellipse id="sh-b60-dawn" cx="540" cy="610" rx="400" ry="230" fill="url(#sh-gold-aura)" opacity="0.58"/>
            <polygon points="480,0 740,0 820,948 310,948" fill="url(#sh-ray-soft-gold)" opacity="0.34"/>
            <polygon points="280,0 440,0 470,948 180,948" fill="url(#sh-ray-soft-teal)" opacity="0.20"/>
            <!-- Flanking sunlit whitewashed side domes + central main ribbed dome -->
            {build_ribbed_dome_svg(325, 708, radius_x=74, dome_h=72, drum_h=24, fill="#223654", rim_color="#ffe5a3", ribs=5, arcade_arches=3, fin_h=24)}
            {build_ribbed_dome_svg(540, 718, radius_x=118, dome_h=128, drum_h=34, fill="#283e5e", rim_color="#fff3c4", ribs=7, arcade_arches=5, fin_h=38)}
            {build_ribbed_dome_svg(755, 708, radius_x=74, dome_h=72, drum_h=24, fill="#223654", rim_color="#ffe5a3", ribs=5, arcade_arches=3, fin_h=24)}
            <!-- Tiered minaret right -->
            {build_tiered_minaret_svg(890, 948, height=492, width=30, rim_color="#ffe5a3", fill="#1c2f4a", tiers=2, crescent_r=7.5)}
            {_whitewashed_colonnade_svg(arch_count=5, top_y=692, floor_y=948, rim_color="#ffe5a3", teal="#99f6e4")}
            {_marble_paving_svg(948, rim_color="#ffe5a3", teal="#99f6e4", base_fill="#0a1626", refl_opacity=0.44)}
            <!-- Grounded marble ablution basin with #sh-shadow-ao rim & animated water ripples -->
            <ellipse cx="540" cy="990" rx="198" ry="28" fill="url(#sh-shadow-ao)" opacity="0.88"/>
            <ellipse cx="540" cy="986" rx="188" ry="26" fill="#1e324e" stroke="#e2e8f0" stroke-width="1.6"/>
            <ellipse cx="540" cy="982" rx="174" ry="22" fill="url(#sh-sea-emerald)" stroke="#99f6e4" stroke-width="1.4"/>
            <ellipse cx="540" cy="982" rx="145" ry="15" fill="url(#sh-reflection-fade)" opacity="0.34"/>
            {ripples}
            {motes_svg}
            <ellipse id="sh-b60-ao" cx="540" cy="{gy - 6}" rx="56" ry="9.5" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b60", 540, gy - 10, pose="kneeling", show_arms=True, scale=1.40, rim_color="#99f6e4")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b60-dawn", {{ opacity: 0.42 }}, {{ opacity: 0.72, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_ripple_rings_tweens("sh-b60", t0, dur, count=2, ideal_step=2.00, max_scale=1.28),
        build_shadow_pulse_tweens("sh-b60-ao", t0, dur, period_s=2.20, shift_x=1.5, min_opacity=0.68, max_opacity=0.90),
        build_kneeling_devotion_tweens("sh-b60", t0, dur, sway="dua"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_61_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 61 (badr_horizon): Sweeping historic dune ridge, crescent horizon glow, fluttering banners & walker."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.15)
    w_step, w_reps = capped_cycle(dur, 1.35)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b61", t0, dur, seed=6161, count=18, x_min=130, x_max=950, y_min=360, y_max=930, palette=("#fffbeb", "#ffe5a3", "#f4c465")
    )
    # 3 feathered #sh-ray-soft-gold celestial shafts starting cleanly at y=0 (zero blur filter!)
    beam_specs = [(230, 320, 385, 190, 0.30), (485, 585, 650, 445, 0.42), (735, 830, 895, 695, 0.32)]
    beams = "".join([
        f'<polygon id="sh-b61-p-{i}" points="{tx1},0 {tx2},0 {bx2},916 {bx1},916" fill="url(#sh-ray-soft-gold)" opacity="{op:.2f}"/>'
        for i, (tx1, tx2, bx2, bx1, op) in enumerate(beam_specs)
    ])
    beams_tw = [
        f'      tl.fromTo("#sh-b61-p-{i}", {{ opacity: {max(0.16, op - 0.14):.2f} }}, {{ opacity: {min(0.68, op + 0.22):.2f}, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.20:.2f});'
        for i, (_, _, _, _, op) in enumerate(beam_specs)
    ]
    # Grounded historical woven banners with cloth-wave animation anchored at hoist edge
    banner_specs = [
        (232, 744, 152, "#13293d", "#ffe5a3", 0.0),
        (594, 712, 178, "#0f3d44", "#fff3c4", 0.22),
        (828, 754, 146, "#1f2e47", "#f4c465", 0.40),
    ]
    banners_svg: list[str] = []
    banners_tw: list[str] = []
    for i, (bx, by, pole_h, b_fill, b_trim, phase) in enumerate(banner_specs):
        banners_svg.append(
            f'<g>'
            f'<ellipse cx="{bx}" cy="{by + pole_h:.1f}" rx="18" ry="5" fill="url(#sh-shadow-ao)" opacity="0.86"/>'
            f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{by + pole_h}" stroke="#cbd5e1" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="{bx}" cy="{by - 4}" r="4.5" fill="#ffe5a3"/>'
            f'<g transform="translate({bx + 1}, {by + 6})">'
            f'<path id="sh-b61-ban-{i}" d="M0 0 Q30 -10 62 4 Q84 12 104 6 L88 26 L104 44 Q74 52 44 38 Q22 30 0 42 Z" '
            f'fill="{b_fill}" stroke="{b_trim}" stroke-width="1.3" opacity="0.92"/>'
            f'</g></g>'
        )
        banners_tw.append(
            f'      tl.fromTo("#sh-b61-ban-{i}", {{ scaleX: 0.90, skewY: -3.0, transformOrigin: "0% 50%" }}, '
            f'{{ scaleX: 1.08, skewY: 3.6, transformOrigin: "0% 50%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + phase:.2f});'
        )
    markup = f"""
          <!-- Beat 61: Pre-Dawn Ridge of Badr — sweeping dunes, crescent horizon glow, fluttering woven banners & walker -->
          <g id="sh-beat-61" opacity="0" data-pace="{pace}">
            <ellipse id="sh-b61-horizon-glow" cx="540" cy="760" rx="430" ry="195" fill="url(#sh-gold-aura)" opacity="0.58"/>
            {_crescent_hilal_svg(790, 315, r=30.0, glow_id="sh-b61-crescent-glow")}
            {beams}
            <!-- Sweeping layered desert dune ridges (far + mid with backlit crests) -->
            <path d="M-20 935 L-20 822 Q240 742 540 792 T1100 764 L1100 935 Z" fill="#0b1526" stroke="#f4c465" stroke-width="1.1" opacity="0.86"/>
            <path d="M-20 946 L-20 860 Q310 796 640 848 T1100 818 L1100 946 Z" fill="#101d32" stroke="#ffe5a3" stroke-width="1.6"/>
            <path d="M120 858 Q410 818 680 854" fill="none" stroke="#fde68a" stroke-width="0.9" opacity="0.24"/>
            {"".join(banners_svg)}
            <!-- Sweeping grounded foreground dune shelf -->
            <path d="M0 1094 L0 908 Q300 868 580 912 T1080 886 L1080 1094 Z" fill="#091221" stroke="#f4c465" stroke-width="1.3"/>
            <polygon points="180,896 900,896 980,1094 100,1094" fill="url(#sh-reflection-fade)" opacity="0.22"/>
            <path d="M80 996 Q520 968 990 998" fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.20"/>
            <path d="M40 1044 Q520 1020 1040 1046" fill="none" stroke="#f4c465" stroke-width="0.8" opacity="0.14"/>
            {motes_svg}
            <g id="sh-b61-walk-wrap">
              <ellipse id="sh-b61-ao" cx="340" cy="{gy - 4}" rx="56" ry="10" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b61", 340, gy - 8, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b61-horizon-glow", {{ opacity: 0.42 }}, {{ opacity: 0.74, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b61-crescent-glow", {{ opacity: 0.44, scale: 0.92, transformOrigin: "50% 50%" }}, {{ opacity: 0.78, scale: 1.12, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *beams_tw,
        *banners_tw,
        build_shadow_pulse_tweens("sh-b61-ao", t0, dur, period_s=2.15, shift_x=2.4, min_opacity=0.64, max_opacity=0.88),
        build_walking_kinematics_tweens("sh-b61", t0, dur, pace=pace, wrap_id="sh-b61-walk-wrap", start_x=-24, end_x=245, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens


def build_beat_62_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 62 (uhud_valley): Monumental faceted Mount Uhud granite massif at dusk with palms & witness."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.35)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b62", t0, dur, seed=6262, count=14, x_min=160, x_max=920, y_min=480, y_max=930
    )
    markup = f"""
          <!-- Beat 62: Mount Uhud Sanctuary Valley — faceted rose-amber granite massif, valley palms & witness -->
          <g id="sh-beat-62" opacity="0">
            <ellipse id="sh-b62-rim" cx="540" cy="640" rx="440" ry="205" fill="url(#sh-ember-glow)" opacity="0.52"/>
            {build_layered_mountain_ridge_svg(gy=950, peaks=[(180, 620), (380, 645), (560, 505), (760, 610), (940, 570)], fill_far="#0a0f1d", fill_mid="#101524", rim_color="#f4c465", ridge_light="#fdba74")}
            {build_sculpted_tree_svg(820, 945, trunk_h=160, trunk_w=14, canopy_r=78, rim_color="#f4c465")}
            <path d="M0 1094 L0 945 Q540 915 1080 945 L1080 1094 Z" fill="#070c17" stroke="#f4c465" stroke-width="1.2"/>
            {motes_svg}
{build_articulated_figure("sh-b62", 420, gy - 8, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b62-rim", {{ opacity: 0.34 }}, {{ opacity: 0.68, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_standing_gesture_tweens("sh-b62", t0, dur, gesture="heart", facing="right"),
        motes_tw,
    ])
    return markup, tweens
