"""Ten richly detailed, physics-driven Quranic Parables & Metaphors scenes (Beats 63-72).

- Beat 63 (good_tree_roots): Subterranean golden root pulse beneath a swaying fruit-laden cosmic tree & witness
- Beat 64 (niche_lamp): Fluted Mishkat arch enclosing swinging crystal globe & flickering radiant olive-oil star-lamp
- Beat 65 (barren_rock_rain): Wind-tilted silver downpour streaks + granite boulder impact splash ripples & terrace witness
- Beat 66 (seed_seven_ears): Single golden stalk multiplying into 7 swaying luminous wheat ears crowned with motes
- Beat 67 (two_seas_barrier): Contrasting sapphire & turquoise wave swells meeting without mixing across pearl Barzakh veil
- Beat 68 (mountain_humility): Towering fractured granite crest shimmering beneath volumetric Quranic Nur shaft & witness
- Beat 69 (bee_meadow): Wildflower valley under hexagonal golden honeycomb lattice, woven flight bees & glowing pollen
- Beat 70 (ant_valley): Warm terraced sandstone canyon with arches & mindful biomechanical traveler
- Beat 71 (iron_anvil_sparks): Glowing hearth anvil rising with dynamic spark fountains & heartfelt witness
- Beat 72 (ship_sailing_calm): Coupled pitching/heaving crescent dhow gliding over moonlit waves with billowing sail
"""

from __future__ import annotations

import random

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import (
    build_floating_motes,
    build_islamic_arch_svg,
    build_kneeling_devotion_tweens,
    build_rain_sheet_tweens,
    build_ripple_rings_tweens,
    build_shadow_pulse_tweens,
    build_spray_burst_tweens,
    build_standing_gesture_tweens,
    build_vessel_buoyancy_tweens,
    build_walking_kinematics_tweens,
    capped_cycle,
    finite_repeat,
)
from src.hyperframes_reel.scenery import (
    build_foliage_puff_path,
    build_layered_dhow_svg,
)


def build_beat_63_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 63 (good_tree_roots): Monumental ancient tree with gnarled boughs, 28 multi-lobed puffs, drifting leaves & golden deep roots."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.20)
    l_step, l_reps = capped_cycle(dur, 1.50)
    sw_step, sw_reps = capped_cycle(dur, 3.00)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b63", t0, dur, seed=6363, count=14, x_min=300, x_max=820, y_min=380, y_max=900
    )

    # 28 organic multi-lobed Bezier foliage clusters across 3 depth tiers centered around (560, 565)
    foliage_specs = [
        # Tier 0: Deep outer shadow clusters
        (360, 622, 56, 36, -18, "#163532", 0.90, 0),
        (415, 558, 62, 40, -10, "#14302d", 0.90, 0),
        (492, 502, 72, 44, -6, "#163532", 0.92, 0),
        (564, 488, 78, 46, 0, "#14302d", 0.94, 0),
        (642, 506, 70, 42, 8, "#163532", 0.92, 0),
        (714, 556, 62, 38, 12, "#14302d", 0.90, 0),
        (760, 626, 54, 34, 20, "#163532", 0.90, 0),
        (418, 668, 52, 32, -8, "#14302d", 0.88, 0),
        (696, 664, 52, 32, 8, "#14302d", 0.88, 0),
        (560, 672, 66, 34, 0, "#122b29", 0.86, 0),
        # Tier 1: Mid teal-olive foliage masses
        (388, 608, 46, 30, -12, "#244c44", 0.92, 1),
        (456, 544, 52, 34, -8, "#295449", 0.94, 1),
        (522, 496, 56, 36, -3, "#244c44", 0.95, 1),
        (596, 498, 58, 36, 4, "#295449", 0.95, 1),
        (672, 542, 52, 34, 10, "#244c44", 0.94, 1),
        (736, 606, 46, 30, 15, "#295449", 0.92, 1),
        (476, 624, 54, 34, -4, "#21453e", 0.92, 1),
        (560, 590, 64, 38, 0, "#275146", 0.94, 1),
        (648, 622, 52, 32, 5, "#21453e", 0.92, 1),
        # Tier 2: Upper golden-sunlit olive rim highlights
        (444, 526, 38, 22, -10, "#5e7d5e", 0.72, 2),
        (518, 480, 44, 24, -4, "#6f8d65", 0.76, 2),
        (578, 474, 48, 26, 2, "#879c68", 0.78, 2),
        (642, 492, 42, 22, 8, "#6f8d65", 0.74, 2),
        (706, 544, 36, 20, 14, "#5e7d5e", 0.70, 2),
        (554, 564, 44, 24, 0, "#4f725a", 0.75, 2),
        (488, 594, 34, 20, -6, "#5e7d5e", 0.68, 2),
        (626, 592, 34, 20, 6, "#5e7d5e", 0.68, 2),
        (556, 470, 36, 20, 0, "#fff3c4", 0.44, 2),
    ]
    foliage_svg: list[str] = []
    foliage_tweens: list[str] = []
    for i, (cx, cy, rx, ry, rot, fill, op, tier) in enumerate(foliage_specs):
        stroke_attr = (
            ' stroke="#f4c465" stroke-width="1.2" stroke-opacity="0.34"'
            if tier == 2
            else ' stroke="#112725" stroke-width="1.0"'
        )
        foliage_svg.append(
            f'<g transform="translate({cx}, {cy}) rotate({rot})">'
            f'<path id="sh-b63-foliage-{i}" d="{build_foliage_puff_path(rx, ry)}" '
            f'fill="{fill}" opacity="{op}"{stroke_attr}/></g>'
        )
        s_amt = 1.025 + (i % 3) * 0.008
        drift_x = 1.5 + (i % 4) * 0.6 if tier == 2 else 1.2 + (i % 3) * 0.4
        rot_w = 1.6 + (i % 3) * 0.5
        delay = (i * 0.09) % 1.4
        tw_dur = sw_step + (i % 4) * 0.25
        foliage_tweens.append(
            f'      tl.fromTo("#sh-b63-foliage-{i}", '
            f'{{ x: {-drift_x:.1f}, rotation: {-rot_w:.1f}, scale: 0.985, transformOrigin: "50% 50%" }}, '
            f'{{ x: {drift_x:.1f}, rotation: {rot_w:.1f}, scale: {s_amt:.3f}, transformOrigin: "50% 50%", '
            f'duration: {tw_dur:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )

    # 18 drifting botanical leaves catching celestial amber light
    leaves_svg: list[str] = []
    leaves_tweens: list[str] = []
    for i in range(18):
        lx = 370 + (i * 41) % 380
        ly = 490 + ((i * 59) % 190)
        lrot = (i * 37) % 360
        lcol = "#fff3c4" if i % 4 == 0 else ("#99b882" if i % 2 == 0 else "#4f7d69")
        leaves_svg.append(
            f'<g transform="translate({lx}, {ly}) rotate({lrot})">'
            f'<path id="sh-b63-leaf-{i}" d="M0 -8 C4 -3 4 3 0 8 C-4 3 -4 -3 0 -8 Z" '
            f'fill="{lcol}" opacity="{0.65 if i % 4 else 0.85}"/></g>'
        )
        leaves_tweens.append(
            f'      tl.fromTo("#sh-b63-leaf-{i}", {{ x: -4, y: -3, rotation: -8, transformOrigin: "50% 50%" }}, '
            f'{{ x: 4, y: 4, rotation: 8, transformOrigin: "50% 50%", duration: {l_step + (i % 4) * 0.25:.2f}, '
            f'repeat: {l_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.14:.2f});'
        )

    # 8 glowing celestial canopy fruits ("tu'ti ukulaha kulla hin")
    fruit_coords = [
        (430, 588), (484, 526), (546, 488), (618, 514),
        (686, 566), (470, 636), (576, 616), (656, 634),
    ]
    stars = [
        f'<g transform="translate({fx}, {fy})"><circle id="sh-b63-fr-{i}" cx="0" cy="0" r="6.2" fill="#ffe5a3" opacity="0.86"/></g>'
        for i, (fx, fy) in enumerate(fruit_coords)
    ]
    stars_tw = [
        f'      tl.fromTo("#sh-b63-fr-{i}", {{ opacity: 0.42, scale: 0.85, transformOrigin: "50% 50%" }}, '
        f'{{ opacity: 0.98, scale: 1.25, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 4) * 0.16:.2f});'
        for i in range(len(fruit_coords))
    ]

    # Deep sinuous root lattice spanning earth mound (y=948..1088)
    root_paths = [
        ("M532 950 C505 972 456 992 406 1018 C368 1038 342 1058 320 1076", 4.6, "#f4c465"),
        ("M542 954 C520 982 488 1012 458 1038 C432 1060 408 1076 382 1088", 4.0, "#ffe5a3"),
        ("M554 956 C546 990 528 1024 510 1052 C498 1070 486 1082 474 1090", 3.6, "#f4c465"),
        ("M564 958 C562 994 562 1032 560 1064 C558 1078 556 1086 554 1092", 4.8, "#fff3c4"),
        ("M574 956 C586 988 606 1022 622 1050 C634 1070 644 1082 652 1090", 3.6, "#f4c465"),
        ("M584 954 C612 982 646 1010 676 1036 C704 1058 728 1074 752 1086", 4.0, "#ffe5a3"),
        ("M594 950 C628 972 678 992 728 1016 C766 1036 792 1056 814 1074", 4.6, "#f4c465"),
    ]
    sub_root_paths = [
        ("M456 992 C432 996 410 1002 386 1000", 1.8),
        ("M406 1018 C392 1036 378 1050 356 1058", 1.8),
        ("M488 1012 C474 1028 456 1038 436 1044", 1.6),
        ("M528 1024 C514 1042 496 1054 476 1062", 1.5),
        ("M562 1032 C542 1050 526 1064 508 1074", 1.7),
        ("M562 1032 C580 1050 598 1064 616 1074", 1.7),
        ("M606 1022 C622 1038 640 1050 658 1058", 1.5),
        ("M646 1010 C668 1022 692 1030 714 1034", 1.6),
        ("M678 992 C704 996 728 1000 752 998", 1.8),
        ("M728 1016 C746 1032 764 1044 784 1052", 1.8),
        ("M368 1038 C354 1048 338 1052 322 1050", 1.4),
        ("M766 1036 C782 1046 798 1050 816 1048", 1.4),
    ]
    roots_svg = [
        f'<path id="sh-b63-root-{i}" d="{rp}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="0.88" pathLength="100" stroke-dasharray="100" stroke-dashoffset="0"/>'
        for i, (rp, sw, col) in enumerate(root_paths)
    ] + [
        f'<path id="sh-b63-subroot-{i}" d="{sp}" fill="none" stroke="#f4c465" stroke-width="{sw}" stroke-linecap="round" opacity="0.56" pathLength="100" stroke-dasharray="100" stroke-dashoffset="0"/>'
        for i, (sp, sw) in enumerate(sub_root_paths)
    ]
    root_tip_coords = [(320, 1076), (382, 1088), (474, 1090), (554, 1092), (652, 1090), (752, 1086), (814, 1074)]
    root_tips_svg = [
        f'<g transform="translate({tx}, {ty})"><circle id="sh-b63-rtip-{i}" cx="0" cy="0" r="4.2" fill="#ffe5a3" opacity="0.82"/></g>'
        for i, (tx, ty) in enumerate(root_tip_coords)
    ]
    roots_tw = [
        f'      tl.fromTo("#sh-b63-root-{i}", {{ strokeDashoffset: 95, opacity: 0.2 }}, {{ strokeDashoffset: 0, opacity: 0.90, duration: {min(1.10, dur * 0.45):.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.08 + i * 0.06:.2f});'
        for i in range(len(root_paths))
    ] + [
        f'      tl.fromTo("#sh-b63-subroot-{i}", {{ strokeDashoffset: 95, opacity: 0.15 }}, {{ strokeDashoffset: 0, opacity: 0.62, duration: {min(0.95, dur * 0.40):.2f}, ease: "power2.out", immediateRender: false }}, {t0 + 0.20 + (i % 5) * 0.05:.2f});'
        for i in range(len(sub_root_paths))
    ] + [
        f'      tl.fromTo("#sh-b63-rtip-{i}", {{ opacity: 0.35, scale: 0.80, transformOrigin: "50% 50%" }}, {{ opacity: 0.95, scale: 1.35, transformOrigin: "50% 50%", duration: {l_step:.2f}, repeat: {l_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.22 + (i % 4) * 0.12:.2f});'
        for i in range(len(root_tip_coords))
    ]

    markup = f"""
          <!-- Beat 63: Goodly Tree Parable (Asluha Thabit) — Ancient Sculpted Olive Canopy & Deep Golden Root Network -->
          <g id="sh-beat-63" opacity="0">
            <!-- Warm celestial canopy aura & vertical light halo -->
            <ellipse cx="560" cy="575" rx="345" ry="230" fill="url(#sh-gold-aura)" opacity="0.54"/>
            <ellipse cx="560" cy="555" rx="220" ry="155" fill="#fff3c4" opacity="0.10"/>

            <!-- Sculpted subterranean earth terrace gently tapering down to stage ground -->
            <path d="M275 {gy:.1f} Q315 954 410 948 Q560 942 710 948 Q805 954 845 {gy:.1f} L845 1094 L275 1094 Z"
                  fill="#070e1c" stroke="#f4c465" stroke-width="1.5" opacity="0.96"/>
            <path d="M325 996 Q560 982 795 996 M305 1038 Q560 1024 815 1038"
                  fill="none" stroke="#f4c465" stroke-width="0.9" stroke-dasharray="6 10" opacity="0.28"/>

            {"".join(roots_svg)}
            {"".join(root_tips_svg)}

            <!-- Gnarled Trunk, Spreading Primary Boughs & Secondary Tapering Twigs -->
            <g id="sh-b63-tree-trunk">
              <path d="M518 954
                       C525 928 532 894 536 854
                       C539 814 533 770 526 734
                       C508 706 474 684 440 656
                       L410 622 L422 612 L462 646
                       C496 672 522 694 534 714
                       C536 692 544 670 554 646
                       L548 594 L560 584 L570 644
                       C580 670 594 694 606 712
                       C624 692 652 668 684 644
                       L720 608 L732 618 L694 658
                       C660 688 626 712 606 738
                       C596 774 590 818 592 858
                       C595 896 604 928 614 954 Z"
                    fill="#141e2e" stroke="#f4c465" stroke-width="2.0" stroke-linejoin="round"/>
              <!-- Organic gnarly bark striations & hollow detail -->
              <path d="M548 934 Q544 868 552 802 Q554 762 544 728
                       M574 938 Q568 872 576 806 Q576 766 588 730
                       M560 886 Q555 840 562 794"
                    fill="none" stroke="#f4c465" stroke-width="1.2" opacity="0.46"/>
              <!-- Sunward golden trunk rim-light -->
              <path d="M594 948 C589 896 586 842 590 784 C592 752 602 728 616 706"
                    fill="none" stroke="#fff3c4" stroke-width="1.8" opacity="0.46"/>
              <!-- 9 Secondary tapering twigs reaching into the canopy puffs -->
              <path d="M440 656 Q408 634 378 608 M462 646 Q452 608 446 574 M498 672 Q486 626 488 584 M548 594 Q522 554 510 518 M560 584 Q562 544 568 504 M570 644 Q602 592 618 542 M624 692 Q646 632 666 584 M684 644 Q698 598 710 564 M694 658 Q726 636 756 616"
                    fill="none" stroke="#1b2a40" stroke-width="4.2" stroke-linecap="round"/>
            </g>

            <!-- Luminous Canopy Crown (28 organic puffs + twinkling fruits + botanical leaves) -->
            <g id="sh-b63-crown">
              {"".join(foliage_svg)}
              {"".join(stars)}
              {"".join(leaves_svg)}
            </g>

            {motes_svg}
{build_articulated_figure("sh-b63", 195, gy - 12, pose="standing", show_arms=True, scale=1.38, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b63-crown", {{ skewX: -1.4, transformOrigin: "50% 100%" }}, {{ skewX: 1.5, transformOrigin: "50% 100%", duration: {sw_step:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *foliage_tweens,
        *leaves_tweens,
        *stars_tw,
        *roots_tw,
        build_standing_gesture_tweens("sh-b63", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])


def build_beat_64_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 64 (niche_lamp): Carved Mishkat niche with voussoirs/arabesque recess, crystal Zujajah globe, brass chains, oil flame & witness."""
    import math as _math
    gy = STAGE_GROUND_Y
    floor_y = 955.0
    b_step, b_reps = capped_cycle(dur, 1.95)
    f_step, f_reps = capped_cycle(dur, 0.78)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b64", t0, dur, seed=6464, count=18, x_min=360, x_max=720, y_min=390, y_max=900, palette=("#fffbeb", "#ffe5a3", "#ccfbf1"), rise=46.0
    )

    # Radial alternating ablaq voussoir blocks framing the pointed Mishkat arch (cx=540, spring=555, crown=330)
    def _arch_pt(t: float, side: str) -> tuple[float, float, float, float]:
        if side == "L":
            p0, p1, p2, p3 = (345.0, 565.0), (345.0, 412.0), (435.0, 332.0), (540.0, 330.0)
        else:
            p0, p1, p2, p3 = (540.0, 330.0), (645.0, 332.0), (735.0, 412.0), (735.0, 565.0)
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        dx = 3 * u**2 * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
        dy = 3 * u**2 * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
        mag = max(1e-6, _math.hypot(dx, dy))
        return x, y, dy / mag, -dx / mag

    samples = [_arch_pt(k / 7.0, "L") for k in range(7)] + [_arch_pt(k / 7.0, "R") for k in range(8)]
    voussoirs: list[str] = []
    for i in range(len(samples) - 1):
        x0, y0, nx0, ny0 = samples[i]
        x1, y1, nx1, ny1 = samples[i + 1]
        is_key = i in (6, 7)
        depth = 42.0 if is_key else (34.0 if i % 2 == 0 else 28.0)
        fill = "#24344f" if is_key else ("#16243d" if i % 2 == 0 else "#1c2d4b")
        stroke = "#fff3c4" if is_key else "#f4c465"
        voussoirs.append(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {x1 + nx1 * depth:.1f},{y1 + ny1 * depth:.1f} {x0 + nx0 * depth:.1f},{y0 + ny0 * depth:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.15" stroke-opacity="{0.82 if is_key else 0.48}"/>'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#ffe5a3" stroke-width="2.0" opacity="0.72"/>'
        )

    # Vertical coursed ashlar jamb blocks framing left & right edges of the Mishkat niche
    jambs: list[str] = []
    for idx, (y0, y1) in enumerate(((565, 636), (636, 708), (708, 780), (780, 852), (852, 926))):
        wl = 36 if idx % 2 == 0 else 44
        wr = 44 if idx % 2 == 0 else 36
        fl = "#132037" if idx % 2 == 0 else "#182843"
        fr = "#162540" if idx % 2 == 0 else "#1b2e4d"
        jambs.append(
            f'<rect x="{345 - wl}" y="{y0 + 1}" width="{wl}" height="{y1 - y0 - 2}" fill="{fl}" stroke="#f4c465" stroke-width="0.9" stroke-opacity="0.34"/>'
            f'<line x1="345" y1="{y0 + 2}" x2="345" y2="{y1 - 2}" stroke="#ffe5a3" stroke-width="2.0" opacity="0.74"/>'
            f'<rect x="735" y="{y0 + 1}" width="{wr}" height="{y1 - y0 - 2}" fill="{fr}" stroke="#f4c465" stroke-width="0.9" stroke-opacity="0.34"/>'
            f'<line x1="735" y1="{y0 + 2}" x2="735" y2="{y1 - 2}" stroke="#ffe5a3" stroke-width="2.0" opacity="0.74"/>'
        )

    # Subtle coursed limestone wall mortar joints + flanking decorative wall panel lines
    wall_lines: list[str] = []
    for row_i, wy in enumerate(range(340, 940, 66)):
        wall_lines.append(f'<line x1="0" y1="{wy}" x2="1080" y2="{wy}" stroke="#334155" stroke-width="0.9" opacity="0.28"/>')
        off = 45 if row_i % 2 == 0 else 95
        for wx in range(off, 1080, 110):
            if 320 < wx < 760 and wy > 330:
                continue
            wall_lines.append(f'<line x1="{wx}" y1="{wy - 66}" x2="{wx}" y2="{wy}" stroke="#273449" stroke-width="0.8" opacity="0.24"/>')

    # Geometric arabesque rosette tracery inlaid inside the upper Mishkat recess
    arabesque_ribs = "".join(
        f'<line x1="540" y1="346" x2="{540 + _math.sin(_math.radians(deg)) * 185:.1f}" y2="{346 + _math.cos(_math.radians(deg)) * 165:.1f}" '
        f'stroke="#f4c465" stroke-width="0.9" opacity="0.22"/>'
        for deg in (-64, -44, -24, 0, 24, 44, 64)
    )

    # Perspective patterned marble floor tiles
    floor_tiles: list[str] = [
        f'<line x1="0" y1="{fy}" x2="1080" y2="{fy}" stroke="#f4c465" stroke-width="0.9" opacity="0.22"/>'
        for fy in (984, 1018, 1056)
    ]
    for dx in range(-480, 560, 120):
        floor_tiles.append(
            f'<line x1="{540 + dx}" y1="{floor_y:.1f}" x2="{540 + dx * 1.55:.1f}" y2="1094" stroke="#f4c465" stroke-width="0.85" opacity="0.18"/>'
        )

    markup = f"""
          <!-- Beat 64: Niche & Radiant Glass Lamp (Ayat an-Nur) — carved Mishkat arch, crystal Zujajah globe & oil flame -->
          <g id="sh-beat-64" opacity="0">
            <defs>
              <radialGradient id="sh-b64-glass" cx="42%" cy="38%" r="58%">
                <stop offset="0%" stop-color="#fffbeb" stop-opacity="0.34"/>
                <stop offset="48%" stop-color="#99f6e4" stop-opacity="0.14"/>
                <stop offset="86%" stop-color="#0e2238" stop-opacity="0.58"/>
                <stop offset="100%" stop-color="#ccfbf1" stop-opacity="0.46"/>
              </radialGradient>
            </defs>

            <!-- Enclosed carved limestone sanctuary wall with flanking blind recessed arches -->
            <rect x="0" y="255" width="1080" height="{floor_y - 255:.1f}" fill="#080f1d"/>
            {"".join(wall_lines)}
            {build_islamic_arch_svg(160, 910, 96, 360, stroke="#f4c465", fill="#0a1426", stroke_width=1.4, opacity=0.34)}
            {build_islamic_arch_svg(920, 910, 96, 360, stroke="#f4c465", fill="#0a1426", stroke_width=1.4, opacity=0.34)}

            <!-- Pulsing concentric Nur aura across sanctuary wall + feathered downward light wash -->
            <circle id="sh-b64-aura" cx="540" cy="645" r="345" fill="url(#sh-gold-aura)" opacity="0.72"/>
            <circle id="sh-b64-halo-ring" cx="540" cy="645" r="195" fill="none" stroke="#ffe5a3" stroke-width="1.6" stroke-dasharray="12 10" opacity="0.36"/>
            <polygon points="365,610 715,610 855,1094 225,1094" fill="url(#sh-ray-soft-gold)" opacity="0.32"/>

            <!-- Deep recessed Mishkat niche interior with subtle arabesque scalloped shell ribs -->
            <path d="M345 926 L345 565 C345 412 435 332 540 330 C645 332 735 412 735 565 L735 926 Z"
                  fill="#0b1426" stroke="#f4c465" stroke-width="2.0"/>
            <ellipse cx="540" cy="645" rx="185" ry="240" fill="url(#sh-gold-aura)" opacity="0.54"/>
            <ellipse cx="540" cy="648" rx="120" ry="120" fill="url(#sh-dome-glow)" opacity="0.30"/>
            {arabesque_ribs}
            <!-- Subtle geometric 8-point rosette halo medallion centered behind the lamp -->
            <g transform="translate(540, 648)" opacity="0.24">
              <rect x="-112" y="-112" width="224" height="224" fill="none" stroke="#ffe5a3" stroke-width="1.1"/>
              <rect x="-112" y="-112" width="224" height="224" transform="rotate(45)" fill="none" stroke="#ffe5a3" stroke-width="1.1"/>
              <circle cx="0" cy="0" r="128" fill="none" stroke="#99f6e4" stroke-width="1.0" stroke-dasharray="8 8"/>
            </g>

            <!-- Carved ashlar stone jambs & radial ablaq arch voussoirs + keystone -->
            {"".join(jambs)}
            {"".join(voussoirs)}
            <!-- Beveled stone Mishkat niche sill ledge -->
            <polygon points="312,926 768,926 784,946 296,946" fill="#1b2c47" stroke="#ffe5a3" stroke-width="1.3"/>
            <rect x="296" y="946" width="488" height="10" fill="#0d182b" stroke="#f4c465" stroke-width="1.0"/>

            <!-- Ceiling brass mounting rosette anchored flush to niche apex keystone -->
            <path d="M522 330 L558 330 L548 342 L532 342 Z" fill="#d4a24a" stroke="#fff3c4" stroke-width="1.2"/>

            <!-- Gently swaying crystal Zujajah glass globe, triple brass chains & glowing olive-oil flame vessel -->
            <g id="sh-b64-pend">
              <!-- Central chain rod + scalloped brass crown collar + twin filigree side suspension chains -->
              <line x1="540" y1="340" x2="540" y2="532" stroke="#ffe5a3" stroke-width="2.4" stroke-dasharray="6 3"/>
              <path d="M526 532 L554 532 L560 546 L520 546 Z" fill="#b45309" stroke="#fff3c4" stroke-width="1.3"/>
              <line x1="528" y1="546" x2="480" y2="588" stroke="#f4c465" stroke-width="1.8" stroke-dasharray="5 3"/>
              <line x1="552" y1="546" x2="600" y2="588" stroke="#f4c465" stroke-width="1.8" stroke-dasharray="5 3"/>
              <circle cx="480" cy="588" r="4.2" fill="#ffe5a3"/>
              <circle cx="600" cy="588" r="4.2" fill="#ffe5a3"/>
              <!-- Brass upper rim collar ring around glass neck -->
              <ellipse cx="540" cy="574" rx="34" ry="8" fill="#1f1708" stroke="#ffe5a3" stroke-width="2.0"/>

              <!-- Crystal Zujajah glass globe with layered refraction arcs -->
              <circle cx="540" cy="648" r="82" fill="url(#sh-b64-glass)" stroke="#ccfbf1" stroke-width="2.6" opacity="0.96"/>
              <circle cx="540" cy="648" r="76" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.44"/>
              <!-- Upper-left primary & lower-right secondary glass refraction arcs -->
              <path d="M484 612 A64 64 0 0 1 536 582" fill="none" stroke="#ffffff" stroke-width="4.2" stroke-linecap="round" opacity="0.46"/>
              <path d="M494 622 A52 52 0 0 1 524 596" fill="none" stroke="#ccfbf1" stroke-width="2.0" stroke-linecap="round" opacity="0.54"/>
              <path d="M558 710 A64 64 0 0 0 604 662" fill="none" stroke="#ffe5a3" stroke-width="2.4" stroke-linecap="round" opacity="0.44"/>

              <!-- Radiant 8-point Kawkab Durri pearly star glow radiating behind flame -->
              <g id="sh-b64-star">
                <circle cx="540" cy="644" r="48" fill="url(#sh-gold-aura)" opacity="0.88"/>
                <path d="M540 582 L549 633 L600 644 L549 655 L540 706 L531 655 L480 644 L531 633 Z" fill="#ffe5a3" opacity="0.88"/>
                <path d="M540 604 L545 639 L580 644 L545 649 L540 684 L535 649 L500 644 L535 639 Z" fill="#fffbeb" opacity="0.94"/>
              </g>

              <!-- Glowing golden olive-oil vessel suspended inside glass globe -->
              <path d="M510 664 Q540 698 570 664 Z" fill="#92400e" stroke="#ffe5a3" stroke-width="1.6"/>
              <ellipse cx="540" cy="664" rx="30" ry="6.2" fill="#f59e0b" stroke="#fffbeb" stroke-width="1.2" opacity="0.92"/>
              <line x1="540" y1="654" x2="540" y2="664" stroke="#1e293b" stroke-width="2.4" stroke-linecap="round"/>

              <!-- Multi-zone flickering teardrop olive-oil flame -->
              <g id="sh-b64-flame">
                <path d="M540 602 C558 626 558 650 540 658 C522 650 522 626 540 602 Z" fill="#f97316" opacity="0.86"/>
                <path d="M540 612 C552 630 552 648 540 656 C528 648 528 630 540 612 Z" fill="#fde047" opacity="0.94"/>
                <path d="M540 626 C546 636 546 648 540 653 C534 648 534 636 540 626 Z" fill="#fffbeb"/>
              </g>

              <!-- Lower brass finial collar & hanging teardrop pendant -->
              <path d="M524 726 L556 726 L546 740 L534 740 Z" fill="#b45309" stroke="#ffe5a3" stroke-width="1.3"/>
              <circle cx="540" cy="748" r="5.5" fill="#d4a24a" stroke="#fff3c4" stroke-width="1.0"/>
              <path d="M536 753 L544 753 L540 768 Z" fill="#ffe5a3"/>
            </g>

            {motes_svg}

            <!-- Patterned marble sanctuary floor & pulsing warm lamp bounce wash -->
            <rect x="0" y="{floor_y:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="#070e1c" stroke="#f4c465" stroke-width="1.1" stroke-opacity="0.34"/>
            {"".join(floor_tiles)}
            <ellipse id="sh-b64-floor-bounce" cx="540" cy="1008" rx="285" ry="48" fill="url(#sh-gold-aura)" opacity="0.46"/>

            <!-- Witness cast shadow sweeping LEFT away from glowing Mishkat niche + contact AO -->
            <polygon id="sh-b64-cast-shadow" points="232,1054 288,1054 96,1090 28,1082" fill="#02050c" opacity="0.64"/>
            <ellipse cx="260" cy="{gy - 6}" rx="56" ry="11" fill="url(#sh-shadow-ao)" opacity="0.82"/>
{build_articulated_figure("sh-b64", 260, gy - 8, pose="standing", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b64-aura", {{ scale: 0.90, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.88, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b64-halo-ring", {{ scale: 0.92, opacity: 0.24, rotation: -6, transformOrigin: "50% 50%" }}, {{ scale: 1.10, opacity: 0.52, rotation: 6, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b64-floor-bounce", {{ scaleX: 0.90, opacity: 0.34, transformOrigin: "50% 50%" }}, {{ scaleX: 1.12, opacity: 0.58, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b64-pend", {{ rotation: -3.5, transformOrigin: shLocalOrigin("#sh-b64-pend", 540, 330) }}, {{ rotation: 3.5, transformOrigin: shLocalOrigin("#sh-b64-pend", 540, 330), duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b64-star", {{ scale: 0.86, opacity: 0.78, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 1.0, transformOrigin: "50% 50%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b64-flame", {{ scaleY: 0.88, skewX: -2.0, transformOrigin: "50% 100%" }}, {{ scaleY: 1.16, skewX: 2.5, transformOrigin: "50% 100%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b64-cast-shadow", t0, dur, period_s=3.90, shift_x=3.5, min_opacity=0.48, max_opacity=0.72, skew_deg=1.8),
        build_standing_gesture_tweens("sh-b64", t0, dur, gesture="heart", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_65_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 65 (barren_rock_rain): Faceted wet granite outcrop, 2-plane rain sheets & crest splash arcs."""
    rng = random.Random(6565)
    gy = STAGE_GROUND_Y
    rain_count = 28
    spray_count = 10
    sheen_step, sheen_reps = capped_cycle(dur, 1.65)
    runoff_step, runoff_reps = capped_cycle(dur, 1.25)

    # 2-plane wind-tilted rain streaks (even = far plane thinner/dimmer, odd = near plane crisp/bright)
    rain_svg: list[str] = []
    for i in range(rain_count):
        is_near = (i % 2) == 1
        rx = rng.randint(80, 1020)
        ry = rng.randint(180, 845)
        length = rng.randint(42, 56) if is_near else rng.randint(26, 36)
        dx = -int(round(length * 0.24))
        stroke = "#ccfbf1" if is_near else "#99f6e4"
        sw = 2.0 if is_near else 1.15
        op = 0.66 if is_near else 0.34
        rain_svg.append(
            f'<line id="sh-b65-rain-{i}" x1="{rx}" y1="{ry}" x2="{rx + dx}" y2="{ry + length}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
        )

    # Crown splash impact ripples along the wet granite crest
    splashes = [
        f'<ellipse id="sh-b65-rip-{i}" cx="{470 + i * 102}" cy="{744 - (i % 2) * 14}" rx="32" ry="7.5" fill="none" stroke="#ccfbf1" stroke-width="1.5" opacity="0.62"/>'
        for i in range(3)
    ]

    # Ballistic splash spray droplets erupting along the rock crest impacts
    spray_origins = [
        (468, 744), (492, 740), (528, 728), (558, 722), (586, 720),
        (618, 726), (648, 734), (674, 742), (702, 754), (542, 726),
    ]
    spray_svg = [
        f'<g transform="translate({sx}, {sy})">'
        f'<path id="sh-b65-spray-{i}" d="M0 -3.2 Q2.2 0 0 2.4 Q-2.2 0 0 -3.2 Z" '
        f'fill="#ccfbf1" opacity="0.82"/></g>'
        for i, (sx, sy) in enumerate(spray_origins[:spray_count])
    ]

    # Subtle tapered translucent water rivulets running down the wet granite face (zero dashed strokes)
    runoff_paths = [
        "M492 752 C487 796 476 842 464 892 C458 918 452 940 446 958 L449 958 C456 938 463 916 469 890 C481 840 490 796 494 752 Z",
        "M574 734 C570 784 562 838 555 888 C550 918 546 942 542 958 L546 958 C551 940 556 916 560 886 C567 836 574 784 577 734 Z",
        "M648 746 C653 792 661 842 668 892 C672 918 677 940 682 958 L686 958 C680 938 676 916 672 890 C665 840 656 790 651 746 Z",
        "M712 778 C722 818 735 860 746 902 C752 926 758 944 763 958 L766 958 C760 942 755 922 749 898 C738 856 726 816 715 778 Z",
    ]
    runoff_svg = [
        f'<path id="sh-b65-runoff-{i}" d="{rp}" fill="#ccfbf1" opacity="{0.22 if i in (1, 2) else 0.14}"/>'
        for i, rp in enumerate(runoff_paths)
    ]
    runoff_tw = [
        f'      tl.fromTo("#sh-b65-runoff-{i}", {{ opacity: 0.08 }}, '
        f'{{ opacity: {0.30 if i in (1, 2) else 0.22}, duration: {runoff_step + i * 0.14:.2f}, '
        f'repeat: {runoff_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.18:.2f});'
        for i in range(len(runoff_paths))
    ]

    markup = f"""
          <!-- Beat 65: Cleansing Rain on Granite — faceted wet rock, 2-plane rain sheets & splash arcs -->
          <g id="sh-beat-65" opacity="0">
            <defs>
              <radialGradient id="sh-b65-puddle-grad" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#ccfbf1" stop-opacity="0.22"/>
                <stop offset="48%" stop-color="#2dd4bf" stop-opacity="0.09"/>
                <stop offset="100%" stop-color="#07101c" stop-opacity="0"/>
              </radialGradient>
            </defs>
            <!-- Wide feathered moonlight cloud-break glow extending cleanly from y=0 behind the moon -->
            <polygon points="520,0 960,0 905,945 315,945" fill="url(#sh-ray-soft-teal)" opacity="0.20"/>
            <ellipse cx="730" cy="340" rx="235" ry="140" fill="url(#sh-ray-soft-teal)" opacity="0.22"/>
            <circle cx="730" cy="322" r="38" fill="#e6fffa" opacity="0.16"/>
            <circle cx="730" cy="322" r="19" fill="#f0fdfa" opacity="0.32"/>

            <!-- Distant misty rain horizon ridge -->
            <path d="M0 955 Q190 885 385 918 Q640 875 885 908 L1080 882 L1080 980 L0 980 Z"
                  fill="#0b1526" opacity="0.72"/>

            <!-- Wet stone terrace ground -->
            <path d="M0 1094 L0 952 Q540 924 1080 952 L1080 1094 Z" fill="#07101c"/>
            <path d="M0 954 Q540 926 1080 954" fill="none" stroke="#5eead4" stroke-width="1.2" opacity="0.28"/>
            <!-- Soft feathered terrace puddle reflections catching upper-right moonlight -->
            <ellipse cx="445" cy="996" rx="115" ry="16" fill="url(#sh-b65-puddle-grad)"/>
            <ellipse cx="760" cy="1008" rx="135" ry="18" fill="url(#sh-b65-puddle-grad)"/>

            <!-- Leftward rock cast shadow & base ambient-occlusion ellipse -->
            <polygon id="sh-b65-rock-cast" points="355,952 575,968 235,1008 95,976"
                     fill="#02050c" opacity="0.62"/>
            <ellipse cx="575" cy="962" rx="265" ry="30" fill="url(#sh-shadow-ao)"/>

            <!-- Multi-faceted wet granite outcrop (dark left shadow face, #ccfbf1 right specular rim) -->
            <g id="sh-b65-rock">
              <!-- Outer silhouette mass -->
              <path d="M350 960 L388 852 L456 752 L566 716 L678 738 L768 814 L826 960 Z"
                    fill="#0d1727" stroke="#5eead4" stroke-width="1.4" stroke-linejoin="round"/>
              <!-- Deep shadow left planes (facing away from key light) -->
              <polygon points="350,960 388,852 466,872 448,960" fill="#070d18"/>
              <polygon points="388,852 456,752 520,790 466,872" fill="#0b1322"/>
              <polygon points="448,960 466,872 560,842 548,960" fill="#0d1728"/>
              <!-- Mid cool slate planes -->
              <polygon points="456,752 566,716 584,782 520,790" fill="#17273e"/>
              <polygon points="520,790 584,782 560,842 466,872" fill="#132136"/>
              <polygon points="548,960 560,842 668,856 676,960" fill="#122034"/>
              <!-- Lit upper-right specular granite faces -->
              <polygon points="566,716 678,738 648,798 584,782" fill="#233b56"/>
              <polygon points="584,782 648,798 668,856 560,842" fill="#1d334c"/>
              <polygon points="678,738 768,814 724,864 648,798" fill="#294563"/>
              <polygon points="648,798 724,864 748,960 668,856" fill="#1c3149"/>
              <polygon points="768,814 826,960 748,960 724,864" fill="#16293f"/>
              <!-- Animated wet specular sheen on upper-right crest facet -->
              <polygon id="sh-b65-sheen" points="566,716 678,738 724,812 648,798 584,782"
                       fill="#ccfbf1" opacity="0.16"/>
              <!-- Glistening right-edge rim & ridge fracture highlights -->
              <path d="M566 716 L678 738 L768 814 L824 956"
                    fill="none" stroke="#ccfbf1" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>
              <path d="M456 752 L566 716 M584 782 L648 798 L724 864 M560 842 L668 856"
                    fill="none" stroke="#99f6e4" stroke-width="1.35" opacity="0.46"/>
              {"".join(runoff_svg)}
            </g>

            {"".join(splashes)}
            {"".join(spray_svg)}

            <!-- Grounded witness contact AO & leftward cast shadow -->
            <ellipse cx="280" cy="{gy - 6:.1f}" rx="56" ry="12" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b65-fig-cast" points="282,{gy - 8:.1f} 274,{gy - 2:.1f} 122,{gy + 16:.1f} 142,{gy + 4:.1f}"
                     fill="#02050c" opacity="0.60"/>

            {"".join(rain_svg)}
{build_articulated_figure("sh-b65", 280, gy - 8, pose="standing", show_arms=True, scale=1.40, rim_color="#ccfbf1")}
          </g>"""

    return markup, "\n".join([
        build_rain_sheet_tweens("sh-b65", t0, dur, count=rain_count, fall_y=155.0, slant_x=-36.0, period_s=0.88),
        build_spray_burst_tweens("sh-b65", t0, dur, count=spray_count, lift_y=-34.0, spread_x=28.0, period_s=1.05),
        build_ripple_rings_tweens("sh-b65", t0, dur, count=3, ideal_step=1.10, max_scale=1.65),
        f'      tl.fromTo("#sh-b65-sheen", {{ opacity: 0.08 }}, {{ opacity: 0.28, duration: {sheen_step:.2f}, repeat: {sheen_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *runoff_tw,
        build_shadow_pulse_tweens("sh-b65-rock-cast", t0, dur, period_s=2.80, shift_x=2.0, min_opacity=0.48, max_opacity=0.68, skew_deg=1.0),
        build_standing_gesture_tweens("sh-b65", t0, dur, gesture="gaze", facing="right"),
    ])


def build_beat_66_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 66 (seed_seven_ears): Single golden seed multiplying into 7 swaying wheat ears + barakah sparks."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.00)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b66", t0, dur, seed=6666, count=14, x_min=360, x_max=720, y_min=360, y_max=780
    )
    ears = []
    ears_tw = []
    for i in range(7):
        angle = -36 + i * 12
        ears.append(
            f'<g transform="translate(540, 860) rotate({angle})">'
            f'<g id="sh-b66-ear-{i}">'
            f'<line x1="0" y1="0" x2="0" y2="-230" stroke="#f4c465" stroke-width="2.8"/>'
            f'<ellipse cx="0" cy="-240" rx="16" ry="42" fill="#ffe5a3" stroke="#fffbeb" stroke-width="1.0" opacity="0.88"/>'
            f"</g></g>"
        )
        ears_tw.append(
            f'      tl.fromTo("#sh-b66-ear-{i}", {{ scaleY: 0.72, transformOrigin: shLocalOrigin("#sh-b66-ear-{i}", 0, 0) }}, {{ scaleY: 1.06, transformOrigin: shLocalOrigin("#sh-b66-ear-{i}", 0, 0), duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.10:.2f});'
        )
    markup = f"""
          <!-- Beat 66: Seven Ears of Barakah (Al-Baqarah 2:261) — one seed blooming into 7 golden wheat ears -->
          <g id="sh-beat-66" opacity="0">
            <circle cx="540" cy="650" r="260" fill="url(#sh-gold-aura)" opacity="0.58"/>
            {"".join(ears)}
            {motes_svg}
            <path d="M0 1094 L0 940 Q540 905 1080 940 L1080 1094 Z" fill="#08101c"/>
{build_articulated_figure("sh-b66", 310, gy - 8, pose="kneeling", show_arms=True, scale=1.38, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([*ears_tw, build_kneeling_devotion_tweens("sh-b66", t0, dur, sway="dua"), motes_tw])


def build_beat_67_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 67 (two_seas_barrier): Dual sapphire/emerald swells meeting across #sh-barzakh-veil + grounded promontory."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.15)
    f_step, f_reps = capped_cycle(dur, 2.65)
    spray_count = 10
    motes_svg, motes_tw = build_floating_motes(
        "sh-b67", t0, dur, seed=6767, count=14, x_min=490, x_max=590, y_min=360, y_max=960, palette=("#fffbeb", "#99f6e4")
    )

    # Spray/mist droplets lifting right along the colliding convergence ridge
    spray_origins = [
        (522, 898), (532, 886), (540, 880), (548, 886), (558, 898),
        (528, 912), (538, 902), (544, 904), (552, 916), (540, 892),
    ]
    spray_svg = [
        f'<g transform="translate({sx}, {sy})">'
        f'<circle id="sh-b67-spray-{i}" cx="0" cy="0" r="{3.2 if i % 2 == 0 else 2.4}" '
        f'fill="{"#e0f2fe" if i % 2 == 0 else "#ccfbf1"}" opacity="0.80"/></g>'
        for i, (sx, sy) in enumerate(spray_origins[:spray_count])
    ]

    markup = f"""
          <!-- Beat 67: Meeting of Two Seas (Maraja al-Bahrayn) — colliding sapphire/emerald swells & Barzakh veil -->
          <g id="sh-beat-67" opacity="0">
            <defs>
              <linearGradient id="sh-b67-veil-fade" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#000000"/>
                <stop offset="28%" stop-color="#ffffff"/>
                <stop offset="100%" stop-color="#ffffff"/>
              </linearGradient>
              <mask id="sh-b67-veil-mask" maskUnits="userSpaceOnUse" x="430" y="0" width="220" height="1094">
                <rect x="430" y="0" width="220" height="1094" fill="url(#sh-b67-veil-fade)"/>
              </mask>
            </defs>
            <!-- Overhead zenith pearl key light at (540, 320) -->
            <ellipse cx="540" cy="340" rx="260" ry="185" fill="url(#sh-gold-aura)" opacity="0.26"/>
            <polygon points="445,0 635,0 660,920 420,920" fill="url(#sh-ray-soft-teal)" opacity="0.24"/>

            <!-- Back depth-layered colliding swells -->
            <path id="sh-b67-sea-l-far" d="M-24 888 Q120 862 280 886 T534 880 L534 1094 L-24 1094 Z"
                  fill="url(#sh-sea-sapphire)" opacity="0.78" stroke="#93c5fd" stroke-width="1.2"/>
            <path id="sh-b67-sea-r-far" d="M546 880 Q700 860 860 886 T1104 888 L1104 1094 L546 1094 Z"
                  fill="url(#sh-sea-emerald)" opacity="0.78" stroke="#5eead4" stroke-width="1.2"/>

            <!-- Foreground colliding swells (sapphire left vs emerald right) -->
            <path id="sh-b67-sea-l" d="M-24 918 Q135 882 325 916 Q445 936 535 894 L535 1094 L-24 1094 Z"
                  fill="url(#sh-sea-sapphire)" stroke="#93c5fd" stroke-width="2.1"/>
            <path d="M12 918 Q135 892 315 924 Q435 944 526 908" fill="none" stroke="#dbeafe" stroke-width="1.0" opacity="0.34"/>
            <path id="sh-b67-sea-r" d="M545 894 Q635 936 755 916 Q945 882 1104 918 L1104 1094 L545 1094 Z"
                  fill="url(#sh-sea-emerald)" stroke="#5eead4" stroke-width="2.1"/>
            <path d="M554 908 Q645 944 765 924 Q945 892 1068 918" fill="none" stroke="#ccfbf1" stroke-width="1.0" opacity="0.34"/>

            <!-- Gradient Barzakh veil masked to dissolve smoothly upward into the sky (zero feGaussianBlur) -->
            <g mask="url(#sh-b67-veil-mask)">
              <rect id="sh-b67-barzakh" x="456" y="0" width="168" height="1094" fill="url(#sh-barzakh-veil)" opacity="0.72"/>
              <rect id="sh-b67-barzakh-core" x="518" y="0" width="44" height="1094" fill="url(#sh-barzakh-veil)" opacity="0.88"/>
              <line x1="540" y1="0" x2="540" y2="1088" stroke="#fffbeb" stroke-width="1.8" opacity="0.78"/>
            </g>

            <!-- Foaming convergence ridge where the two swells meet -->
            <g id="sh-b67-foam">
              <path d="M526 904 Q518 890 532 886 Q540 874 548 886 Q562 890 554 904 Q540 916 526 904 Z"
                    fill="#e0f2fe" opacity="0.54"/>
              <path d="M532 908 L530 1084 M548 908 L550 1084" fill="none" stroke="#ccfbf1" stroke-width="1.2"
                    stroke-dasharray="10 14" opacity="0.46"/>
              <ellipse cx="540" cy="908" rx="34" ry="8" fill="#f0fdfa" opacity="0.42"/>
              <ellipse cx="540" cy="932" rx="22" ry="5" fill="#ccfbf1" opacity="0.28"/>
            </g>

            {"".join(spray_svg)}
            {motes_svg}

            <!-- Faceted coastal stone promontory (left) grounding witness sh-b67 -->
            <g id="sh-b67-promontory">
              <!-- Dark submerged shadow & base AO where rock meets sapphire sea -->
              <ellipse cx="448" cy="1072" rx="88" ry="22" fill="url(#sh-shadow-ao)"/>
              <!-- Main promontory silhouette with flat terrace under feet at y=1038 -->
              <path d="M0 1094 L0 1016 L124 1020 L256 1030 L422 1034 L452 1044 L478 1068 L496 1094 Z"
                    fill="#081120" stroke="#93c5fd" stroke-width="1.4" stroke-linejoin="round"/>
              <!-- Layered shadow & sunlit stone facets (right-lit from Barzakh veil) -->
              <polygon points="0,1094 0,1016 142,1022 128,1094" fill="#050b16"/>
              <polygon points="128,1094 142,1022 288,1032 276,1094" fill="#0a1526"/>
              <polygon points="276,1094 288,1032 422,1034 396,1094" fill="#12233b"/>
              <polygon points="396,1094 422,1034 452,1044 478,1068 496,1094" fill="#1a3452"/>
              <!-- Rim highlight along promontory shelf & sea edge -->
              <path d="M256 1030 L422 1034 L452 1044 L478 1068"
                    fill="none" stroke="#ccfbf1" stroke-width="2.1" stroke-linecap="round" opacity="0.72"/>
              <path d="M12 1018 L256 1030" fill="none" stroke="#93c5fd" stroke-width="1.2" opacity="0.44"/>
              <!-- Waterline foam collar lapping promontory toe -->
              <path d="M466 1084 Q492 1072 512 1082" fill="none" stroke="#93c5fd" stroke-width="1.8" opacity="0.56"/>
            </g>

            <!-- Promontory witness contact AO & leftward cast shadow away from Barzakh light -->
            <ellipse cx="392" cy="{gy - 25:.1f}" rx="54" ry="11" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b67-cast" points="392,{gy - 27:.1f} 386,{gy - 21:.1f} 206,{gy - 6:.1f} 232,{gy - 19:.1f}"
                     fill="#02050c" opacity="0.62"/>

{build_articulated_figure("sh-b67", 392, gy - 26, pose="standing", show_arms=True, scale=1.40, rim_color="#ccfbf1")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b67-barzakh", {{ opacity: 0.46 }}, {{ opacity: 0.88, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b67-barzakh-core", {{ opacity: 0.58, scaleX: 0.88, transformOrigin: "50% 50%" }}, {{ opacity: 0.96, scaleX: 1.14, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.14:.2f});',
        f'      tl.fromTo("#sh-b67-sea-l-far", {{ x: -8, y: 5 }}, {{ x: 8, y: -5, duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b67-sea-r-far", {{ x: 8, y: -5 }}, {{ x: -8, y: 5, duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b67-sea-l", {{ x: -6, y: -8 }}, {{ x: 6, y: 8, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b67-sea-r", {{ x: 6, y: 8 }}, {{ x: -6, y: -8, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b67-foam", {{ y: -4, opacity: 0.62 }}, {{ y: 5, opacity: 0.94, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.08:.2f});',
        build_spray_burst_tweens("sh-b67", t0, dur, count=spray_count, lift_y=-54.0, spread_x=34.0, period_s=1.55),
        build_shadow_pulse_tweens("sh-b67-cast", t0, dur, period_s=2.40, shift_x=2.5, min_opacity=0.48, max_opacity=0.72, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b67", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_68_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 68 (mountain_humility): Towering fractured granite summit under #sh-ray-soft-gold revelation beam."""
    rng = random.Random(6868)
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.20)
    t_step, t_reps = capped_cycle(dur, 0.32)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b68", t0, dur, seed=6868, count=14, x_min=360, x_max=720, y_min=260, y_max=780
    )

    # Rising illuminated rock/dust shards floating up inside the revelation shaft
    shard_svg: list[str] = []
    shard_tw: list[str] = []
    for i in range(14):
        sx = rng.randint(395, 685)
        sy = rng.randint(580, 880)
        sz = rng.uniform(2.6, 5.2)
        rot0 = rng.randint(-40, 40)
        s_step, s_reps = capped_cycle(dur, rng.uniform(1.80, 2.70))
        delay = round(min(max(0.20, dur) * 0.32, (i % 6) * 0.16), 2)
        adj_reps = finite_repeat(max(0.20, dur - delay), s_step)
        fill = "#fff3c4" if i % 3 == 0 else "#f4c465"
        shard_svg.append(
            f'<g transform="translate({sx}, {sy}) rotate({rot0})">'
            f'<polygon id="sh-b68-shard-{i}" points="0,{-sz:.1f} {sz * 0.85:.1f},0 {-sz * 0.3:.1f},{sz * 0.9:.1f} {-sz * 0.9:.1f},{-sz * 0.2:.1f}" '
            f'fill="{fill}" opacity="0.72"/></g>'
        )
        drift_x = rng.randint(-14, 14)
        rise_y = -rng.randint(56, 118)
        shard_tw.append(
            f'      tl.fromTo("#sh-b68-shard-{i}", {{ x: 0, y: 12, opacity: 0.12, rotation: -12, transformOrigin: "50% 50%" }}, '
            f'{{ x: {drift_x}, y: {rise_y}, opacity: 0.88, rotation: 18, transformOrigin: "50% 50%", '
            f'duration: {s_step:.2f}, repeat: {adj_reps}, ease: "power1.out", immediateRender: false }}, {t0 + delay:.2f});'
        )

    markup = f"""
          <!-- Beat 68: Humility of the Mountain (Al-Hashr 59:21) — revelation beam cleaving faceted granite crest -->
          <g id="sh-beat-68" opacity="0">
            <!-- Smooth #sh-ray-soft-gold revelation shaft extending cleanly to y=0 (zero feGaussianBlur) -->
            <ellipse cx="540" cy="110" rx="235" ry="82" fill="url(#sh-gold-aura)" opacity="0.42"/>
            <polygon id="sh-b68-beam" points="425,0 655,0 805,880 275,880" fill="url(#sh-ray-soft-gold)" opacity="0.78"/>
            <polygon id="sh-b68-beam-core" points="492,0 588,0 655,810 425,810" fill="url(#sh-ray-soft-gold)" opacity="0.62"/>

            <!-- Deep flanking canyon shadow curtains framing the central revelation cleft -->
            <polygon points="0,340 245,420 345,955 0,955" fill="#03060d" opacity="0.62"/>
            <polygon points="1080,340 835,420 735,955 1080,955" fill="#03060d" opacity="0.62"/>

            <!-- Fractured granite summit with bounded tremor micro-shake -->
            <g id="sh-b68-mtn">
              <!-- Soft distant flanking silhouettes (no wireframe overlaps) -->
              <polygon points="0,950 0,725 190,632 340,765 390,950" fill="#070c17"/>
              <polygon points="1080,950 1080,725 890,628 745,762 695,950" fill="#070c17"/>
              <path d="M0 725 L190 632 L340 765 M1080 725 L890 628 L745 762"
                    fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.24"/>

              <!-- Main central twin-peak granite mass catching the revelation shaft -->
              <polygon points="165,950 320,765 465,456 540,535 620,442 765,760 920,950"
                       fill="#0c1424"/>
              <!-- Outward deep shadow faces -->
              <polygon points="165,950 320,765 465,456 410,950" fill="#050912" opacity="0.88"/>
              <polygon points="620,442 765,760 920,950 672,950" fill="#050912" opacity="0.88"/>
              <!-- Lit inner cleft facets facing center revelation shaft -->
              <polygon points="465,456 540,535 512,825 410,950" fill="#182236"/>
              <polygon points="620,442 540,535 568,825 672,950" fill="#1a253a"/>
              <polygon points="512,825 540,535 568,825 552,950 528,950" fill="#121a2b"/>
              <!-- Subtle outer shoulder edge lines -->
              <path d="M320 765 L465 456 M620 442 L765 760"
                    fill="none" stroke="#f4c465" stroke-width="1.2" opacity="0.34"/>
              <!-- Branching glowing revelation fissures -->
              <g id="sh-b68-fissures">
                <path d="M540 535 L522 652 L538 725 L556 845 M540 535 L576 626 L608 712 M522 652 L482 710 L466 768 M538 725 L502 792 M576 626 L560 704"
                      fill="none" stroke="#f4c465" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.22"/>
                <path d="M540 535 L522 652 L538 725 L556 845 M540 535 L576 626 L608 712 M522 652 L482 710 L466 768 M538 725 L502 792 M576 626 L560 704"
                      fill="none" stroke="#fff3c4" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" opacity="0.90"/>
              </g>
              <!-- Peak crown specular highlights -->
              <path d="M465 456 L508 503 M620 442 L576 492" fill="none" stroke="#fffbeb" stroke-width="2.2" stroke-linecap="round" opacity="0.80"/>
            </g>

            {"".join(shard_svg)}
            {motes_svg}

            <!-- Foreground floor ledge & base ambient occlusion -->
            <path d="M0 1094 L0 950 Q540 925 1080 950 L1080 1094 Z" fill="#070c17" stroke="#f4c465" stroke-width="1.1"/>
            <ellipse cx="220" cy="952" rx="185" ry="18" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="860" cy="952" rx="185" ry="18" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="355" cy="{gy - 6:.1f}" rx="56" ry="11" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b68-cast" points="356,{gy - 8:.1f} 348,{gy - 2:.1f} 195,{gy + 16:.1f} 218,{gy + 4:.1f}"
                     fill="#02050c" opacity="0.62"/>
{build_articulated_figure("sh-b68", 355, gy - 8, pose="standing", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b68-beam", {{ opacity: 0.48 }}, {{ opacity: 0.90, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b68-beam-core", {{ opacity: 0.40, scaleX: 0.92, transformOrigin: "50% 0%" }}, {{ opacity: 0.78, scaleX: 1.08, transformOrigin: "50% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.12:.2f});',
        f'      tl.fromTo("#sh-b68-fissures", {{ opacity: 0.56 }}, {{ opacity: 1.0, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b68-mtn", {{ x: -1.8, y: 0.9 }}, {{ x: 1.8, y: -0.9, duration: {t_step:.2f}, repeat: {t_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *shard_tw,
        build_shadow_pulse_tweens("sh-b68-cast", t0, dur, period_s=2.20, shift_x=2.2, min_opacity=0.48, max_opacity=0.72, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b68", t0, dur, gesture="heart", facing="right"),
        motes_tw,
    ])


def build_beat_69_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 69 (bee_meadow): Wildflower valley under hexagonal honeycomb constellations & weaving bees."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 1.65)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b69", t0, dur, seed=6969, count=12, x_min=240, x_max=840, y_min=480, y_max=900
    )
    hexes = [
        f'<polygon points="{430 + i * 74},410 {460 + i * 74},392 {490 + i * 74},410 {490 + i * 74},445 {460 + i * 74},463 {430 + i * 74},445" fill="none" stroke="#f4c465" stroke-width="1.8" opacity="0.50"/>'
        for i in range(4)
    ]
    bees = [
        f'<circle id="sh-b69-bee-{i}" cx="{340 + i * 95}" cy="{640 + (i % 3) * 45}" r="4.8" fill="#ffe5a3" opacity="0.90"/>'
        for i in range(6)
    ]
    bees_tw = [
        f'      tl.fromTo("#sh-b69-bee-{i}", {{ x: -18, y: 12 }}, {{ x: 20, y: -14, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.15:.2f});'
        for i in range(6)
    ]
    markup = f"""
          <!-- Beat 69: Meadow of the Honeybee (An-Nahl) — golden honeycomb lattice, wildflowers & bees -->
          <g id="sh-beat-69" opacity="0">
            <ellipse cx="540" cy="580" rx="345" ry="205" fill="url(#sh-gold-aura)" opacity="0.50"/>
            {"".join(hexes)}
            {"".join(bees)}
            {motes_svg}
            <path d="M0 1094 L0 925 Q540 890 1080 925 L1080 1094 Z" fill="#091522"/>
{build_articulated_figure("sh-b69", 460, gy - 8, pose="standing", show_arms=True, scale=1.40, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([*bees_tw, build_standing_gesture_tweens("sh-b69", t0, dur, gesture="gaze"), motes_tw])


def build_beat_70_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 70 (ant_valley): Stepped sandstone canyon strata, arch silhouette, ant trail & lantern walker."""
    gy = STAGE_GROUND_Y
    haze_step, haze_reps = capped_cycle(dur, 2.50)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b70", t0, dur, seed=7070, count=14, x_min=160, x_max=920, y_min=520, y_max=920
    )

    # Animated ant-trail silhouettes marching along the sunlit foreground sandstone ledge (y~1032)
    ant_count = 12
    ant_svg: list[str] = []
    ant_tw: list[str] = []
    for i in range(ant_count):
        ax = 150 + i * 62
        ay = 1030 + (i % 3) * 3
        a_step, _ = capped_cycle(dur, max(2.20, dur * 0.90))
        delay = round(min(max(0.20, dur) * 0.35, (i % 6) * 0.14), 2)
        adj_reps = finite_repeat(max(0.20, dur - delay), a_step)
        ant_svg.append(
            f'<g transform="translate({ax}, {ay})">'
            f'<g id="sh-b70-ant-{i}" opacity="0.88">'
            f'<ellipse cx="-6.5" cy="0" rx="4.2" ry="2.6" fill="#05080f" stroke="#fdba74" stroke-width="0.55" stroke-opacity="0.55"/>'
            f'<ellipse cx="-1" cy="-0.4" rx="2.8" ry="2.0" fill="#05080f"/>'
            f'<ellipse cx="3.6" cy="-0.8" rx="2.4" ry="1.9" fill="#05080f" stroke="#f4c465" stroke-width="0.45" stroke-opacity="0.5"/>'
            f'<path d="M5.4 -1.8 L8.4 -4.4 M5.4 -1.0 L8.8 -2.0 M-5.5 2.0 L-7.5 4.4 M-1.2 1.6 L-2.0 4.4 M2.2 1.2 L3.4 4.2" '
            f'stroke="#05080f" stroke-width="0.95" stroke-linecap="round"/>'
            f'</g></g>'
        )
        ant_tw.append(
            f'      tl.fromTo("#sh-b70-ant-{i}", {{ x: -24, y: 0 }}, {{ x: 46, y: -1.5, '
            f'duration: {a_step:.2f}, repeat: {adj_reps}, ease: "none", immediateRender: false }}, {t0 + delay:.2f});'
        )

    markup = f"""
          <!-- Beat 70: Valley of Gratitude (Wadi an-Naml) — stepped sandstone strata, arch, ant trail & walker -->
          <g id="sh-beat-70" opacity="0" data-pace="{pace}">
            <!-- Warm sunlit bounce haze & diagonal canyon-slot shaft extending cleanly to y=0 -->
            <ellipse id="sh-b70-haze" cx="720" cy="480" rx="340" ry="210" fill="url(#sh-gold-aura)" opacity="0.48"/>
            <polygon points="730,0 1020,0 600,955 320,955" fill="url(#sh-ray-soft-gold)" opacity="0.30"/>
            <ellipse cx="560" cy="760" rx="390" ry="175" fill="url(#sh-gold-aura)" opacity="0.28"/>

            <!-- Soft filled far sandstone mesa silhouette (stays low behind the arch opening) -->
            <path d="M0 945 L0 740 L185 740 L250 785 L395 795 L485 838 L640 832 L780 792 L890 735 L1080 735 L1080 945 Z"
                  fill="#0c1322" opacity="0.88"/>

            <!-- Clean filled backlit distant sandstone arch silhouette framing the glowing slot -->
            <path d="M452 945 L452 758 Q460 648 562 642 Q664 648 678 758 L678 945 L624 945 L624 776 Q618 708 562 706 Q508 708 502 776 L502 945 Z"
                  fill="#121a2b"/>
            <path d="M502 776 Q508 708 562 706 Q618 708 624 776"
                  fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.62"/>
            <path d="M456 742 Q472 652 562 644 Q648 650 672 738"
                  fill="none" stroke="#fdba74" stroke-width="1.2" opacity="0.38"/>

            <!-- Low midground desert saddle peeking cleanly below the arch opening -->
            <path d="M360 945 Q475 882 575 896 Q685 880 785 945 Z" fill="#09101d"/>

            <!-- Left stepped sandstone canyon strata -->
            <g id="sh-b70-wall-l">
              <path d="M0 945 L0 640 L175 640 L198 698 L268 706 L288 776 L346 792 L378 866 L416 945 Z"
                    fill="#111827" stroke="#f4c465" stroke-width="1.3"/>
              <!-- Horizontal strata shadow & sunlit top bands -->
              <path d="M0 640 L175 640 M0 706 L268 706 M0 792 L346 792 M0 866 L378 866"
                    fill="none" stroke="#fdba74" stroke-width="1.8" opacity="0.62"/>
              <rect x="0" y="714" width="262" height="22" fill="#090e1a" opacity="0.66"/>
              <rect x="0" y="800" width="336" height="26" fill="#070b16" opacity="0.72"/>
              <rect x="0" y="874" width="386" height="34" fill="#050811" opacity="0.78"/>
            </g>

            <!-- Right stepped sandstone canyon strata -->
            <g id="sh-b70-wall-r">
              <path d="M1080 945 L1080 625 L888 625 L864 686 L802 698 L776 768 L724 786 L690 864 L658 945 Z"
                    fill="#151d2e" stroke="#f4c465" stroke-width="1.4"/>
              <path d="M888 625 L1080 625 M802 698 L1080 698 M724 786 L1080 786 M690 864 L1080 864"
                    fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.74"/>
              <rect x="812" y="706" width="268" height="22" fill="#0a101c" opacity="0.62"/>
              <rect x="734" y="794" width="346" height="28" fill="#070c17" opacity="0.70"/>
              <rect x="688" y="872" width="392" height="36" fill="#050912" opacity="0.76"/>
            </g>

            <!-- Layered canyon floor shadows darkening inward -->
            <path d="M0 1094 L0 936 L1080 936 L1080 1094 Z" fill="#09101e" stroke="#f4c465" stroke-width="1.1"/>
            <path d="M0 962 Q540 944 1080 962 L1080 1094 L0 1094 Z" fill="#060b16" opacity="0.80"/>
            <!-- Leftward cast shadow from right canyon buttress -->
            <polygon points="658,942 1080,942 1080,1012 465,988" fill="#02050c" opacity="0.48"/>
            <ellipse cx="380" cy="952" rx="220" ry="18" fill="url(#sh-shadow-ao)"/>
            <ellipse cx="760" cy="952" rx="230" ry="18" fill="url(#sh-shadow-ao)"/>

            <!-- Sunlit foreground sandstone ledge carrying the ant trail -->
            <path d="M0 1044 Q320 1022 540 1034 T1080 1024 L1080 1094 L0 1094 Z"
                  fill="#101829" stroke="#fdba74" stroke-width="1.4" opacity="0.92"/>
            <path d="M0 1044 Q320 1022 540 1034 T1080 1024" fill="none" stroke="#f4c465" stroke-width="1.8" opacity="0.48"/>
            <g id="sh-b70-ant-trail">
              {"".join(ant_svg)}
            </g>

            {motes_svg}
            <g id="sh-b70-walk-wrap">
              <!-- Grounded shadow & soft lantern bounce synced directly beneath walker stride -->
              <ellipse cx="332" cy="{gy - 6:.1f}" rx="68" ry="12" fill="url(#sh-shadow-ao)"/>
              <ellipse cx="364" cy="{gy - 6:.1f}" rx="54" ry="10" fill="url(#sh-gold-aura)" opacity="0.34"/>
{build_articulated_figure("sh-b70", 350, gy - 8, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b70-haze", {{ opacity: 0.36 }}, {{ opacity: 0.62, duration: {haze_step:.2f}, repeat: {haze_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *ant_tw,
        build_walking_kinematics_tweens("sh-b70", t0, dur, pace=pace, wrap_id="sh-b70-walk-wrap", start_x=-24, end_x=245, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens


def build_beat_71_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 71 (iron_anvil_sparks): Stone forge hearth arch, banded oak stump, sculpted anvil, resting hammer/tongs & ballistic embers."""
    rng = random.Random(7171)
    gy = STAGE_GROUND_Y
    floor_y = 948.0
    stump_base_y = 1046.0
    b_step, b_reps = capped_cycle(dur, 1.35)
    f_step, f_reps = capped_cycle(dur, 0.72)

    # Coursed ashlar masonry lines for the forge chimney hood & stone hearth bench
    hood_stones: list[str] = []
    for row_i, ry in enumerate(range(310, 580, 44)):
        half_w = 112 + (ry - 310) * 0.25
        lx, rx = 785 - half_w, 785 + half_w
        hood_stones.append(
            f'<line x1="{lx:.1f}" y1="{ry}" x2="{rx:.1f}" y2="{ry}" stroke="#2f3f58" stroke-width="1.1" opacity="0.62"/>'
        )
        offset = 32 if row_i % 2 == 0 else 58
        for jx in range(int(lx + offset), int(rx - 20), 64):
            hood_stones.append(
                f'<line x1="{jx}" y1="{ry}" x2="{jx}" y2="{ry + 44}" stroke="#263348" stroke-width="1.0" opacity="0.52"/>'
            )

    # Radial masonry voussoirs framing the glowing stone forge hearth opening (cx=785, spring=755, crown=654)
    voussoirs: list[str] = []
    import math as _math
    for k in range(11):
        a0 = _math.pi + (k / 11.0) * _math.pi
        a1 = _math.pi + ((k + 1) / 11.0) * _math.pi
        rx_in, ry_in = 108.0, 96.0
        rx_out, ry_out = 138.0, 126.0
        p0 = (785.0 + _math.cos(a0) * rx_in, 758.0 + _math.sin(a0) * ry_in)
        p1 = (785.0 + _math.cos(a1) * rx_in, 758.0 + _math.sin(a1) * ry_in)
        p2 = (785.0 + _math.cos(a1) * rx_out, 758.0 + _math.sin(a1) * ry_out)
        p3 = (785.0 + _math.cos(a0) * rx_out, 758.0 + _math.sin(a0) * ry_out)
        is_key = k == 5
        fill = "#281e1c" if is_key else ("#1a1e2b" if k % 2 == 0 else "#141a27")
        edge = "#fb923c" if k in (2, 3, 4, 5, 6, 7, 8) else "#f4c465"
        voussoirs.append(
            f'<polygon points="{p0[0]:.1f},{p0[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" '
            f'fill="{fill}" stroke="{edge}" stroke-width="1.15" stroke-opacity="{0.76 if is_key else 0.44}"/>'
        )

    # Stacked dark charcoal chunks & glowing molten crevices inside the ember bed
    coal_pts = [
        (694, 834, 22, 11), (722, 832, 26, 13), (754, 836, 28, 12),
        (788, 830, 30, 14), (824, 834, 26, 12), (856, 833, 24, 11), (878, 837, 18, 9),
    ]
    coals_svg = "".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#1a0d0a" stroke="#fb923c" stroke-width="1.0" stroke-opacity="0.72"/>'
        for cx, cy, rx, ry in coal_pts
    )

    # Rising ballistic sparks & incandescent ember streaks from anvil ingot (x=460..542) & hearth (x=705..865)
    sparks_svg: list[str] = []
    sparks_tw: list[str] = []
    for i in range(22):
        from_anvil = i < 12
        sx = rng.randint(454, 546) if from_anvil else rng.randint(700, 868)
        # Stagger starting heights through the rising plume so sparks blaze dramatically at ANY timestamp
        sy = rng.randint(600, 814) if from_anvil else rng.randint(570, 822)
        r = round(rng.uniform(2.6, 4.6), 1)
        drift_x = rng.randint(-125, -24) if from_anvil else rng.randint(-75, 28)
        rise_y = rng.randint(-180, -88) if from_anvil else rng.randint(-210, -105)
        col = "#fffbeb" if i % 4 == 0 else ("#ffe5a3" if i % 2 == 0 else "#fb923c")
        s_step, _ = capped_cycle(dur, 1.45 + (i % 4) * 0.28)
        delay = round(min(dur * 0.25, (i % 6) * 0.08), 2)
        adj_reps = finite_repeat(max(0.20, dur - delay), s_step)
        if i % 3 == 0:
            # Diagonal incandescent spark streak with bright tip
            dx_t = -8 if from_anvil else -4
            sparks_svg.append(
                f'<g transform="translate({sx}, {sy})">'
                f'<g id="sh-b71-sp-{i}" opacity="0.92">'
                f'<line x1="0" y1="0" x2="{dx_t}" y2="14" stroke="{col}" stroke-width="{max(2.0, r * 0.65):.1f}" stroke-linecap="round" opacity="0.72"/>'
                f'<circle cx="0" cy="0" r="{r:.1f}" fill="#fffbeb"/>'
                f'</g></g>'
            )
        else:
            sparks_svg.append(
                f'<circle id="sh-b71-sp-{i}" cx="{sx}" cy="{sy}" r="{r:.1f}" fill="{col}" opacity="0.92"/>'
            )
        sparks_tw.append(
            f'      tl.fromTo("#sh-b71-sp-{i}", {{ x: 0, y: 24, scale: 1.05, opacity: 0.96, transformOrigin: "50% 50%" }}, '
            f'{{ x: {drift_x}, y: {rise_y}, scale: 0.62, opacity: 0.22, transformOrigin: "50% 50%", '
            f'duration: {s_step:.2f}, repeat: {adj_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )

    # Anvil impact burst spray droplets using shared physics helper (high wide golden arc)
    anvil_spray_svg = "".join(
        f'<circle id="sh-b71-spray-{i}" cx="{496 + (i - 4.5) * 9:.1f}" cy="814" r="{3.6 if i % 2 == 0 else 2.6}" '
        f'fill="{"#fffbeb" if i % 3 == 0 else "#ffe5a3"}" opacity="0.95"/>'
        for i in range(10)
    )

    # Coursed ashlar masonry lines for left smithy wall (x=0..610, y=318..948)
    wall_stones: list[str] = []
    for row_i, wy in enumerate(range(368, 938, 56)):
        wall_stones.append(
            f'<line x1="0" y1="{wy}" x2="612" y2="{wy}" stroke="#334155" stroke-width="1.0" opacity="0.34"/>'
        )
        offset = 36 if row_i % 2 == 0 else 78
        for wx in range(offset, 608, 86):
            wall_stones.append(
                f'<line x1="{wx}" y1="{wy - 56}" x2="{wx}" y2="{wy}" stroke="#273449" stroke-width="0.9" opacity="0.28"/>'
            )

    # Perspective flagstone workshop floor joints (y=948..1094)
    floor_lines: list[str] = [
        f'<line x1="0" y1="{fy}" x2="1080" y2="{fy}" stroke="#f4c465" stroke-width="0.9" opacity="0.18"/>'
        for fy in (978, 1014, 1054)
    ]
    for dx in range(-480, 560, 120):
        floor_lines.append(
            f'<line x1="{540 + dx}" y1="{floor_y:.1f}" x2="{540 + dx * 1.55:.1f}" y2="1094" stroke="#f4c465" stroke-width="0.8" opacity="0.14"/>'
        )

    markup = f"""
          <!-- Beat 71: Iron & Justice Forge (Al-Hadid) — glowing stone hearth, banded oak stump anvil, hammer/tongs & ballistic embers -->
          <g id="sh-beat-71" opacity="0">
            <!-- Darkened smithy masonry back wall, coursed stone blocks & warm amber firelight spill -->
            <rect x="0" y="290" width="1080" height="{floor_y - 290:.1f}" fill="#0a101d"/>
            <ellipse cx="590" cy="645" rx="540" ry="335" fill="url(#sh-ember-glow)" opacity="0.34"/>
            <rect x="0" y="296" width="1080" height="22" fill="#101829" stroke="#475569" stroke-width="1.0" opacity="0.88"/>
            {"".join(wall_stones)}
            <!-- Hanging wrought-iron smithy tool rack (tongs/hammer silhouettes) on stone pier -->
            <g opacity="0.62">
              <rect x="412" y="548" width="136" height="8" rx="2" fill="#1e293b" stroke="#fdba74" stroke-width="0.9" stroke-opacity="0.48"/>
              <line x1="436" y1="556" x2="436" y2="626" stroke="#475569" stroke-width="3.6" stroke-linecap="round"/>
              <rect x="424" y="618" width="24" height="10" rx="1.5" fill="#1e293b" stroke="#94a3b8" stroke-width="0.9"/>
              <line x1="482" y1="556" x2="478" y2="638" stroke="#475569" stroke-width="2.6" stroke-linecap="round"/>
              <line x1="486" y1="556" x2="492" y2="638" stroke="#64748b" stroke-width="2.4" stroke-linecap="round"/>
              <path d="M518 564 Q518 594 532 594 Q546 594 546 564" fill="none" stroke="#64748b" stroke-width="3.2" stroke-linecap="round"/>
            </g>
            <!-- Recessed arched workshop window/alcove framing silhouette behind left side -->
            {build_islamic_arch_svg(215, 860, 118, 300, stroke="#fdba74", fill="#0b1528", stroke_width=1.6, opacity=0.46)}
            <polygon points="150,580 280,580 310,948 115,948" fill="url(#sh-ray-soft-teal)" opacity="0.14"/>

            <!-- Key light atmospheric ember bloom radiating leftward from stone forge hearth -->
            <ellipse id="sh-b71-glow" cx="785" cy="765" rx="430" ry="285" fill="url(#sh-ember-glow)" opacity="0.78"/>
            <ellipse cx="620" cy="835" rx="330" ry="185" fill="url(#sh-gold-aura)" opacity="0.34"/>

            <!-- Tapered coursed stone forge chimney hood -->
            <polygon points="673,290 897,290 964,615 606,615" fill="#0f1726" stroke="#475569" stroke-width="1.6"/>
            {"".join(hood_stones)}
            <!-- Warm hearth firelight reflecting off underside bevel of chimney hood -->
            <rect x="602" y="610" width="366" height="18" rx="3" fill="#182032" stroke="#fb923c" stroke-width="1.3" stroke-opacity="0.68"/>
            <rect x="614" y="628" width="342" height="222" fill="#111826" stroke="#475569" stroke-width="1.5"/>

            <!-- Glowing inner firebox chamber & stone hearth arch voussoirs -->
            <path d="M677 840 L677 758 A108 96 0 0 1 893 758 L893 840 Z" fill="#2b0b07" stroke="#fb923c" stroke-width="1.6"/>
            <ellipse cx="785" cy="792" rx="102" ry="64" fill="url(#sh-ember-glow)" opacity="0.92"/>
            <!-- Layered pulsing incandescent forge flames -->
            <g id="sh-b71-flame-0" opacity="0.92">
              <path d="M726 836 Q712 778 758 726 Q752 762 774 776 Q784 714 806 694 Q808 748 828 764 Q852 752 844 836 Z" fill="#ea580c" opacity="0.88"/>
            </g>
            <g id="sh-b71-flame-1" opacity="0.95">
              <path d="M744 836 Q742 786 774 748 Q778 776 792 782 Q798 738 814 726 Q816 768 830 836 Z" fill="#fb923c" opacity="0.94"/>
            </g>
            <g id="sh-b71-flame-2" opacity="0.96">
              <path d="M760 836 Q764 798 788 768 Q798 794 812 836 Z" fill="#fef08a"/>
            </g>
            {"".join(voussoirs)}

            <!-- Pulsing incandescent ember bed + stacked dark coals -->
            <ellipse id="sh-b71-embers" cx="785" cy="836" rx="104" ry="16" fill="#f97316" opacity="0.86"/>
            {coals_svg}

            <!-- Heavy coursed stone hearth bench with ash-pit arch -->
            <rect x="606" y="838" width="358" height="18" rx="3" fill="#1e293b" stroke="#fb923c" stroke-width="1.35" stroke-opacity="0.72"/>
            <rect x="620" y="856" width="330" height="94" fill="#101827" stroke="#475569" stroke-width="1.4"/>
            <path d="M738 950 L738 900 A47 36 0 0 1 832 900 L832 950 Z" fill="#05080f" stroke="#f4c465" stroke-width="1.0" stroke-opacity="0.46"/>
            <!-- Small stone quenching trough beside forge right edge catching warm firelight shimmer -->
            <rect x="954" y="878" width="84" height="72" rx="3" fill="#111d2e" stroke="#fdba74" stroke-width="1.4" stroke-opacity="0.72"/>
            <ellipse cx="996" cy="879" rx="40" ry="7" fill="#0d3d4a" stroke="#fb923c" stroke-width="1.2" stroke-opacity="0.80"/>
            <ellipse id="sh-b71-trough-glint" cx="988" cy="879" rx="22" ry="3.2" fill="#fed7aa" opacity="0.62"/>

            <!-- Flagstone workshop floor & warm leftward firelight bounce wash -->
            <rect x="0" y="{floor_y:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="#080d17" stroke="#f4c465" stroke-width="1.0" stroke-opacity="0.28"/>
            {"".join(floor_lines)}
            <ellipse id="sh-b71-floor-bounce" cx="670" cy="998" rx="340" ry="54" fill="url(#sh-ember-glow)" opacity="0.38"/>
            <ellipse cx="785" cy="954" rx="185" ry="18" fill="url(#sh-shadow-ao)" opacity="0.82"/>

            <!-- Deep directional cast shadow sweeping LEFT from oak stump/anvil away from forge hearth -->
            <polygon id="sh-b71-anvil-shadow" points="424,1044 558,1044 334,1084 186,1076" fill="#02040a" opacity="0.68"/>
            <ellipse cx="492" cy="{stump_base_y:.1f}" rx="86" ry="13" fill="url(#sh-shadow-ao)" opacity="0.88"/>

            <!-- Banded oak anvil stump with bark grain & riveted wrought-iron hoop bands -->
            <path d="M428 898 L556 898 L566 1044 L418 1044 Z" fill="#231710" stroke="#92400e" stroke-width="1.5"/>
            <!-- Firelight catch edge on right face of oak stump -->
            <path d="M540 899 L556 898 L566 1044 L548 1044 Z" fill="#452715" opacity="0.72"/>
            <line x1="454" y1="904" x2="446" y2="1038" stroke="#120b07" stroke-width="1.6" opacity="0.68"/>
            <line x1="490" y1="904" x2="488" y2="1038" stroke="#120b07" stroke-width="1.4" opacity="0.60"/>
            <line x1="524" y1="904" x2="532" y2="1038" stroke="#120b07" stroke-width="1.5" opacity="0.64"/>
            <!-- Upper & lower riveted iron bands -->
            <rect x="424" y="924" width="136" height="12" rx="2" fill="#1b2434" stroke="#f4c465" stroke-width="1.0" stroke-opacity="0.62"/>
            <circle cx="442" cy="930" r="2.1" fill="#fde68a"/><circle cx="492" cy="930" r="2.1" fill="#fde68a"/><circle cx="542" cy="930" r="2.1" fill="#fde68a"/>
            <rect x="418" y="1008" width="148" height="13" rx="2" fill="#182030" stroke="#f4c465" stroke-width="1.0" stroke-opacity="0.56"/>
            <circle cx="436" cy="1014.5" r="2.1" fill="#fb923c"/><circle cx="492" cy="1014.5" r="2.1" fill="#fb923c"/><circle cx="548" cy="1014.5" r="2.1" fill="#fb923c"/>
            <ellipse cx="492" cy="898" rx="64" ry="8" fill="#3a2518" stroke="#b45309" stroke-width="1.1"/>

            <!-- Wrought-iron forge tongs leaning securely against right edge of oak stump -->
            <g>
              <line x1="550" y1="886" x2="588" y2="1044" stroke="#334155" stroke-width="4.2" stroke-linecap="round"/>
              <line x1="555" y1="886" x2="596" y2="1042" stroke="#475569" stroke-width="3.6" stroke-linecap="round"/>
              <line x1="555" y1="886" x2="596" y2="1042" stroke="#fb923c" stroke-width="1.0" stroke-opacity="0.66" stroke-linecap="round"/>
              <circle cx="556" cy="906" r="4.0" fill="#1e293b" stroke="#ffe5a3" stroke-width="1.0"/>
              <path d="M547 888 Q544 870 554 872 M558 888 Q562 872 553 870" fill="none" stroke="#64748b" stroke-width="3.2" stroke-linecap="round"/>
            </g>

            <!-- Sculpted cast-iron blacksmith anvil with horn, waist, face, hardy/pritchel holes & firelight rim -->
            <g>
              <!-- Splayed feet & iron mounting brackets -->
              <path d="M418 898 L566 898 L554 878 L528 878 L520 848 L576 844 L588 830 L588 820 L432 820 L350 834 L350 838 L428 852 L456 854 L448 878 L430 878 Z"
                    fill="#182233" stroke="#94a3b8" stroke-width="1.6" stroke-linejoin="round"/>
              <!-- Warm amber-orange specular rim on right face & underside from forge -->
              <path d="M520 848 L576 844 L588 830 L588 820 L536 820" fill="none" stroke="#fb923c" stroke-width="2.4" stroke-linejoin="round" opacity="0.88"/>
              <path d="M350 836 L432 820 L588 820" fill="none" stroke="#ffe5a3" stroke-width="2.2" stroke-linecap="round" opacity="0.86"/>
              <path d="M528 878 L554 878 L566 898" fill="none" stroke="#fb923c" stroke-width="1.8" opacity="0.72"/>
              <!-- Hardy & pritchel holes on heel plate -->
              <rect x="556" y="823" width="10" height="5" fill="#070c16"/>
              <circle cx="574" cy="825.5" r="2.2" fill="#070c16"/>
              <!-- Glowing forged iron ingot resting flush on top of anvil face -->
              <ellipse cx="496" cy="816" rx="58" ry="20" fill="url(#sh-ember-glow)" opacity="0.72"/>
              <rect id="sh-b71-ingot" x="454" y="810" width="84" height="10" rx="2.5" fill="#ffedd5" stroke="#ea580c" stroke-width="2.0"/>
            </g>

            <!-- Resting cross-peen blacksmith hammer lying flush on the anvil heel plate (zero floating) -->
            <ellipse cx="564" cy="820" rx="16" ry="2.5" fill="#02040a" opacity="0.72"/>
            <g transform="translate(564, 810)">
              <rect x="-2" y="-3" width="60" height="7" rx="2.5" fill="#7c4a21" stroke="#fb923c" stroke-width="0.9"/>
              <polygon points="-10,-10 10,-10 12,10 -8,10" fill="#1e293b" stroke="#ffe5a3" stroke-width="1.3"/>
              <line x1="9" y1="-9" x2="11" y2="9" stroke="#fb923c" stroke-width="1.8"/>
            </g>

            <!-- Ballistic sparks & anvil impact burst -->
            {anvil_spray_svg}
            {"".join(sparks_svg)}

            <!-- Witness cast shadow sweeping LEFT away from the forge hearth + contact AO -->
            <polygon id="sh-b71-cast-shadow" points="212,1054 268,1054 78,1090 12,1082" fill="#02040a" opacity="0.72"/>
            <ellipse cx="240" cy="{gy - 6}" rx="56" ry="11" fill="url(#sh-shadow-ao)" opacity="0.84"/>
{build_articulated_figure("sh-b71", 240, gy - 8, pose="standing", show_arms=True, scale=1.40, rim_color="#fdba74")}
          </g>"""

    return markup, "\n".join([
        f'      tl.fromTo("#sh-b71-glow", {{ scale: 0.90, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: 0.88, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b71-floor-bounce", {{ scaleX: 0.92, opacity: 0.28, transformOrigin: "50% 50%" }}, {{ scaleX: 1.10, opacity: 0.50, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b71-embers", {{ opacity: 0.68 }}, {{ opacity: 1.0, duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b71-ingot", {{ opacity: 0.78 }}, {{ opacity: 1.0, duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b71-flame-0", {{ scaleY: 0.90, scaleX: 0.96, transformOrigin: "50% 100%" }}, {{ scaleY: 1.12, scaleX: 1.05, transformOrigin: "50% 100%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b71-flame-1", {{ scaleY: 1.08, skewX: -2.0, transformOrigin: "50% 100%" }}, {{ scaleY: 0.88, skewX: 2.5, transformOrigin: "50% 100%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.14:.2f});',
        f'      tl.fromTo("#sh-b71-flame-2", {{ scaleY: 0.86, transformOrigin: "50% 100%" }}, {{ scaleY: 1.16, transformOrigin: "50% 100%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.28:.2f});',
        f'      tl.fromTo("#sh-b71-trough-glint", {{ scaleX: 0.80, opacity: 0.36, transformOrigin: "50% 50%" }}, {{ scaleX: 1.18, opacity: 0.82, transformOrigin: "50% 50%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_spray_burst_tweens("sh-b71", t0, dur, count=10, lift_y=-115.0, spread_x=125.0, period_s=1.60),
        build_shadow_pulse_tweens("sh-b71-anvil-shadow", t0, dur, period_s=2.70, shift_x=3.5, min_opacity=0.56, max_opacity=0.78, skew_deg=1.8),
        build_shadow_pulse_tweens("sh-b71-cast-shadow", t0, dur, period_s=2.70, shift_x=4.0, min_opacity=0.58, max_opacity=0.80, skew_deg=2.2),
        *sparks_tw,
        build_standing_gesture_tweens("sh-b71", t0, dur, gesture="heart"),
    ])


def build_beat_72_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 72 (ship_sailing_calm): Moonlit dhow with buoyancy physics, pier bollard, wake & gliding seabirds."""
    gy = STAGE_GROUND_Y
    w_step, w_reps = capped_cycle(dur, 2.55)
    shim_step, shim_reps = capped_cycle(dur, 1.90)
    spray_count = 8

    # Organic wavy horizontal moon-reflection shimmer ribbons aligned below moon (720, 480)
    shimmer_bands = [
        (720, 916, 52, 2.2, 0.34, -4),
        (720, 931, 78, 2.8, 0.28, 7),
        (720, 948, 66, 2.4, 0.22, -10),
        (720, 966, 114, 3.2, 0.26, 5),
        (720, 987, 96, 2.6, 0.18, -8),
        (720, 1009, 148, 3.6, 0.20, 9),
        (720, 1034, 172, 3.8, 0.15, -6),
    ]
    shimmer_svg = [
        f'<path id="sh-b72-shim-{i}" '
        f'd="M{cx + ox - w / 2:.1f} {cy:.1f} Q{cx + ox - w * 0.18:.1f} {cy - 1.6:.1f} {cx + ox:.1f} {cy:.1f} '
        f'T{cx + ox + w / 2:.1f} {cy:.1f}" '
        f'fill="none" stroke="url(#sh-b72-shim-grad)" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        for i, (cx, cy, w, sw, op, ox) in enumerate(shimmer_bands)
    ]
    shimmer_tw = [
        f'      tl.fromTo("#sh-b72-shim-{i}", {{ x: {-5 + (i % 2) * 2}, scaleX: 0.90, opacity: {max(0.08, op - 0.11):.2f}, transformOrigin: "50% 50%" }}, '
        f'{{ x: {5 - (i % 2) * 2}, scaleX: 1.12, opacity: {min(0.56, op + 0.14):.2f}, transformOrigin: "50% 50%", '
        f'duration: {shim_step + (i % 3) * 0.22:.2f}, repeat: {shim_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, '
        f'{t0 + (i % 4) * 0.16:.2f});'
        for i, (_, _, _, _, op, _) in enumerate(shimmer_bands)
    ]

    # Bow wake spray droplets around dhow prow waterline (575 + 88*1.40 ~ 698, 886 + 16*1.40 ~ 908)
    spray_origins = [
        (690, 906), (698, 904), (706, 908), (712, 912),
        (684, 912), (696, 910), (704, 905), (716, 915),
    ]
    spray_svg = [
        f'<g transform="translate({sx}, {sy})">'
        f'<circle id="sh-b72-spray-{i}" cx="0" cy="0" r="{2.8 if i % 2 == 0 else 2.1}" '
        f'fill="{"#ffe5a3" if i % 3 == 0 else "#ccfbf1"}" opacity="0.80"/></g>'
        for i, (sx, sy) in enumerate(spray_origins[:spray_count])
    ]

    # 3 gliding night seabirds catching warm moonlight on their wing rims
    bird_specs = [
        (365, 558, 1.00, 1.50),
        (452, 504, 0.82, 1.32),
        (845, 592, 0.90, 1.42),
    ]
    birds_svg: list[str] = []
    birds_tw: list[str] = []
    for i, (bx, by, bs, b_period) in enumerate(bird_specs):
        bd_step, bd_reps = capped_cycle(dur, b_period)
        bg_step, bg_reps = capped_cycle(dur, 2.80 + i * 0.35)
        birds_svg.append(
            f'<g transform="translate({bx}, {by}) scale({bs:.2f})">'
            f'<g id="sh-b72-bird-{i}">'
            f'<path id="sh-b72-bird-{i}-wl" d="M0 0 Q-14 -12 -28 -5 Q-14 -5 0 2 Z" fill="#0d1b2f" stroke="#ffe5a3" stroke-width="1.2"/>'
            f'<path id="sh-b72-bird-{i}-wr" d="M0 0 Q14 -12 28 -5 Q14 -5 0 2 Z" fill="#0d1b2f" stroke="#ffe5a3" stroke-width="1.2"/>'
            f'</g></g>'
        )
        birds_tw.append(
            f'      tl.fromTo("#sh-b72-bird-{i}", {{ x: -16, y: 6 }}, {{ x: 18, y: -6, '
            f'duration: {bg_step:.2f}, repeat: {bg_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.18:.2f});'
        )
        birds_tw.append(
            f'      tl.fromTo("#sh-b72-bird-{i}-wl", {{ rotation: -14, transformOrigin: "100% 60%" }}, '
            f'{{ rotation: 16, transformOrigin: "100% 60%", duration: {bd_step:.2f}, repeat: {bd_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.12:.2f});'
        )
        birds_tw.append(
            f'      tl.fromTo("#sh-b72-bird-{i}-wr", {{ rotation: 14, transformOrigin: "0% 60%" }}, '
            f'{{ rotation: -16, transformOrigin: "0% 60%", duration: {bd_step:.2f}, repeat: {bd_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.12:.2f});'
        )

    markup = f"""
          <!-- Beat 72: Vessel Sailing by Allah's Grace (Al-Fulk) — moonlit dhow, pier bollard, wake & seabirds -->
          <g id="sh-beat-72" opacity="0">
            <defs>
              <linearGradient id="sh-b72-shim-grad" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#ffe5a3" stop-opacity="0"/>
                <stop offset="28%" stop-color="#ffe5a3" stop-opacity="0.52"/>
                <stop offset="50%" stop-color="#fffbeb" stop-opacity="0.92"/>
                <stop offset="72%" stop-color="#ffe5a3" stop-opacity="0.52"/>
                <stop offset="100%" stop-color="#ffe5a3" stop-opacity="0"/>
              </linearGradient>
            </defs>
            <!-- Low horizon moon key light at (720, 480) -->
            <ellipse cx="720" cy="480" rx="285" ry="205" fill="url(#sh-gold-aura)" opacity="0.54"/>
            <ellipse cx="565" cy="705" rx="345" ry="185" fill="url(#sh-gold-aura)" opacity="0.28"/>
            <circle cx="720" cy="480" r="42" fill="#fffbeb" opacity="0.90"/>
            <circle cx="711" cy="472" r="10" fill="#fde68a" opacity="0.34"/>
            <circle cx="732" cy="492" r="6" fill="#fde68a" opacity="0.28"/>
            <circle cx="720" cy="480" r="64" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.26"/>

            <!-- 3 gliding night seabirds -->
            {"".join(birds_svg)}

            <!-- Distant dark coastal horizon headland -->
            <path d="M0 902 Q180 874 360 894 Q640 888 860 878 Q985 872 1080 890 L1080 930 L0 930 Z"
                  fill="#060f1e" opacity="0.80"/>

            <!-- Swell layer 1 (far horizon sea) -->
            <path id="sh-b72-swell-far" d="M-24 900 Q180 886 380 900 T780 896 T1104 900 L1104 1094 L-24 1094 Z"
                  fill="url(#sh-sea-sapphire)" stroke="#5eead4" stroke-width="1.3" stroke-opacity="0.46"/>

            <!-- Vertical shimmering moon reflection column -->
            <g id="sh-b72-moon-refl">
              {"".join(shimmer_svg)}
            </g>

            <!-- Swell layer 2 (mid subtle sea contour behind hull/reflection) -->
            <path id="sh-b72-swell-mid" d="M-24 926 Q210 906 440 924 T910 918 T1104 926"
                  fill="none" stroke="#5eead4" stroke-width="1.5" opacity="0.38"/>

            <!-- Keel contact shadow AO drifting in sync with the vessel -->
            <ellipse id="sh-b72-ship-shadow" cx="575" cy="924" rx="145" ry="18" fill="url(#sh-shadow-ao)"/>

            <!-- Expanding waterline ripple ellipses & bow wake V-ripples -->
            <ellipse id="sh-b72-rip-0" cx="575" cy="918" rx="158" ry="14" fill="none" stroke="#99f6e4" stroke-width="1.5" opacity="0.48"/>
            <ellipse id="sh-b72-rip-1" cx="575" cy="932" rx="190" ry="18" fill="none" stroke="#5eead4" stroke-width="1.2" opacity="0.34"/>
            <path d="M694 912 Q620 936 472 954 M694 912 Q634 928 502 938"
                  fill="none" stroke="#ccfbf1" stroke-width="1.4" opacity="0.46" stroke-linecap="round"/>

            <!-- Upgraded traditional sambuk dhow with downward water-mirror reflection -->
            {build_layered_dhow_svg("sh-b72-ship", 575, 886, scale=1.40, rim_color="#ffe5a3", sail_id="sh-b72-sail", reflection_id="sh-b72-refl", lantern_id="sh-b72-lan", include_reflection=True)}

            <!-- Bow spray droplets -->
            {"".join(spray_svg)}

            <!-- Swell layer 3 (foreground low crest below ship reflection so reflection remains crisp) -->
            <path id="sh-b72-swell-near" d="M-24 1024 Q240 1004 540 1024 T1104 1018 L1104 1094 L-24 1094 Z"
                  fill="url(#sh-sea-sapphire)" stroke="#5eead4" stroke-width="1.8" opacity="0.92"/>
            <path d="M18 1024 Q240 1006 540 1024 Q820 1040 1068 1020" fill="none" stroke="#ccfbf1" stroke-width="1.1" opacity="0.36"/>

            <!-- Coursed stone harbor pier (left) grounding witness sh-b72 -->
            <g id="sh-b72-pier">
              <ellipse cx="322" cy="1076" rx="68" ry="18" fill="url(#sh-shadow-ao)"/>
              <!-- Pier masonry body & top deck at y=1052 -->
              <path d="M0 1052 L322 1052 L338 1064 L334 1094 L0 1094 Z"
                    fill="#0d1728" stroke="#5eead4" stroke-width="1.2"/>
              <!-- Coursed stone horizontal joints & vertical ashlar blocks -->
              <path d="M0 1066 L336 1066 M0 1080 L335 1080" fill="none" stroke="#1e2f49" stroke-width="1.4"/>
              <path d="M62 1052 L62 1066 M138 1052 L138 1066 M218 1052 L218 1066 M288 1052 L288 1066 M96 1066 L96 1080 M176 1066 L176 1080 M256 1066 L256 1080 M52 1080 L52 1094 M142 1080 L142 1094 M228 1080 L228 1094 M304 1080 L304 1094"
                    fill="none" stroke="#19283f" stroke-width="1.3"/>
              <!-- Right-lit coping rim facing moon -->
              <path d="M0 1052 L322 1052 L336 1064" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.58"/>
              <!-- Wooden mooring bollard & slack coiled mooring line -->
              <polygon points="300,1054 252,1060 264,1052 308,1049" fill="#03070f" opacity="0.58"/>
              <rect x="298" y="1020" width="16" height="32" rx="3" fill="#182233" stroke="#f4c465" stroke-width="1.1"/>
              <ellipse cx="306" cy="1021" rx="10.5" ry="4" fill="#233046" stroke="#ffe5a3" stroke-width="1.1"/>
              <path d="M300 1030 Q306 1034 313 1030 M299 1036 Q306 1040 314 1036"
                    fill="none" stroke="#c89f5c" stroke-width="2.0" stroke-linecap="round"/>
              <path d="M312 1034 Q326 1048 310 1052 Q288 1054 274 1052"
                    fill="none" stroke="#c89f5c" stroke-width="2.1" stroke-linecap="round" opacity="0.88"/>
            </g>

            <!-- Witness contact AO & leftward cast shadow away from moon (720, 480) -->
            <ellipse cx="236" cy="{gy - 7:.1f}" rx="54" ry="11" fill="url(#sh-shadow-ao)"/>
            <polygon id="sh-b72-pier-cast" points="238,{gy - 9:.1f} 230,{gy - 3:.1f} 78,{gy + 12:.1f} 102,{gy + 1:.1f}"
                     fill="#02050c" opacity="0.62"/>

{build_articulated_figure("sh-b72", 236, gy - 8, pose="standing", show_arms=True, scale=1.38, rim_color="#ffe5a3")}
          </g>"""

    return markup, "\n".join([
        build_vessel_buoyancy_tweens(
            "sh-b72-ship",
            t0,
            dur,
            waterline_lx=0.0,
            waterline_ly=16.0,
            heave_px=7.5,
            pitch_deg=2.2,
            period_s=2.45,
            drift_x=16.0,
            sail_id="sh-b72-sail",
            reflection_id="sh-b72-refl",
            lantern_id="sh-b72-lan",
            shadow_id="sh-b72-ship-shadow",
        ),
        build_spray_burst_tweens("sh-b72", t0, dur, count=spray_count, lift_y=-24.0, spread_x=28.0, period_s=1.45),
        build_ripple_rings_tweens("sh-b72", t0, dur, count=2, ideal_step=2.20, max_scale=1.42),
        f'      tl.fromTo("#sh-b72-swell-far", {{ x: -8, y: 2 }}, {{ x: 8, y: -2, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b72-swell-mid", {{ x: 10, y: -3 }}, {{ x: -10, y: 3, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.16:.2f});',
        f'      tl.fromTo("#sh-b72-swell-near", {{ x: -12, y: 4 }}, {{ x: 12, y: -4, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.24:.2f});',
        *shimmer_tw,
        *birds_tw,
        build_shadow_pulse_tweens("sh-b72-pier-cast", t0, dur, period_s=2.60, shift_x=2.5, min_opacity=0.46, max_opacity=0.72, skew_deg=1.6),
        build_standing_gesture_tweens("sh-b72", t0, dur, gesture="dua", facing="right"),
    ])
