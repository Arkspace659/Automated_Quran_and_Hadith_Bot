"""High-craft procedural Islamic architectural, landscape, and wildlife SVG builders.

Every builder emits rich multi-plane silhouettes (stone courses, recessed arches,
muqarnas minaret galleries, fluted columns, Kaaba Kiswah embroidery, faceted rock
ridges, and real flapping wings) with strict SVG safety guarantees:
  - Static positioning ``transform="..."`` lives only on outer non-animated wrapper groups.
  - All GSAP-animated IDs carry zero inline ``transform=`` attributes and use clean
    percent or ``shLocalOrigin`` pivots.
"""

from __future__ import annotations

import math

from src.hyperframes_reel.physics import capped_cycle


def build_tiered_minaret_svg(
    cx: float,
    base_y: float,
    *,
    height: float = 560.0,
    width: float = 40.0,
    rim_color: str = "#f4c465",
    fill: str = "#091224",
    tiers: int = 2,
    crescent_r: float = 8.5,
) -> str:
    """Multi-tiered Islamic minaret with masonry base, fluted shaft, muqarnas balconies & finial."""
    hw = width * 0.5
    plinth_h = round(height * 0.14, 1)
    top_y = round(base_y - height, 1)
    shaft_top_w = round(hw * 0.72, 1)

    lines: list[str] = [
        f'<g opacity="0.96">',
        # Masonry square base plinth with vertical panel molding
        f'<rect x="{cx - hw * 1.32:.1f}" y="{base_y - plinth_h:.1f}" width="{width * 1.32:.1f}" height="{plinth_h:.1f}" '
        f'fill="{fill}" stroke="{rim_color}" stroke-width="1.5"/>',
        f'<rect x="{cx - hw * 0.92:.1f}" y="{base_y - plinth_h + 10:.1f}" width="{width * 0.92:.1f}" height="{max(10.0, plinth_h - 18):.1f}" '
        f'fill="#060c18" stroke="{rim_color}" stroke-width="0.9" opacity="0.70"/>',
        # Tapered octagonal shaft with vertical flutes
        f'<polygon points="{cx - hw:.1f},{base_y - plinth_h:.1f} {cx + hw:.1f},{base_y - plinth_h:.1f} '
        f'{cx + shaft_top_w:.1f},{top_y + 84:.1f} {cx - shaft_top_w:.1f},{top_y + 84:.1f}" '
        f'fill="{fill}" stroke="{rim_color}" stroke-width="1.4"/>',
        f'<line x1="{cx - hw * 0.36:.1f}" y1="{base_y - plinth_h:.1f}" x2="{cx - shaft_top_w * 0.36:.1f}" y2="{top_y + 84:.1f}" stroke="{rim_color}" stroke-width="0.8" opacity="0.34"/>',
        f'<line x1="{cx + hw * 0.36:.1f}" y1="{base_y - plinth_h:.1f}" x2="{cx + shaft_top_w * 0.36:.1f}" y2="{top_y + 84:.1f}" stroke="{rim_color}" stroke-width="0.8" opacity="0.34"/>',
    ]

    # Carved muqarnas galleries & glowing arched niches
    tier_fracs = [0.44, 0.72] if tiers >= 2 else [0.58]
    if tiers >= 3:
        tier_fracs = [0.36, 0.58, 0.78]
    for frac in tier_fracs:
        ty = round(base_y - height * frac, 1)
        tw = hw * (1.08 - frac * 0.24)
        # Corbeled muqarnas bracket underneath balcony
        lines.append(
            f'<polygon points="{cx - tw * 0.78:.1f},{ty + 18:.1f} {cx + tw * 0.78:.1f},{ty + 18:.1f} '
            f'{cx + tw * 1.18:.1f},{ty:.1f} {cx - tw * 1.18:.1f},{ty:.1f}" '
            f'fill="#0d1b32" stroke="{rim_color}" stroke-width="1.2"/>'
        )
        # Carved railing balustrade with arched gallery openings
        lines.append(
            f'<rect x="{cx - tw * 1.24:.1f}" y="{ty - 14:.1f}" width="{tw * 2.48:.1f}" height="14" rx="2" '
            f'fill="#0f1f38" stroke="#ffe5a3" stroke-width="1.3"/>'
        )
        for slot in (-0.65, 0.0, 0.65):
            lines.append(
                f'<rect x="{cx + slot * tw - 2.6:.1f}" y="{ty - 11:.1f}" width="5.2" height="9" rx="2.6" '
                f'fill="#ffe5a3" opacity="0.62"/>'
            )

    # Lantern pavilion (jawsaq) with glowing arched windows below cupola
    lantern_top = top_y + 42
    lines.extend([
        f'<rect x="{cx - shaft_top_w * 0.84:.1f}" y="{lantern_top:.1f}" width="{shaft_top_w * 1.68:.1f}" height="42" '
        f'fill="#0c1729" stroke="{rim_color}" stroke-width="1.4"/>',
        f'<rect x="{cx - 4.2:.1f}" y="{lantern_top + 9:.1f}" width="8.4" height="24" rx="4.2" fill="#fff3c4" opacity="0.72"/>',
        # Ribbed conical/ogee spire cupola + golden finial spheres + crescent
        f'<path d="M{cx - shaft_top_w * 0.96:.1f} {lantern_top:.1f} Q{cx - shaft_top_w * 0.45:.1f} {top_y + 18:.1f} {cx:.1f} {top_y:.1f} '
        f'Q{cx + shaft_top_w * 0.45:.1f} {top_y + 18:.1f} {cx + shaft_top_w * 0.96:.1f} {lantern_top:.1f} Z" '
        f'fill="#0e1d36" stroke="#ffe5a3" stroke-width="1.5"/>',
        f'<line x1="{cx:.1f}" y1="{lantern_top:.1f}" x2="{cx:.1f}" y2="{top_y - 26:.1f}" stroke="#ffe5a3" stroke-width="2.0" stroke-linecap="round"/>',
        f'<circle cx="{cx:.1f}" cy="{top_y - 9:.1f}" r="3.4" fill="#ffe5a3"/>',
        f'<circle cx="{cx:.1f}" cy="{top_y - 17:.1f}" r="2.4" fill="#fffbeb"/>',
        f'<path d="M{cx - crescent_r * 0.55:.1f} {top_y - 28:.1f} A{crescent_r:.1f} {crescent_r:.1f} 0 1 0 {cx + crescent_r * 0.72:.1f} {top_y - 26:.1f} '
        f'A{crescent_r * 0.78:.1f} {crescent_r * 0.78:.1f} 0 1 1 {cx - crescent_r * 0.55:.1f} {top_y - 28:.1f} Z" fill="#ffe5a3"/>',
        f'</g>',
    ])
    return "".join(lines)


def build_ribbed_dome_svg(
    cx: float,
    base_y: float,
    *,
    radius_x: float = 175.0,
    dome_h: float = 175.0,
    drum_h: float = 48.0,
    fill: str = "#091d22",
    rim_color: str = "#ffe5a3",
    ribs: int = 7,
    arcade_arches: int = 7,
    fin_h: float = 44.0,
) -> str:
    """Fluted onion/hemispherical sanctuary dome with clerestory drum & crescent finial."""
    spring_y = base_y - drum_h
    apex_y = spring_y - dome_h
    lines: list[str] = [
        f'<g>',
        # Octagonal/cylindrical drum with horizontal cornice trim
        f'<rect x="{cx - radius_x * 0.98:.1f}" y="{spring_y:.1f}" width="{radius_x * 1.96:.1f}" height="{drum_h:.1f}" '
        f'fill="#091322" stroke="{rim_color}" stroke-width="1.6"/>',
        f'<line x1="{cx - radius_x:.1f}" y1="{spring_y + 8:.1f}" x2="{cx + radius_x:.1f}" y2="{spring_y + 8:.1f}" '
        f'stroke="{rim_color}" stroke-width="1.0" opacity="0.55"/>',
    ]
    # Clerestory arched windows along the drum
    span = radius_x * 1.66
    step_x = span / max(1, arcade_arches)
    for i in range(arcade_arches):
        wx = cx - span * 0.5 + (i + 0.5) * step_x
        lines.append(
            f'<rect x="{wx - 6.5:.1f}" y="{spring_y + 14:.1f}" width="13" height="{max(12.0, drum_h - 20):.1f}" rx="6.5" '
            f'fill="#ffe5a3" opacity="{0.28 + (i % 2) * 0.16:.2f}" stroke="{rim_color}" stroke-width="0.9"/>'
        )
    # Grand sculpted dome profile
    lines.append(
        f'<path d="M{cx - radius_x:.1f} {spring_y:.1f} '
        f'C{cx - radius_x * 1.06:.1f} {spring_y - dome_h * 0.58:.1f} {cx - radius_x * 0.36:.1f} {apex_y + 12:.1f} {cx:.1f} {apex_y:.1f} '
        f'C{cx + radius_x * 0.36:.1f} {apex_y + 12:.1f} {cx + radius_x * 1.06:.1f} {spring_y - dome_h * 0.58:.1f} {cx + radius_x:.1f} {spring_y:.1f} Z" '
        f'fill="{fill}" stroke="{rim_color}" stroke-width="2.2"/>'
    )
    # Structural curved masonry ribs converging at dome apex
    half_ribs = ribs // 2
    for r in range(-half_ribs, half_ribs + 1):
        frac = r / max(1, half_ribs)
        ctrl_x = cx + frac * radius_x * 0.88
        end_x = cx + frac * radius_x * 0.86
        op = 0.50 if r == 0 else 0.32
        lines.append(
            f'<path d="M{cx:.1f} {apex_y + 3:.1f} Q{ctrl_x:.1f} {spring_y - dome_h * 0.55:.1f} {end_x:.1f} {spring_y:.1f}" '
            f'fill="none" stroke="{rim_color}" stroke-width="1.3" opacity="{op:.2f}"/>'
        )
    # Golden finial & crescent
    lines.extend([
        f'<line x1="{cx:.1f}" y1="{apex_y:.1f}" x2="{cx:.1f}" y2="{apex_y - fin_h:.1f}" stroke="#ffe5a3" stroke-width="2.4" stroke-linecap="round"/>',
        f'<circle cx="{cx:.1f}" cy="{apex_y - fin_h * 0.38:.1f}" r="4.8" fill="#ffe5a3"/>',
        f'<circle cx="{cx:.1f}" cy="{apex_y - fin_h * 0.68:.1f}" r="3.4" fill="#fffbeb"/>',
        f'<path d="M{cx - 7:.1f} {apex_y - fin_h - 1:.1f} A11 11 0 1 0 {cx + 9:.1f} {apex_y - fin_h + 1:.1f} '
        f'A8.5 8.5 0 1 1 {cx - 7:.1f} {apex_y - fin_h - 1:.1f} Z" fill="#ffe5a3"/>',
        f'</g>',
    ])
    return "".join(lines)


def build_arcade_courtyard_svg(
    *,
    gy: float = 1064.0,
    arch_count: int = 5,
    rim_color: str = "#ffe5a3",
    teal: str = "#99f6e4",
    fill: str = "#0c1729",
    top_y: float = 650.0,
    floor_y: float = 955.0,
    marble_floor: bool = True,
) -> str:
    """Layered Islamic courtyard arcade with ablaq stone voussoirs, capitals, balustrade & tiled floor."""
    left_x = 110.0
    right_x = 970.0
    span = (right_x - left_x) / max(1, arch_count)
    lines: list[str] = [
        f'<g>',
        # Shaded colonnade backing wall + cornice frieze band
        f'<rect x="{left_x - 36:.1f}" y="{top_y - 36:.1f}" width="{right_x - left_x + 72:.1f}" height="{floor_y - top_y + 36:.1f}" '
        f'fill="#070e1b" stroke="{rim_color}" stroke-width="1.3" opacity="0.90"/>',
        f'<rect x="{left_x - 42:.1f}" y="{top_y - 50:.1f}" width="{right_x - left_x + 84:.1f}" height="22" '
        f'fill="#101e36" stroke="{rim_color}" stroke-width="1.4"/>',
    ]
    # Crenellated saw-tooth Islamic roofline parapet merlons
    for mx in range(int(left_x - 30), int(right_x + 25), 34):
        lines.append(
            f'<polygon points="{mx},{top_y - 50:.1f} {mx + 12},{top_y - 66:.1f} {mx + 24},{top_y - 50:.1f}" '
            f'fill="#0f1c32" stroke="{rim_color}" stroke-width="1.0" opacity="0.82"/>'
        )

    for i in range(arch_count):
        ax = left_x + i * span
        bx = ax + span
        cx = (ax + bx) * 0.5
        col_w = 15.0
        arch_top = top_y + 10
        spring_y = top_y + (floor_y - top_y) * 0.34
        inner_l = ax + col_w * 0.65
        inner_r = bx - col_w * 0.65
        iw = (inner_r - inner_l) * 0.5
        # Glowing interior gallery bay recess + pointed horseshoe arch
        lines.extend([
            f'<path d="M{inner_l:.1f} {floor_y:.1f} L{inner_l:.1f} {spring_y:.1f} '
            f'Q{inner_l + iw * 0.25:.1f} {arch_top + 12:.1f} {cx:.1f} {arch_top:.1f} '
            f'Q{inner_r - iw * 0.25:.1f} {arch_top + 12:.1f} {inner_r:.1f} {spring_y:.1f} L{inner_r:.1f} {floor_y:.1f} Z" '
            f'fill="{fill}" stroke="{rim_color}" stroke-width="1.8"/>',
            # Recessed inner golden-lit sanctuary arch shadow
            f'<path d="M{inner_l + 10:.1f} {floor_y:.1f} L{inner_l + 10:.1f} {spring_y + 8:.1f} '
            f'Q{cx:.1f} {arch_top + 18:.1f} {inner_r - 10:.1f} {spring_y + 8:.1f} L{inner_r - 10:.1f} {floor_y:.1f} Z" '
            f'fill="#112039" opacity="0.72" stroke="{teal}" stroke-width="0.9"/>',
            # Spandrel rosette medallions left & right above arch haunch
            f'<circle cx="{inner_l + 14:.1f}" cy="{arch_top + 12:.1f}" r="5.5" fill="none" stroke="{rim_color}" stroke-width="1.0" opacity="0.62"/>',
            f'<circle cx="{inner_r - 14:.1f}" cy="{arch_top + 12:.1f}" r="5.5" fill="none" stroke="{rim_color}" stroke-width="1.0" opacity="0.62"/>',
        ])

    # Carved columns with plinths and molded muqarnas capitals on every pier
    for j in range(arch_count + 1):
        px = left_x + j * span
        lines.extend([
            f'<rect x="{px - 10:.1f}" y="{floor_y - 16:.1f}" width="20" height="16" fill="#13223b" stroke="{rim_color}" stroke-width="1.1"/>',
            f'<rect x="{px - 6.5:.1f}" y="{top_y + 62:.1f}" width="13" height="{floor_y - top_y - 78:.1f}" fill="#0b1526" stroke="{rim_color}" stroke-width="1.1"/>',
            f'<polygon points="{px - 12:.1f},{top_y + 44:.1f} {px + 12:.1f},{top_y + 44:.1f} {px + 8:.1f},{top_y + 62:.1f} {px - 8:.1f},{top_y + 62:.1f}" '
            f'fill="#152744" stroke="{rim_color}" stroke-width="1.2"/>',
        ])

    if marble_floor:
        lines.append(f'<rect x="0" y="{floor_y:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="#070e1b" stroke="{rim_color}" stroke-width="1.4"/>')
        # Perspective marble floor perspective grid seams
        for dx in range(-440, 480, 110):
            x_top = 540 + dx
            x_bot = 540 + dx * 1.65
            lines.append(
                f'<line x1="{x_top:.1f}" y1="{floor_y:.1f}" x2="{x_bot:.1f}" y2="1090" stroke="{rim_color}" stroke-width="0.9" opacity="0.22"/>'
            )
        for ry in (floor_y + 24, floor_y + 56, floor_y + 96):
            lines.append(
                f'<line x1="0" y1="{ry:.1f}" x2="1080" y2="{ry:.1f}" stroke="{teal}" stroke-width="0.8" opacity="0.16"/>'
            )
    lines.append("</g>")
    return "".join(lines)


def build_kaaba_sanctuary_svg(
    *,
    gy: float = 1064.0,
    rim_color: str = "#f4c465",
    accent: str = "#ffe5a3",
    kiswah_id: str = "sh-b22-kiswah",
) -> str:
    """Monumental 3D-beveled Sacred Kaaba, Masjid al-Haram colonnade, Hatim, Maqam Ibrahim & twin minarets."""
    lines: list[str] = [
        "<g>",
        # Stepped Harbor Colonnade behind the Mataf
        build_arcade_courtyard_svg(gy=gy, arch_count=6, rim_color=rim_color, teal="#99f6e4", top_y=795, floor_y=gy, marble_floor=False),
        # Twin grand 3-tier Masjid al-Haram minarets
        build_tiered_minaret_svg(165, gy, height=690, width=42, rim_color=rim_color, tiers=3, crescent_r=9.5),
        build_tiered_minaret_svg(915, gy, height=690, width=42, rim_color=rim_color, tiers=3, crescent_r=9.5),
        # Expansive white-lit marble Mataf plaza with concentric tawaf rings
        f'<ellipse cx="540" cy="{gy + 4:.1f}" rx="440" ry="26" fill="#091322" stroke="{accent}" stroke-width="1.4" opacity="0.92"/>',
        f'<ellipse cx="540" cy="{gy + 2:.1f}" rx="370" ry="18" fill="none" stroke="{rim_color}" stroke-width="1.0" stroke-dasharray="14 10" opacity="0.35"/>',
        f'<ellipse cx="540" cy="{gy:.1f}" rx="290" ry="12" fill="none" stroke="#99f6e4" stroke-width="0.9" stroke-dasharray="8 8" opacity="0.30"/>',
        # Hijr Ismail (Al-Hatim) semi-circular low marble sanctuary wall left of the Kaaba
        f'<path d="M275 {gy:.1f} L275 {gy - 42:.1f} Q325 {gy - 52:.1f} 375 {gy - 42:.1f} L375 {gy:.1f} Z" '
        f'fill="#111d33" stroke="{accent}" stroke-width="1.8" opacity="0.95"/>',
        f'<rect x="319" y="{gy - 66:.1f}" width="12" height="24" rx="2" fill="#0c1527" stroke="{accent}" stroke-width="1.2"/>',
        f'<circle cx="325" cy="{gy - 70:.1f}" r="4.5" fill="#fffbeb" opacity="0.88"/>',
        # 3D Perspective Kaaba: Left foreshortened shaded face + Front Kiswah elevation
        # Left oblique masonry wall (from x=382..422) giving true architectural volume
        f'<polygon points="382,{gy - 285:.1f} 422,{gy - 304:.1f} 422,{gy:.1f} 382,{gy - 14:.1f}" '
        f'fill="#03050a" stroke="{rim_color}" stroke-width="1.5"/>',
        # Oblique Kiswah belt on left wall
        f'<polygon points="382,{gy - 216:.1f} 422,{gy - 232:.1f} 422,{gy - 202:.1f} 382,{gy - 188:.1f}" '
        f'fill="{rim_color}" opacity="0.62"/>',
        # Main Front Kaaba elevation (422..682, top gy-304)
        f'<rect x="422" y="{gy - 304:.1f}" width="260" height="304" fill="#050810" stroke="{accent}" stroke-width="2.0"/>',
        # White/gold sloped marble Shadharwan base skirting
        f'<polygon points="376,{gy:.1f} 422,{gy - 16:.1f} 682,{gy - 16:.1f} 690,{gy:.1f}" '
        f'fill="#162238" stroke="{accent}" stroke-width="1.4"/>',
        # Golden Mizab al-Rahmah rainwater spout jutting cleanly toward Al-Hatim
        f'<path d="M422 {gy - 300:.1f} L372 {gy - 294:.1f} L372 {gy - 286:.1f} L422 {gy - 290:.1f} Z" '
        f'fill="{accent}" stroke="#fffbeb" stroke-width="1.0"/>',
        # Embroidered Kiswah Hizam golden calligraphic belt (#sh-b22-kiswah) with repeating cartouches
        f'<g id="{kiswah_id}">',
        f'<rect x="422" y="{gy - 232:.1f}" width="260" height="30" fill="{rim_color}" opacity="0.86"/>',
        f'<line x1="426" y1="{gy - 227:.1f}" x2="678" y2="{gy - 227:.1f}" stroke="#050810" stroke-width="1.3" opacity="0.72"/>',
        f'<line x1="426" y1="{gy - 207:.1f}" x2="678" y2="{gy - 207:.1f}" stroke="#050810" stroke-width="1.3" opacity="0.72"/>',
    ]
    for cx_m in (455, 505, 552, 600, 648):
        lines.append(
            f'<rect x="{cx_m - 17}" y="{gy - 224:.1f}" width="34" height="14" rx="5" fill="#050810" opacity="0.52" stroke="#fffbeb" stroke-width="0.9"/>'
        )
    # Embroidered Sitara drape above Bab al-Kaaba + glowing corner rosettes (Samadiyyah)
    lines.extend([
        f'<rect x="578" y="{gy - 202:.1f}" width="56" height="58" rx="4" fill="#1b1407" stroke="{accent}" stroke-width="1.5"/>',
        f'<circle cx="606" cy="{gy - 174:.1f}" r="14" fill="none" stroke="{accent}" stroke-width="1.4" opacity="0.90"/>',
        f'<circle cx="468" cy="{gy - 165:.1f}" r="11" fill="none" stroke="{rim_color}" stroke-width="1.3" opacity="0.75"/>',
        f'<circle cx="515" cy="{gy - 165:.1f}" r="11" fill="none" stroke="{rim_color}" stroke-width="1.3" opacity="0.75"/>',
        '</g>',
        # Bab al-Kaaba sculpted golden double door with recessed arch panels & threshold
        f'<rect x="583" y="{gy - 138:.1f}" width="46" height="92" rx="2" fill="#1a1205" stroke="{accent}" stroke-width="2.2"/>',
        f'<line x1="606" y1="{gy - 136:.1f}" x2="606" y2="{gy - 46:.1f}" stroke="{accent}" stroke-width="1.4"/>',
        f'<rect x="588" y="{gy - 128:.1f}" width="14" height="34" fill="#f4c465" opacity="0.32" stroke="{accent}" stroke-width="1.0"/>',
        f'<rect x="610" y="{gy - 128:.1f}" width="14" height="34" fill="#f4c465" opacity="0.32" stroke="{accent}" stroke-width="1.0"/>',
        f'<rect x="588" y="{gy - 86:.1f}" width="14" height="32" fill="#f4c465" opacity="0.26" stroke="{accent}" stroke-width="1.0"/>',
        f'<rect x="610" y="{gy - 86:.1f}" width="14" height="32" fill="#f4c465" opacity="0.26" stroke="{accent}" stroke-width="1.0"/>',
        # Hajar al-Aswad (Black Stone) silver corner bezel on bottom-right corner
        f'<ellipse cx="677" cy="{gy - 66:.1f}" rx="8" ry="12" fill="#1e293b" stroke="#e2e8f0" stroke-width="1.8"/>',
        f'<ellipse cx="677" cy="{gy - 66:.1f}" rx="4" ry="6.5" fill="#050810"/>',
        # Ornate octagonal Maqam Ibrahim crystal-and-gold cupola beside Kaaba
        f'<rect x="720" y="{gy - 16:.1f}" width="64" height="16" rx="2" fill="#111d33" stroke="{accent}" stroke-width="1.3"/>',
        f'<rect x="730" y="{gy - 88:.1f}" width="44" height="72" fill="#0e1c33" stroke="{accent}" stroke-width="1.6"/>',
        f'<line x1="744" y1="{gy - 88:.1f}" x2="744" y2="{gy - 16:.1f}" stroke="{rim_color}" stroke-width="1.0" opacity="0.68"/>',
        f'<line x1="760" y1="{gy - 88:.1f}" x2="760" y2="{gy - 16:.1f}" stroke="{rim_color}" stroke-width="1.0" opacity="0.68"/>',
        f'<path d="M726 {gy - 88:.1f} Q752 {gy - 128:.1f} 778 {gy - 88:.1f} Z" fill="#1b1407" stroke="#fffbeb" stroke-width="1.8"/>',
        f'<line x1="752" y1="{gy - 114:.1f}" x2="752" y2="{gy - 134:.1f}" stroke="#ffe5a3" stroke-width="1.8"/>',
        f'<circle cx="752" cy="{gy - 124:.1f}" r="3.2" fill="#fffbeb"/>',
        "</g>",
    ])
    return "".join(lines)


def build_stone_well_pavilion_svg(
    cx: float,
    base_y: float,
    *,
    prefix: str = "sh-b43",
    rim_color: str = "#f4c465",
    water_color: str = "#99f6e4",
    ripple_count: int = 4,
) -> str:
    """Coursed limestone masonry wellhead, carved Islamic arch soffit canopy, spoked pulley, droplets & wet reflections."""
    well_w = 240.0
    wl = cx - well_w * 0.5
    wr = cx + well_w * 0.5
    top_coping_y = base_y - 78.0
    pillar_top_y = base_y - 238.0
    canopy_top_y = base_y - 318.0
    pulley_cy = base_y - 222.0
    pulley_r = 20.0
    bucket_top_y = top_coping_y - 46.0

    ripples = "".join(
        f'<ellipse id="{prefix}-rip-{i}" cx="{cx:.1f}" cy="{top_coping_y + 10:.1f}" '
        f'rx="{76 + i * 24:.1f}" ry="{14 + i * 5.2:.1f}" fill="none" stroke="{water_color}" '
        f'stroke-width="{1.9 - i * 0.16:.2f}" opacity="{0.70 - i * 0.08:.2f}"/>'
        for i in range(ripple_count)
    )

    # 4 staggered running-bond limestone ashlar courses with subtle mortar recesses & bevel rim ticks
    drum_top_y = top_coping_y + 14.0
    drum_bot_y = base_y - 22.0
    course_count = 4
    course_h = (drum_bot_y - drum_top_y) / course_count
    stone_joints: list[str] = []
    for row_idx in range(course_count):
        ry_top = drum_top_y + row_idx * course_h
        ry_bot = ry_top + course_h
        if row_idx > 0:
            stone_joints.append(
                f'<line x1="{wl + 3:.1f}" y1="{ry_top:.1f}" x2="{wr - 3:.1f}" y2="{ry_top:.1f}" '
                f'stroke="#050b16" stroke-width="1.4" opacity="0.65"/>'
            )
            stone_joints.append(
                f'<line x1="{wl + 6:.1f}" y1="{ry_top + 1.4:.1f}" x2="{wr - 6:.1f}" y2="{ry_top + 1.4:.1f}" '
                f'stroke="{rim_color}" stroke-width="0.85" opacity="0.30"/>'
            )
        offset = 18.0 if row_idx % 2 == 0 else 38.0
        for col_idx, jx in enumerate(range(int(wl + offset), int(wr - 12), 40)):
            # Subtle alternating block face highlight on right half (consistent key-light from upper-right)
            if jx > cx - 20 and (row_idx + col_idx) % 2 == 0:
                bw = min(38.0, (wr - 4.0) - jx)
                stone_joints.append(
                    f'<rect x="{jx + 1:.1f}" y="{ry_top + 1.8:.1f}" width="{bw:.1f}" height="{course_h - 3.0:.1f}" '
                    f'fill="{rim_color}" opacity="0.06"/>'
                )
            stone_joints.append(
                f'<line x1="{jx}" y1="{ry_top + 0.8:.1f}" x2="{jx}" y2="{ry_bot:.1f}" '
                f'stroke="#050b16" stroke-width="1.3" opacity="0.62"/>'
            )
            stone_joints.append(
                f'<line x1="{jx + 1.2}" y1="{ry_top + 1.5:.1f}" x2="{jx + 1.2}" y2="{ry_bot - 1.5:.1f}" '
                f'stroke="{rim_color}" stroke-width="0.7" opacity="0.26"/>'
            )
    # Carved diamond ashlar bosses on central front course
    for bx_off in (-72.0, 0.0, 72.0):
        my = drum_top_y + course_h * 1.5
        stone_joints.append(
            f'<polygon points="{cx + bx_off:.1f},{my - 4.5:.1f} {cx + bx_off + 6.5:.1f},{my:.1f} '
            f'{cx + bx_off:.1f},{my + 4.5:.1f} {cx + bx_off - 6.5:.1f},{my:.1f}" '
            f'fill="none" stroke="{rim_color}" stroke-width="0.9" opacity="{0.48 if bx_off >= 0 else 0.28:.2f}"/>'
        )

    # 8 radial turned spokes on the wooden pulley wheel
    pulley_spokes = "".join(
        f'<line x1="{cx:.1f}" y1="{pulley_cy:.1f}" '
        f'x2="{cx + math.cos(math.radians(a)) * (pulley_r - 3.5):.1f}" '
        f'y2="{pulley_cy + math.sin(math.radians(a)) * (pulley_r - 3.5):.1f}" '
        f'stroke="{rim_color}" stroke-width="1.35" opacity="0.82"/>'
        for a in range(0, 360, 45)
    )

    # Braided rope twist ticks overlaid behind/on top of rope line (zero conflict with #prefix-rope ID)
    rope_top_y = pulley_cy + pulley_r - 2.0
    rope_bot_y = bucket_top_y + 1.0
    rope_twists = "".join(
        f'<line x1="{cx - 2.2:.1f}" y1="{ry:.1f}" x2="{cx + 2.2:.1f}" y2="{ry + 4.5:.1f}" '
        f'stroke="#b45309" stroke-width="1.0" opacity="0.68"/>'
        for ry in range(int(rope_top_y + 4), int(rope_bot_y - 4), 7)
    )

    # Decorative scalloped soffit bead trim hugging exact inner quadratic arch curve
    soffit_beads = "".join(
        f'<circle cx="{cx + bx:.1f}" cy="{(pillar_top_y - 1.0) - 24.5 * (1.0 - (bx / 92.0) ** 2):.1f}" r="2.1" '
        f'fill="{water_color}" opacity="0.62"/>'
        for bx in (-72, -52, -32, -12, 12, 32, 52, 72)
    )

    # Vertical seams on stepped plinth apron
    plinth_seams = "".join(
        f'<line x1="{sx:.1f}" y1="{base_y - 12:.1f}" x2="{sx:.1f}" y2="{base_y + 3:.1f}" stroke="#050b16" stroke-width="1.2" opacity="0.62"/>'
        for sx in (wl - 18, wl + 34, cx - 22, cx + 38, wr - 30, wr + 20)
    )

    lines: list[str] = [
        "<g>",
        # Ground ambient bounce glow + layered #sh-shadow-ao contact shadows
        f'<ellipse cx="{cx:.1f}" cy="{base_y + 2:.1f}" rx="205" ry="22" fill="url(#sh-dome-glow)" opacity="0.46"/>',
        f'<ellipse cx="{cx:.1f}" cy="{base_y + 3:.1f}" rx="194" ry="15" fill="url(#sh-shadow-ao)" opacity="0.88"/>',
        f'<ellipse cx="{cx - 10:.1f}" cy="{base_y + 1:.1f}" rx="152" ry="9.5" fill="url(#sh-shadow-ao)" opacity="0.72"/>',
        # Wet stone puddles reflecting ambient lantern & spring water glow (#sh-reflection-fade, native downward)
        f'<g opacity="0.50">',
        f'<ellipse cx="{cx - 118:.1f}" cy="{base_y + 8:.1f}" rx="46" ry="7.5" fill="url(#sh-reflection-fade)"/>',
        f'<ellipse cx="{cx - 118:.1f}" cy="{base_y + 7.5:.1f}" rx="34" ry="4.0" fill="{water_color}" opacity="0.16"/>',
        f'<ellipse cx="{cx + 96:.1f}" cy="{base_y + 9:.1f}" rx="56" ry="8.0" fill="url(#sh-reflection-fade)"/>',
        f'<ellipse cx="{cx + 96:.1f}" cy="{base_y + 8.0:.1f}" rx="40" ry="4.2" fill="{water_color}" opacity="0.18"/>',
        f'<line x1="{cx - 144:.1f}" y1="{base_y + 7.5:.1f}" x2="{cx - 96:.1f}" y2="{base_y + 7.5:.1f}" stroke="{water_color}" stroke-width="0.9" opacity="0.34"/>',
        f'<line x1="{cx + 68:.1f}" y1="{base_y + 8.0:.1f}" x2="{cx + 126:.1f}" y2="{base_y + 8.0:.1f}" stroke="#ffe5a3" stroke-width="0.9" opacity="0.32"/>',
        f'</g>',
        # Two-tier stepped coursed limestone plinth apron
        f'<rect x="{wl - 46:.1f}" y="{base_y - 12:.1f}" width="{well_w + 92:.1f}" height="15" rx="3" '
        f'fill="#091322" stroke="{rim_color}" stroke-width="1.35"/>',
        f'<line x1="{wl - 44:.1f}" y1="{base_y - 10.8:.1f}" x2="{wr + 44:.1f}" y2="{base_y - 10.8:.1f}" '
        f'stroke="#ffe5a3" stroke-width="1.0" opacity="0.44"/>',
        *plinth_seams,
        f'<rect x="{wl - 24:.1f}" y="{base_y - 22:.1f}" width="{well_w + 48:.1f}" height="11" rx="2" '
        f'fill="#0e1b30" stroke="{rim_color}" stroke-width="1.3"/>',
        f'<line x1="{wl - 22:.1f}" y1="{base_y - 20.8:.1f}" x2="{wr + 22:.1f}" y2="{base_y - 20.8:.1f}" '
        f'stroke="#ffe5a3" stroke-width="0.95" opacity="0.48"/>',
        # Soft interior water-bounce light haze rising gently inside pavilion arch
        f'<polygon points="{wl + 36:.1f},{pillar_top_y + 8:.1f} {wr - 36:.1f},{pillar_top_y + 8:.1f} '
        f'{wr - 16:.1f},{top_coping_y + 12:.1f} {wl + 16:.1f},{top_coping_y + 12:.1f}" '
        f'fill="url(#sh-ray-soft-teal)" opacity="0.22"/>',
        # Twin sculpted fluted stone canopy pillars (left shaded, right key-lit bevels)
        # Left pillar
        f'<rect x="{wl + 12:.1f}" y="{pillar_top_y:.1f}" width="22" height="{base_y - 22 - pillar_top_y:.1f}" fill="#0c172a" stroke="{rim_color}" stroke-width="1.5"/>',
        f'<rect x="{wl + 24:.1f}" y="{pillar_top_y + 2:.1f}" width="9" height="{base_y - 24 - pillar_top_y:.1f}" fill="#152640" opacity="0.80"/>',
        f'<line x1="{wl + 19:.1f}" y1="{pillar_top_y + 14:.1f}" x2="{wl + 19:.1f}" y2="{top_coping_y - 6:.1f}" stroke="{rim_color}" stroke-width="0.85" opacity="0.34"/>',
        f'<line x1="{wl + 27:.1f}" y1="{pillar_top_y + 14:.1f}" x2="{wl + 27:.1f}" y2="{top_coping_y - 6:.1f}" stroke="#ffe5a3" stroke-width="0.85" opacity="0.44"/>',
        f'<rect x="{wl + 8:.1f}" y="{pillar_top_y + 12:.1f}" width="30" height="5" rx="1" fill="#172a46" stroke="{rim_color}" stroke-width="1.0"/>',
        # Right pillar
        f'<rect x="{wr - 34:.1f}" y="{pillar_top_y:.1f}" width="22" height="{base_y - 22 - pillar_top_y:.1f}" fill="#0e1b30" stroke="{rim_color}" stroke-width="1.5"/>',
        f'<rect x="{wr - 21:.1f}" y="{pillar_top_y + 2:.1f}" width="8" height="{base_y - 24 - pillar_top_y:.1f}" fill="#1b3152" opacity="0.86"/>',
        f'<line x1="{wr - 27:.1f}" y1="{pillar_top_y + 14:.1f}" x2="{wr - 27:.1f}" y2="{top_coping_y - 6:.1f}" stroke="{rim_color}" stroke-width="0.85" opacity="0.34"/>',
        f'<line x1="{wr - 19:.1f}" y1="{pillar_top_y + 14:.1f}" x2="{wr - 19:.1f}" y2="{top_coping_y - 6:.1f}" stroke="#ffe5a3" stroke-width="0.9" opacity="0.54"/>',
        f'<rect x="{wr - 38:.1f}" y="{pillar_top_y + 12:.1f}" width="30" height="5" rx="1" fill="#172a46" stroke="{rim_color}" stroke-width="1.0"/>',
        # Stepped carved muqarnas capitals
        f'<polygon points="{wl + 4:.1f},{pillar_top_y - 2:.1f} {wl + 42:.1f},{pillar_top_y - 2:.1f} {wl + 36:.1f},{pillar_top_y + 12:.1f} {wl + 10:.1f},{pillar_top_y + 12:.1f}" fill="#172844" stroke="#ffe5a3" stroke-width="1.25"/>',
        f'<polygon points="{wr - 42:.1f},{pillar_top_y - 2:.1f} {wr - 4:.1f},{pillar_top_y - 2:.1f} {wr - 10:.1f},{pillar_top_y + 12:.1f} {wr - 36:.1f},{pillar_top_y + 12:.1f}" fill="#172844" stroke="#ffe5a3" stroke-width="1.25"/>',
        # Horizontal timber crossbar & diagonal carved knee braces supporting pulley
        f'<rect x="{wl + 32:.1f}" y="{pillar_top_y - 10:.1f}" width="{well_w - 64:.1f}" height="10" rx="2" fill="#182336" stroke="{rim_color}" stroke-width="1.2"/>',
        f'<polygon points="{wl + 34:.1f},{pillar_top_y + 26:.1f} {wl + 34:.1f},{pillar_top_y:.1f} {wl + 62:.1f},{pillar_top_y:.1f} {wl + 52:.1f},{pillar_top_y + 8:.1f}" fill="#152339" stroke="{rim_color}" stroke-width="1.0"/>',
        f'<polygon points="{wr - 34:.1f},{pillar_top_y + 26:.1f} {wr - 34:.1f},{pillar_top_y:.1f} {wr - 62:.1f},{pillar_top_y:.1f} {wr - 52:.1f},{pillar_top_y + 8:.1f}" fill="#152339" stroke="{rim_color}" stroke-width="1.0"/>',
        # Sculpted pavilion gable roof with deep shaded arch soffit barrel depth
        f'<path d="M{wl - 18:.1f} {pillar_top_y - 2:.1f} L{wr + 18:.1f} {pillar_top_y - 2:.1f} L{wr + 4:.1f} {pillar_top_y - 40:.1f} '
        f'Q{cx:.1f} {canopy_top_y - 4:.1f} {wl - 4:.1f} {pillar_top_y - 40:.1f} Z" fill="#0b1526" stroke="#ffe5a3" stroke-width="2.0"/>',
        # Roof ribs & right-side key-light bevel highlight on canopy slope
        f'<path d="M{cx:.1f} {canopy_top_y + 10:.1f} Q{cx + 58:.1f} {pillar_top_y - 42:.1f} {wr + 4:.1f} {pillar_top_y - 40:.1f}" fill="none" stroke="#fff3c4" stroke-width="1.8" opacity="0.56"/>',
        f'<path d="M{cx:.1f} {canopy_top_y + 12:.1f} Q{cx - 56:.1f} {pillar_top_y - 40:.1f} {wl + 8:.1f} {pillar_top_y - 16:.1f}" fill="none" stroke="{rim_color}" stroke-width="1.0" opacity="0.34"/>',
        f'<path d="M{cx:.1f} {canopy_top_y + 12:.1f} Q{cx - 26:.1f} {pillar_top_y - 36:.1f} {cx - 54:.1f} {pillar_top_y - 4:.1f}" fill="none" stroke="{rim_color}" stroke-width="0.9" opacity="0.28"/>',
        f'<path d="M{cx:.1f} {canopy_top_y + 12:.1f} Q{cx + 26:.1f} {pillar_top_y - 36:.1f} {cx + 54:.1f} {pillar_top_y - 4:.1f}" fill="none" stroke="{rim_color}" stroke-width="0.9" opacity="0.36"/>',
        # Carved cornice eaves band
        f'<rect x="{wl - 20:.1f}" y="{pillar_top_y - 12:.1f}" width="{well_w + 40:.1f}" height="10" rx="2" fill="#13223a" stroke="{rim_color}" stroke-width="1.25"/>',
        # Dark recessed inner arch soffit giving architectural thickness
        f'<path d="M{wl + 26:.1f} {pillar_top_y - 2:.1f} Q{cx:.1f} {pillar_top_y - 54:.1f} {wr - 26:.1f} {pillar_top_y - 2:.1f} '
        f'L{wr - 36:.1f} {pillar_top_y + 6:.1f} Q{cx:.1f} {pillar_top_y - 42:.1f} {wl + 36:.1f} {pillar_top_y + 6:.1f} Z" fill="#050b16" opacity="0.86"/>',
        f'<path d="M{wl + 28:.1f} {pillar_top_y - 1:.1f} Q{cx:.1f} {pillar_top_y - 50:.1f} {wr - 28:.1f} {pillar_top_y - 1:.1f}" fill="none" stroke="{water_color}" stroke-width="1.4" opacity="0.72"/>',
        soffit_beads,
        # Multi-sphere golden roof finial
        f'<line x1="{cx:.1f}" y1="{canopy_top_y + 14:.1f}" x2="{cx:.1f}" y2="{canopy_top_y - 20:.1f}" stroke="#ffe5a3" stroke-width="2.2" stroke-linecap="round"/>',
        f'<circle cx="{cx:.1f}" cy="{canopy_top_y - 4:.1f}" r="4.8" fill="#d4a24a" stroke="#fff3c4" stroke-width="0.9"/>',
        f'<circle cx="{cx:.1f}" cy="{canopy_top_y - 15:.1f}" r="3.4" fill="#fffbeb"/>',
        # Forged hanger bracket & detailed 8-spoke wooden pulley wheel
        f'<path d="M{cx - 5:.1f} {pillar_top_y - 10:.1f} L{cx - 5:.1f} {pulley_cy:.1f} M{cx + 5:.1f} {pillar_top_y - 10:.1f} L{cx + 5:.1f} {pulley_cy:.1f}" stroke="#cbd5e1" stroke-width="1.6" opacity="0.78"/>',
        f'<circle cx="{cx:.1f}" cy="{pulley_cy:.1f}" r="{pulley_r:.1f}" fill="#0c1526" stroke="#ffe5a3" stroke-width="2.4"/>',
        f'<circle cx="{cx:.1f}" cy="{pulley_cy:.1f}" r="{pulley_r - 3.6:.1f}" fill="#1a1612" stroke="{rim_color}" stroke-width="1.4"/>',
        # Rope loop wrapped cleanly over pulley groove
        f'<path d="M{cx - pulley_r + 1:.1f} {pulley_cy:.1f} A{pulley_r - 1:.1f} {pulley_r - 1:.1f} 0 0 1 {cx + pulley_r - 1:.1f} {pulley_cy:.1f}" fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.88"/>',
        pulley_spokes,
        f'<circle cx="{cx:.1f}" cy="{pulley_cy:.1f}" r="5.0" fill="#d4a24a" stroke="#fffbeb" stroke-width="1.2"/>',
        f'<circle cx="{cx:.1f}" cy="{pulley_cy:.1f}" r="2.0" fill="#0f172a"/>',
        # Braided suspension rope (#prefix-rope preserved as <line> with twist overlay)
        f'<line id="{prefix}-rope" x1="{cx:.1f}" y1="{rope_top_y:.1f}" x2="{cx:.1f}" y2="{rope_bot_y:.1f}" stroke="#ffe5a3" stroke-width="2.8" stroke-linecap="round"/>',
        rope_twists,
        # Hooped oak stave animated water bucket (#prefix-bucket, zero inline transform!) + clinging droplets
        f'<g id="{prefix}-bucket">',
        # Arched forged bail handle + side eyelet lugs
        f'<path d="M{cx - 16:.1f} {bucket_top_y + 1:.1f} Q{cx:.1f} {bucket_top_y - 20:.1f} {cx + 16:.1f} {bucket_top_y + 1:.1f}" fill="none" stroke="#ffe5a3" stroke-width="2.0"/>',
        f'<circle cx="{cx - 16:.1f}" cy="{bucket_top_y + 2:.1f}" r="2.2" fill="#d4a24a" stroke="#fff3c4" stroke-width="0.8"/>',
        f'<circle cx="{cx + 16:.1f}" cy="{bucket_top_y + 2:.1f}" r="2.2" fill="#d4a24a" stroke="#fff3c4" stroke-width="0.8"/>',
        # Tapered timber stave bucket body with left-to-right cylindrical shading
        f'<path d="M{cx - 19:.1f} {bucket_top_y:.1f} L{cx + 19:.1f} {bucket_top_y:.1f} '
        f'L{cx + 14:.1f} {bucket_top_y + 34:.1f} L{cx - 14:.1f} {bucket_top_y + 34:.1f} Z" fill="#162135" stroke="{water_color}" stroke-width="1.6"/>',
        f'<path d="M{cx + 3:.1f} {bucket_top_y + 1:.1f} L{cx + 18:.1f} {bucket_top_y + 1:.1f} '
        f'L{cx + 13:.1f} {bucket_top_y + 33:.1f} L{cx + 2:.1f} {bucket_top_y + 33:.1f} Z" fill="#2a3850" opacity="0.58"/>',
        # Vertical wood stave seams
        f'<line x1="{cx - 9:.1f}" y1="{bucket_top_y + 1:.1f}" x2="{cx - 7:.1f}" y2="{bucket_top_y + 33:.1f}" stroke="#060c18" stroke-width="1.0" opacity="0.65"/>',
        f'<line x1="{cx:.1f}" y1="{bucket_top_y + 1:.1f}" x2="{cx:.1f}" y2="{bucket_top_y + 33:.1f}" stroke="#060c18" stroke-width="1.0" opacity="0.65"/>',
        f'<line x1="{cx + 9:.1f}" y1="{bucket_top_y + 1:.1f}" x2="{cx + 7:.1f}" y2="{bucket_top_y + 33:.1f}" stroke="#060c18" stroke-width="1.0" opacity="0.55"/>',
        # Dual forged iron/brass hoops with rivets
        f'<line x1="{cx - 17.5:.1f}" y1="{bucket_top_y + 11:.1f}" x2="{cx + 17.5:.1f}" y2="{bucket_top_y + 11:.1f}" stroke="{rim_color}" stroke-width="2.4"/>',
        f'<line x1="{cx - 15.5:.1f}" y1="{bucket_top_y + 24:.1f}" x2="{cx + 15.5:.1f}" y2="{bucket_top_y + 24:.1f}" stroke="{rim_color}" stroke-width="2.4"/>',
        f'<circle cx="{cx + 9:.1f}" cy="{bucket_top_y + 11:.1f}" r="1.1" fill="#fffbeb"/>',
        f'<circle cx="{cx + 8:.1f}" cy="{bucket_top_y + 24:.1f}" r="1.1" fill="#fffbeb"/>',
        # Brimming luminous water meniscus
        f'<ellipse cx="{cx:.1f}" cy="{bucket_top_y:.1f}" rx="18" ry="3.8" fill="#0d4e56" stroke="{water_color}" stroke-width="1.2"/>',
        f'<path d="M{cx - 10:.1f} {bucket_top_y - 0.5:.1f} Q{cx + 2:.1f} {bucket_top_y + 2.2:.1f} {cx + 12:.1f} {bucket_top_y - 0.5:.1f}" fill="none" stroke="#fffbeb" stroke-width="1.2" opacity="0.72"/>',
        # Glistening hanging water droplets clinging under rim & dripping into the well pool
        f'<path d="M{cx - 9:.1f} {bucket_top_y + 34:.1f} Q{cx - 11:.1f} {bucket_top_y + 39:.1f} {cx - 9:.1f} {bucket_top_y + 42:.1f} Q{cx - 7:.1f} {bucket_top_y + 39:.1f} {cx - 9:.1f} {bucket_top_y + 34:.1f} Z" fill="#ccfbf1" opacity="0.90"/>',
        f'<path d="M{cx + 4:.1f} {bucket_top_y + 34:.1f} Q{cx + 1.5:.1f} {bucket_top_y + 41:.1f} {cx + 4:.1f} {bucket_top_y + 45:.1f} Q{cx + 6.5:.1f} {bucket_top_y + 41:.1f} {cx + 4:.1f} {bucket_top_y + 34:.1f} Z" fill="#fffbeb" opacity="0.92"/>',
        f'<ellipse cx="{cx + 4:.1f}" cy="{bucket_top_y + 52:.1f}" rx="1.6" ry="2.8" fill="#ccfbf1" opacity="0.76"/>',
        f'<ellipse cx="{cx - 3:.1f}" cy="{bucket_top_y + 58:.1f}" rx="1.3" ry="2.2" fill="{water_color}" opacity="0.62"/>',
        f'</g>',
        # Ashlar coursed cylindrical limestone wellhead body (5 vertical shading bands)
        f'<rect x="{wl:.1f}" y="{drum_top_y:.1f}" width="{well_w:.1f}" height="{drum_bot_y - drum_top_y:.1f}" rx="4" fill="#0a1424" stroke="{rim_color}" stroke-width="1.8"/>',
        f'<rect x="{wl + 4:.1f}" y="{drum_top_y + 1:.1f}" width="44" height="{drum_bot_y - drum_top_y - 2:.1f}" fill="#050b16" opacity="0.58"/>',
        f'<rect x="{cx - 26:.1f}" y="{drum_top_y + 1:.1f}" width="78" height="{drum_bot_y - drum_top_y - 2:.1f}" fill="#14233b" opacity="0.54"/>',
        f'<rect x="{cx + 52:.1f}" y="{drum_top_y + 1:.1f}" width="54" height="{drum_bot_y - drum_top_y - 2:.1f}" fill="#1c3050" opacity="0.46"/>',
        # Damp darkened stone base course above apron
        f'<rect x="{wl + 2:.1f}" y="{drum_bot_y - 10:.1f}" width="{well_w - 4:.1f}" height="10" fill="#040a14" opacity="0.44"/>',
        *stone_joints,
        # Right-side bevel rim specular highlight on well drum edge
        f'<line x1="{wr - 1.5:.1f}" y1="{drum_top_y + 4:.1f}" x2="{wr - 1.5:.1f}" y2="{drum_bot_y - 4:.1f}" stroke="#ffe5a3" stroke-width="1.4" opacity="0.54"/>',
        # Sculpted double-tiered stone coping lip & deep jewel-teal rippling spring water
        f'<ellipse cx="{cx:.1f}" cy="{top_coping_y + 13:.1f}" rx="{well_w * 0.56:.1f}" ry="16.5" fill="#101e34" stroke="{rim_color}" stroke-width="1.6"/>',
        f'<ellipse cx="{cx:.1f}" cy="{top_coping_y + 10:.1f}" rx="{well_w * 0.54:.1f}" ry="15.5" fill="#182a45" stroke="#ffe5a3" stroke-width="2.0"/>',
        f'<ellipse cx="{cx:.1f}" cy="{top_coping_y + 10:.1f}" rx="{well_w * 0.43:.1f}" ry="11.2" fill="#05262e" stroke="{water_color}" stroke-width="1.6"/>',
        f'<ellipse cx="{cx:.1f}" cy="{top_coping_y + 10:.1f}" rx="{well_w * 0.28:.1f}" ry="7.2" fill="#0d4e58" opacity="0.55"/>',
        # Tiny splash caustic glint directly beneath dripping bucket
        f'<ellipse cx="{cx + 2:.1f}" cy="{top_coping_y + 10.5:.1f}" rx="8.0" ry="2.2" fill="#ccfbf1" opacity="0.62"/>',
        ripples,
        # Curved water coping rim specular arc (upper-right key-light)
        f'<path d="M{cx + 26:.1f} {top_coping_y + 1:.1f} Q{cx + 88:.1f} {top_coping_y + 2:.1f} {cx + 124:.1f} {top_coping_y + 10:.1f}" fill="none" stroke="#fffbeb" stroke-width="1.4" opacity="0.56" stroke-linecap="round"/>',
        # Ribbed terracotta pitcher seated flush on right apron step with grounded #sh-shadow-ao
        f'<g opacity="0.96">',
        f'<ellipse cx="{wr + 28:.1f}" cy="{base_y - 9:.1f}" rx="20" ry="4.5" fill="url(#sh-shadow-ao)" opacity="0.82"/>',
        f'<ellipse cx="{wr + 28:.1f}" cy="{base_y - 26:.1f}" rx="14.5" ry="17.5" fill="#152033" stroke="{rim_color}" stroke-width="1.45"/>',
        f'<path d="M{wr + 29:.1f} {base_y - 42:.1f} Q{wr + 41:.1f} {base_y - 26:.1f} {wr + 29:.1f} {base_y - 10:.1f}" fill="#324056" opacity="0.46"/>',
        f'<line x1="{wr + 16:.1f}" y1="{base_y - 31:.1f}" x2="{wr + 40:.1f}" y2="{base_y - 31:.1f}" stroke="{rim_color}" stroke-width="0.9" opacity="0.38"/>',
        f'<line x1="{wr + 15:.1f}" y1="{base_y - 23:.1f}" x2="{wr + 41:.1f}" y2="{base_y - 23:.1f}" stroke="{rim_color}" stroke-width="0.9" opacity="0.38"/>',
        f'<rect x="{wr + 22:.1f}" y="{base_y - 51:.1f}" width="12" height="11" fill="#182235" stroke="{rim_color}" stroke-width="1.3"/>',
        f'<ellipse cx="{wr + 28:.1f}" cy="{base_y - 51:.1f}" rx="8.5" ry="2.6" fill="#182235" stroke="#ffe5a3" stroke-width="1.2"/>',
        f'<path d="M{wr + 34:.1f} {base_y - 47:.1f} Q{wr + 49:.1f} {base_y - 37:.1f} {wr + 40:.1f} {base_y - 22:.1f}" fill="none" stroke="{rim_color}" stroke-width="1.8"/>',
        f'</g>',
        "</g>",
    ]
    return "".join(lines)


def build_perspective_colonnade_svg(
    *,
    gy: float = 1064.0,
    rim_color: str = "#f4c465",
    accent: str = "#fff3c4",
) -> str:
    """Fluted perspective sanctuary colonnade, vaulted ribs & glowing portal horizon."""
    tiers = [
        (115, 380, 48, gy - 380, "#0b1424"),
        (240, 465, 36, gy - 480, "#0d182b"),
        (345, 535, 26, gy - 565, "#101d32"),
        (425, 590, 18, gy - 630, "#122139"),
    ]
    lines: list[str] = [
        "<g>",
        # Grand vaulted arch framing the horizon sanctuary gate
        f'<path d="M445 {gy - 190:.1f} L445 645 Q540 535 635 645 L635 {gy - 190:.1f} Z" '
        f'fill="#091224" stroke="{accent}" stroke-width="2.0" opacity="0.90"/>',
        f'<polygon points="465,585 615,585 735,{gy:.1f} 345,{gy:.1f}" fill="url(#sh-beam-grad)" opacity="0.34" filter="url(#sh-soft-blur)"/>',
    ]
    # Left & Right receding columns with stepped plinths, vertical flutes & capitals
    for lx, top_y, col_w, col_h, cfill in tiers:
        rx = 1080 - lx - col_w
        bot_y = top_y + col_h
        for x0 in (lx, rx):
            lines.extend([
                f'<rect x="{x0 - 6}" y="{bot_y - 16}" width="{col_w + 12}" height="16" fill="#13223b" stroke="{rim_color}" stroke-width="1.3"/>',
                f'<rect x="{x0}" y="{top_y + 18}" width="{col_w}" height="{col_h - 34}" fill="{cfill}" stroke="{rim_color}" stroke-width="1.4"/>',
                f'<line x1="{x0 + col_w * 0.34:.1f}" y1="{top_y + 22}" x2="{x0 + col_w * 0.34:.1f}" y2="{bot_y - 18}" stroke="{rim_color}" stroke-width="0.9" opacity="0.35"/>',
                f'<line x1="{x0 + col_w * 0.66:.1f}" y1="{top_y + 22}" x2="{x0 + col_w * 0.66:.1f}" y2="{bot_y - 18}" stroke="{rim_color}" stroke-width="0.9" opacity="0.35"/>',
                f'<polygon points="{x0 - 8},{top_y} {x0 + col_w + 8},{top_y} {x0 + col_w + 2},{top_y + 18} {x0 - 2},{top_y + 18}" '
                f'fill="#162742" stroke="{accent}" stroke-width="1.4"/>',
            ])
        # Overhead architrave beam spanning across left & right tier
        lines.append(
            f'<path d="M{lx + col_w * 0.5:.1f} {top_y} Q540 {top_y - 54} {rx + col_w * 0.5:.1f} {top_y}" '
            f'fill="none" stroke="{rim_color}" stroke-width="1.5" opacity="0.52"/>'
        )
    # Perspective marble runway + floor joint lines
    lines.extend([
        f'<polygon points="95,{gy + 10:.1f} 985,{gy + 10:.1f} 655,{gy - 190:.1f} 425,{gy - 190:.1f}" '
        f'fill="#091222" stroke="{rim_color}" stroke-width="1.6"/>',
        f'<polygon points="485,{gy - 190:.1f} 595,{gy - 190:.1f} 695,{gy + 10:.1f} 385,{gy + 10:.1f}" '
        f'fill="url(#sh-beam-grad)" opacity="0.32"/>',
        f'<line x1="255" y1="{gy + 10:.1f}" x2="465" y2="{gy - 190:.1f}" stroke="{rim_color}" stroke-width="0.9" opacity="0.28"/>',
        f'<line x1="825" y1="{gy + 10:.1f}" x2="615" y2="{gy - 190:.1f}" stroke="{rim_color}" stroke-width="0.9" opacity="0.28"/>',
        f'<line x1="340" y1="{gy - 65:.1f}" x2="740" y2="{gy - 65:.1f}" stroke="{rim_color}" stroke-width="0.8" opacity="0.24"/>',
        f'<line x1="388" y1="{gy - 130:.1f}" x2="692" y2="{gy - 130:.1f}" stroke="{rim_color}" stroke-width="0.8" opacity="0.24"/>',
        "</g>",
    ])
    return "".join(lines)


def build_carved_arch_bridge_svg(
    *,
    deck_y: float = 922.0,
    arch_crown_y: float = 974.0,
    river_y: float = 1010.0,
    rim_color: str = "#f4c465",
    water_color: str = "#99f6e4",
) -> str:
    """Coursed stone bridge with radial voussoirs, keystone, shaded soffit, arch reflection & pier AO."""
    arch_lx, arch_rx = 210.0, 870.0
    arch_base_y = 1094.0
    # Quadratic Bezier arch apex at u = 0.5
    arch_apex_y = 0.5 * (arch_base_y + arch_crown_y)
    # Visible water band beneath the arch opening
    water_vis_y = max(river_y, arch_apex_y)

    def _deck_curve_y(x: float) -> float:
        t = (x - 540.0) / 540.0
        return deck_y - 2.0 + 20.0 * t * t

    def _arch_pt(u: float) -> tuple[float, float]:
        om = 1.0 - u
        x = om * om * arch_lx + 2.0 * om * u * 540.0 + u * u * arch_rx
        y = om * om * arch_base_y + 2.0 * om * u * arch_crown_y + u * u * arch_base_y
        return x, y

    def _arch_outward_normal(u: float) -> tuple[float, float]:
        dx = 660.0
        dy = 2.0 * (2.0 * u - 1.0) * (arch_base_y - arch_crown_y)
        # Tangent points left-to-right (+dx); outward-up normal is (dy, -dx)
        nx, ny = dy, -dx
        mag = math.hypot(nx, ny) or 1.0
        return nx / mag, ny / mag

    # Radial stone voussoirs (19 wedge blocks + slightly taller carved keystone at center index 9)
    n_voussoirs = 19
    voussoir_parts: list[str] = []
    for i in range(n_voussoirs):
        u0 = i / n_voussoirs
        u1 = (i + 1) / n_voussoirs
        um = (u0 + u1) * 0.5
        is_key = i == n_voussoirs // 2
        thick = 30.0 if is_key else 21.0
        x0, y0 = _arch_pt(u0)
        x1, y1 = _arch_pt(u1)
        nx0, ny0 = _arch_outward_normal(u0)
        nx1, ny1 = _arch_outward_normal(u1)
        ox0, oy0 = x0 + nx0 * thick, y0 + ny0 * thick
        ox1, oy1 = x1 + nx1 * thick, y1 + ny1 * thick
        v_fill = "#1e3250" if is_key else ("#15253e" if i % 2 == 0 else "#0f1c31")
        v_stroke = "#fff3c4" if is_key else rim_color
        v_sw = 1.65 if is_key else 1.05
        voussoir_parts.append(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {ox1:.1f},{oy1:.1f} {ox0:.1f},{oy0:.1f}" '
            f'fill="{v_fill}" stroke="{v_stroke}" stroke-width="{v_sw:.2f}" opacity="0.96"/>'
        )
        # Subtle carved diamond boss on central keystone
        if is_key:
            xm, ym = _arch_pt(um)
            nxm, nym = _arch_outward_normal(um)
            kx, ky = xm + nxm * (thick * 0.52), ym + nym * (thick * 0.52)
            voussoir_parts.append(
                f'<polygon points="{kx:.1f},{ky - 6:.1f} {kx + 5:.1f},{ky:.1f} {kx:.1f},{ky + 6:.1f} {kx - 5:.1f},{ky:.1f}" '
                f'fill="{rim_color}" fill-opacity="0.34" stroke="#fffbeb" stroke-width="1.0"/>'
            )

    # Shaded running-bond coursed masonry joints across left/right spandrels & outer abutments
    spandrel_joints: list[str] = []
    for row_idx, ry in enumerate((deck_y + 24, deck_y + 46, deck_y + 68, deck_y + 92, deck_y + 116)):
        if ry > 1086:
            continue
        # Left outer spandrel segment (kept outside arch curve)
        for jx in range(0 if row_idx % 2 == 0 else 28, 1080, 62):
            # Exclude pixels inside the arch opening below arch height at x=jx
            if arch_lx - 18 < jx < arch_rx + 18:
                u_est = max(0.0, min(1.0, (jx - arch_lx) / (arch_rx - arch_lx)))
                _, ay = _arch_pt(u_est)
                if ry > ay - 28:
                    continue
            top_lim = _deck_curve_y(jx) + 18.0
            if ry < top_lim:
                continue
            spandrel_joints.append(
                f'<line x1="{jx:.1f}" y1="{ry:.1f}" x2="{min(1080, jx + 58):.1f}" y2="{ry:.1f}" '
                f'stroke="{rim_color}" stroke-width="0.85" opacity="0.24"/>'
            )
            spandrel_joints.append(
                f'<line x1="{jx:.1f}" y1="{max(top_lim, ry - 20):.1f}" x2="{jx:.1f}" y2="{ry:.1f}" '
                f'stroke="#050b16" stroke-width="1.1" opacity="0.54"/>'
            )

    # Recessed balustrade stone newel piers & shaped balusters along curved deck
    balusters: list[str] = []
    for bx in range(90, 1000, 75):
        by = _deck_curve_y(float(bx))
        if bx in (90, 390, 690, 990):
            # Wider beveled newel pier with recessed panel & cap
            balusters.extend([
                f'<rect x="{bx - 8.5:.1f}" y="{by - 20:.1f}" width="17" height="36" rx="1.5" fill="#13223b" stroke="{rim_color}" stroke-width="1.2"/>',
                f'<rect x="{bx - 4.5:.1f}" y="{by - 14:.1f}" width="9" height="24" fill="#091322" stroke="{rim_color}" stroke-width="0.7" opacity="0.65"/>',
                f'<rect x="{bx - 11:.1f}" y="{by - 23:.1f}" width="22" height="5" rx="1" fill="#1b3052" stroke="#ffe5a3" stroke-width="1.0"/>',
            ])
        else:
            # Turned stone baluster with flared base & capital
            balusters.append(
                f'<path d="M{bx - 4.5:.1f} {by + 16:.1f} L{bx - 3.0:.1f} {by + 8:.1f} '
                f'Q{bx - 5.0:.1f} {by + 1:.1f} {bx - 2.6:.1f} {by - 8:.1f} L{bx - 4.2:.1f} {by - 13:.1f} '
                f'L{bx + 4.2:.1f} {by - 13:.1f} L{bx + 2.6:.1f} {by - 8:.1f} '
                f'Q{bx + 5.0:.1f} {by + 1:.1f} {bx + 3.0:.1f} {by + 8:.1f} L{bx + 4.5:.1f} {by + 16:.1f} Z" '
                f'fill="#14233b" stroke="{rim_color}" stroke-width="0.95" opacity="0.88"/>'
            )

    # Shimmering horizontal river surface ripples inside the arch span
    ripple_lines: list[str] = []
    if water_vis_y < 1090:
        span_h = max(8.0, 1090.0 - water_vis_y)
        for ri in range(6):
            frac = (ri + 0.35) / 6.0
            ry = water_vis_y + span_h * frac
            hw = 175.0 - ri * 14.0
            rx_off = (-18.0 if ri % 2 == 0 else 24.0)
            col = "#ffe5a3" if ri in (0, 2, 4) else water_color
            ripple_lines.append(
                f'<line x1="{540 + rx_off - hw:.1f}" y1="{ry:.1f}" x2="{540 + rx_off + hw:.1f}" y2="{ry:.1f}" '
                f'stroke="{col}" stroke-width="{1.5 - ri * 0.14:.2f}" stroke-linecap="round" opacity="{0.42 - ri * 0.05:.2f}"/>'
            )

    # Inverted underside arch reflection drawn natively downward with #sh-reflection-fade
    refl_h = max(12.0, 1094.0 - water_vis_y)
    refl_arch_markup = (
        f'<g opacity="0.52">'
        f'<path d="M225 {water_vis_y:.1f} L855 {water_vis_y:.1f} '
        f'Q540 {water_vis_y + refl_h * 1.15:.1f} 225 {water_vis_y:.1f} Z" fill="url(#sh-reflection-fade)"/>'
        f'<path d="M265 {water_vis_y + 2:.1f} Q540 {water_vis_y + refl_h * 0.92:.1f} 815 {water_vis_y + 2:.1f}" '
        f'fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.28" stroke-dasharray="14 9"/>'
        f'</g>'
    )

    lines: list[str] = [
        "<g>",
        # Moonlit river backdrop plane behind bridge masonry
        f'<rect x="0" y="{river_y:.1f}" width="1080" height="{1094 - river_y:.1f}" fill="#04101f" opacity="0.96"/>',
        f'<rect x="0" y="{river_y:.1f}" width="1080" height="{max(16.0, (1094 - river_y) * 0.5):.1f}" fill="#081f33" opacity="0.46"/>',
        f'<line x1="0" y1="{river_y:.1f}" x2="1080" y2="{river_y:.1f}" stroke="{water_color}" stroke-width="1.25" opacity="0.40"/>',
        # Crisp inverted underside arch water reflection & horizontal shimmering ripples
        refl_arch_markup,
        *ripple_lines,
        # Shaded recessed underside arch barrel soffit (visible depth behind front voussoirs)
        f'<path d="M{arch_lx - 8:.1f} 1094 Q540 {arch_crown_y + 18:.1f} {arch_rx + 8:.1f} 1094 '
        f'L{arch_rx + 18:.1f} 1094 Q540 {arch_crown_y - 4:.1f} {arch_lx - 18:.1f} 1094 Z" '
        f'fill="#040a14" stroke="#0b172a" stroke-width="1.2" opacity="0.92"/>',
        # Masonry spandrel body with graceful arch opening cutout
        f'<path d="M0 1094 L0 {deck_y + 18:.1f} Q540 {deck_y - 22:.1f} 1080 {deck_y + 18:.1f} '
        f'L1080 1094 L{arch_rx:.1f} 1094 Q540 {arch_crown_y:.1f} {arch_lx:.1f} 1094 Z" '
        f'fill="#0b1526" stroke="{rim_color}" stroke-width="1.9"/>',
        # Staggered stone ashlar joints across spandrels
        *spandrel_joints,
        # Twin flanking beveled stone cutwater buttresses & grounded bank/pier #sh-shadow-ao
        f'<polygon points="154,1094 154,{deck_y + 42:.1f} 206,{deck_y + 42:.1f} 214,1094" fill="#101f36" stroke="{rim_color}" stroke-width="1.2"/>',
        f'<polygon points="866,1094 874,{deck_y + 42:.1f} 926,{deck_y + 42:.1f} 926,1094" fill="#12233d" stroke="{rim_color}" stroke-width="1.2"/>',
        f'<ellipse cx="195" cy="1088" rx="74" ry="12" fill="url(#sh-shadow-ao)" opacity="0.88"/>',
        f'<ellipse cx="885" cy="1088" rx="74" ry="12" fill="url(#sh-shadow-ao)" opacity="0.88"/>',
        # Radial voussoir ring + carved keystone
        *voussoir_parts,
        # Recessed stone cornice stringcourse molding directly under balustrade deck
        f'<path d="M0 {deck_y + 20:.1f} Q540 {deck_y - 20:.1f} 1080 {deck_y + 20:.1f}" fill="none" stroke="#050b16" stroke-width="5.5" opacity="0.72"/>',
        f'<path d="M0 {deck_y + 17:.1f} Q540 {deck_y - 23:.1f} 1080 {deck_y + 17:.1f}" fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.62"/>',
        # Turned balusters & recessed newel piers
        *balusters,
        # Deep curved stone coping handrail with top bevel highlight & underside shadow
        f'<path d="M12 {_deck_curve_y(12.0) - 9:.1f} Q540 {deck_y - 35:.1f} 1068 {_deck_curve_y(1068.0) - 9:.1f}" fill="none" stroke="#050b16" stroke-width="4.6" opacity="0.74"/>',
        f'<path d="M10 {_deck_curve_y(10.0) - 13:.1f} Q540 {deck_y - 39:.1f} 1070 {_deck_curve_y(1070.0) - 13:.1f}" fill="none" stroke="#162844" stroke-width="5.2"/>',
        f'<path d="M10 {_deck_curve_y(10.0) - 15:.1f} Q540 {deck_y - 41:.1f} 1070 {_deck_curve_y(1070.0) - 15:.1f}" fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.82"/>',
    ]
    # Twin carved stone lantern bollards on piers with grounded contact AO & warm aura
    for lx in (235, 845):
        ly = _deck_curve_y(float(lx))
        lines.extend([
            f'<ellipse cx="{lx}" cy="{ly + 2:.1f}" rx="20" ry="4.5" fill="url(#sh-shadow-ao)" opacity="0.80"/>',
            # Stepped stone plinth & fluted bollard column
            f'<rect x="{lx - 13}" y="{ly - 16:.1f}" width="26" height="18" rx="1.5" fill="#13233d" stroke="{rim_color}" stroke-width="1.2"/>',
            f'<rect x="{lx - 7.5}" y="{ly - 124:.1f}" width="15" height="108" fill="#101d32" stroke="{rim_color}" stroke-width="1.35"/>',
            f'<line x1="{lx - 2.5}" y1="{ly - 120:.1f}" x2="{lx - 2.5}" y2="{ly - 18:.1f}" stroke="{rim_color}" stroke-width="0.75" opacity="0.32"/>',
            f'<line x1="{lx + 3.0}" y1="{ly - 120:.1f}" x2="{lx + 3.0}" y2="{ly - 18:.1f}" stroke="#ffe5a3" stroke-width="0.8" opacity="0.48"/>',
            f'<rect x="{lx - 11.5}" y="{ly - 126:.1f}" width="23" height="6" rx="1" fill="#1a2d4c" stroke="#ffe5a3" stroke-width="1.1"/>',
            # Warm lantern glow halo & glazed wrought-iron lantern cage
            f'<circle cx="{lx}" cy="{ly - 138:.1f}" r="42" fill="url(#sh-gold-aura)" opacity="0.58"/>',
            f'<polygon points="{lx - 9.5},{ly - 126:.1f} {lx + 9.5},{ly - 126:.1f} {lx + 11.5},{ly - 145:.1f} {lx - 11.5},{ly - 145:.1f}" '
            f'fill="#1c150a" stroke="#ffe5a3" stroke-width="1.4"/>',
            f'<rect x="{lx - 5.5}" y="{ly - 142:.1f}" width="11" height="13" rx="1" fill="#fffbeb" opacity="0.92"/>',
            f'<line x1="{lx}" y1="{ly - 145:.1f}" x2="{lx}" y2="{ly - 126:.1f}" stroke="#1c150a" stroke-width="1.1" opacity="0.65"/>',
            f'<polygon points="{lx - 14},{ly - 145:.1f} {lx},{ly - 158:.1f} {lx + 14},{ly - 145:.1f}" fill="#0d172a" stroke="#ffe5a3" stroke-width="1.3"/>',
            f'<circle cx="{lx}" cy="{ly - 160:.1f}" r="2.2" fill="#fffbeb"/>',
        ])
    lines.append("</g>")
    return "".join(lines)


def build_layered_mountain_ridge_svg(
    *,
    gy: float = 1064.0,
    peaks: list[tuple[float, float]] | None = None,
    fill_far: str = "#0a1220",
    fill_mid: str = "#0e182c",
    rim_color: str = "#cbd5e1",
    ridge_light: str = "#e2e8f0",
) -> str:
    """Multi-plane faceted mountain peaks with lit eastern slope highlights & geological striations."""
    pts = peaks or [(180, 620), (410, 520), (680, 595), (910, 540)]
    mid_path = [f"M-40 {gy + 30:.1f}", "L-40 810"]
    facets: list[str] = []
    for i, (px, py) in enumerate(pts):
        mid_path.append(f"L{px:.1f} {py:.1f}")
        next_x = pts[i + 1][0] if i + 1 < len(pts) else 1120.0
        next_y = pts[i + 1][1] if i + 1 < len(pts) else 815.0
        valley_x = (px + next_x) * 0.5
        valley_y = max(py, next_y) + 125.0
        if i + 1 < len(pts):
            mid_path.append(f"L{valley_x:.1f} {valley_y:.1f}")
        facets.append(
            f'<polygon points="{px:.1f},{py:.1f} {px + 55:.1f},{min(gy, py + 150):.1f} {px - 18:.1f},{min(gy, py + 175):.1f}" '
            f'fill="{ridge_light}" opacity="0.16"/>'
        )
        facets.append(
            f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + 12:.1f}" y2="{min(gy, py + 170):.1f}" '
            f'stroke="{rim_color}" stroke-width="1.1" opacity="0.34"/>'
        )
    mid_path.extend([f"L1120 820", f"L1120 {gy + 30:.1f} Z"])
    return (
        f'<g>'
        f'<path d="M-40 {gy + 30:.1f} L-40 770 L165 650 L360 725 L560 610 L795 705 L990 640 L1120 740 L1120 {gy + 30:.1f} Z" '
        f'fill="{fill_far}" opacity="0.72"/>'
        f'<path d="{" ".join(mid_path)}" fill="{fill_mid}" stroke="{rim_color}" stroke-width="1.6"/>'
        + "".join(facets)
        + f'</g>'
    )


def build_flapping_birds_svg_and_tweens(
    prefix: str,
    t0: float,
    dur: float,
    *,
    specs: list[tuple[float, float, float, float, float, float]],
    wing_color: str = "#fffbeb",
    opacity: float = 0.90,
) -> tuple[str, str]:
    """Build real multi-wing silhouette birds (no m-squiggles) with transform-safe wing flapping tweens.

    Each spec is ``(bx, by, scale, dx, dy, flap_step_sec)``.
    """
    svg_lines: list[str] = []
    tw_lines: list[str] = []
    safe_dur = max(0.35, float(dur))
    for i, (bx, by, bsc, dx, dy, flap_s) in enumerate(specs):
        svg_lines.append(
            f'<g transform="translate({bx}, {by}) scale({bsc:.2f})">'
            f'<g id="{prefix}-bird-{i}">'
            f'<ellipse cx="0" cy="2" rx="6.5" ry="2.6" fill="{wing_color}" opacity="{opacity:.2f}"/>'
            f'<path id="{prefix}-bird-wl-{i}" d="M0 1 Q-11 -12 -25 -5 Q-13 -1 0 3 Z" fill="{wing_color}" opacity="{opacity:.2f}"/>'
            f'<path id="{prefix}-bird-wr-{i}" d="M0 1 Q11 -12 25 -5 Q13 -1 0 3 Z" fill="{wing_color}" opacity="{opacity:.2f}"/>'
            f'</g></g>'
        )
        fl_step, fl_reps = capped_cycle(safe_dur, flap_s)
        tw_lines.extend([
            f'      tl.fromTo("#{prefix}-bird-{i}", {{ x: -16, y: 12, opacity: 0.35 }}, {{ x: {dx}, y: {dy}, opacity: {opacity:.2f}, duration: {safe_dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-bird-wl-{i}", {{ rotation: -24, transformOrigin: "100% 50%" }}, {{ rotation: 24, transformOrigin: "100% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
            f'      tl.fromTo("#{prefix}-bird-wr-{i}", {{ rotation: 24, transformOrigin: "0% 50%" }}, {{ rotation: -24, transformOrigin: "0% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        ])
    return "".join(svg_lines), "\n".join(tw_lines)


def build_foliage_puff_path(rx: float, ry: float) -> str:
    """Origin-centered multi-lobed organic Bezier foliage puff outline."""
    return (
        f"M{-rx * 0.85:.1f} {ry * 0.20:.1f} "
        f"C{-rx * 1.08:.1f} {-ry * 0.45:.1f} {-rx * 0.55:.1f} {-ry * 1.05:.1f} {-rx * 0.08:.1f} {-ry * 0.88:.1f} "
        f"C{rx * 0.24:.1f} {-ry * 1.18:.1f} {rx * 0.88:.1f} {-ry * 0.85:.1f} {rx * 0.92:.1f} {-ry * 0.18:.1f} "
        f"C{rx * 1.12:.1f} {ry * 0.45:.1f} {rx * 0.52:.1f} {ry * 0.96:.1f} {rx * 0.05:.1f} {ry * 0.84:.1f} "
        f"C{-rx * 0.42:.1f} {ry * 1.02:.1f} {-rx * 0.95:.1f} {ry * 0.68:.1f} {-rx * 0.85:.1f} {ry * 0.20:.1f} Z"
    )


def build_sculpted_tree_svg(
    cx: float,
    base_y: float,
    *,
    trunk_h: float = 320.0,
    trunk_w: float = 24.0,
    canopy_r: float = 175.0,
    trunk_fill: str = "#0d1824",
    leaf_dark: str = "#072022",
    leaf_mid: str = "#0d3533",
    rim_color: str = "#99f6e4",
) -> str:
    """Detailed gnarled trunk, flared roots, multi-fork boughs & layered multi-lobed botanical foliage."""
    top_y = base_y - trunk_h
    hw = trunk_w * 0.5
    s = canopy_r / 175.0
    foliage_specs = [
        # Deep back shadow puffs
        (-138 * s, 26 * s, 54 * s, 34 * s, -16, leaf_dark, 0.88),
        (-95 * s, -12 * s, 58 * s, 36 * s, -10, leaf_dark, 0.90),
        (138 * s, 26 * s, 54 * s, 34 * s, 16, leaf_dark, 0.88),
        (95 * s, -12 * s, 58 * s, 36 * s, 10, leaf_dark, 0.90),
        (-36 * s, -48 * s, 66 * s, 40 * s, -5, leaf_dark, 0.92),
        (38 * s, -46 * s, 66 * s, 40 * s, 5, leaf_dark, 0.92),
        (0.0, 22 * s, 68 * s, 38 * s, 0, leaf_dark, 0.90),
        # Mid shaded emerald-teal botanical masses
        (-106 * s, 8 * s, 46 * s, 30 * s, -12, leaf_mid, 0.92),
        (-58 * s, -30 * s, 52 * s, 34 * s, -6, leaf_mid, 0.94),
        (0.0, -54 * s, 62 * s, 38 * s, 0, leaf_mid, 0.95),
        (58 * s, -28 * s, 52 * s, 34 * s, 7, leaf_mid, 0.94),
        (108 * s, 10 * s, 46 * s, 30 * s, 12, leaf_mid, 0.92),
        (-42 * s, 20 * s, 44 * s, 28 * s, -4, leaf_mid, 0.90),
        (44 * s, 22 * s, 44 * s, 28 * s, 4, leaf_mid, 0.90),
        # Upper sun-kissed rim puffs
        (-68 * s, -54 * s, 38 * s, 22 * s, -10, rim_color, 0.22),
        (0.0, -76 * s, 46 * s, 26 * s, 0, rim_color, 0.26),
        (68 * s, -52 * s, 38 * s, 22 * s, 10, rim_color, 0.22),
        (20 * s, -34 * s, 34 * s, 20 * s, 4, "#ffe5a3", 0.28),
    ]
    canopy_svg = "".join(
        f'<g transform="translate({cx + dx:.1f}, {top_y + dy:.1f}) rotate({rot})">'
        f'<path d="{build_foliage_puff_path(rx, ry)}" fill="{fill}" stroke="{rim_color}" stroke-width="0.9" stroke-opacity="0.30" opacity="{op}"/>'
        f'</g>'
        for dx, dy, rx, ry, rot, fill, op in foliage_specs
    )
    twigs = [
        f'<path d="M{cx - hw * 0.4:.1f} {top_y + trunk_h * 0.28:.1f} Q{cx - 64 * s:.1f} {top_y + 28 * s:.1f} {cx - 122 * s:.1f} {top_y + 8 * s:.1f}" '
        f'fill="none" stroke="{trunk_fill}" stroke-width="{max(4.5, trunk_w * 0.34):.1f}" stroke-linecap="round"/>',
        f'<path d="M{cx - hw * 0.2:.1f} {top_y + trunk_h * 0.18:.1f} Q{cx - 38 * s:.1f} {top_y - 16 * s:.1f} {cx - 70 * s:.1f} {top_y - 42 * s:.1f}" '
        f'fill="none" stroke="{trunk_fill}" stroke-width="{max(3.5, trunk_w * 0.24):.1f}" stroke-linecap="round"/>',
        f'<path d="M{cx:.1f} {top_y + trunk_h * 0.20:.1f} Q{cx + 6 * s:.1f} {top_y - 18 * s:.1f} {cx:.1f} {top_y - 52 * s:.1f}" '
        f'fill="none" stroke="{trunk_fill}" stroke-width="{max(4.0, trunk_w * 0.28):.1f}" stroke-linecap="round"/>',
        f'<path d="M{cx + hw * 0.4:.1f} {top_y + trunk_h * 0.28:.1f} Q{cx + 64 * s:.1f} {top_y + 28 * s:.1f} {cx + 122 * s:.1f} {top_y + 8 * s:.1f}" '
        f'fill="none" stroke="{trunk_fill}" stroke-width="{max(4.5, trunk_w * 0.34):.1f}" stroke-linecap="round"/>',
        f'<path d="M{cx + hw * 0.2:.1f} {top_y + trunk_h * 0.18:.1f} Q{cx + 38 * s:.1f} {top_y - 16 * s:.1f} {cx + 70 * s:.1f} {top_y - 42 * s:.1f}" '
        f'fill="none" stroke="{trunk_fill}" stroke-width="{max(3.5, trunk_w * 0.24):.1f}" stroke-linecap="round"/>',
    ]
    return (
        f'<g>'
        # Flared gnarled ancient trunk with bark grain & sunward rim highlight
        f'<path d="M{cx - hw * 2.4:.1f} {base_y:.1f} '
        f'C{cx - hw * 1.4:.1f} {base_y - trunk_h * 0.18:.1f} {cx - hw * 1.15:.1f} {base_y - trunk_h * 0.54:.1f} {cx - hw * 0.88:.1f} {top_y + trunk_h * 0.18:.1f} '
        f'L{cx + hw * 0.88:.1f} {top_y + trunk_h * 0.18:.1f} '
        f'C{cx + hw * 1.15:.1f} {base_y - trunk_h * 0.54:.1f} {cx + hw * 1.4:.1f} {base_y - trunk_h * 0.18:.1f} {cx + hw * 2.4:.1f} {base_y:.1f} Z" '
        f'fill="{trunk_fill}" stroke="{rim_color}" stroke-width="1.5"/>'
        f'<path d="M{cx - hw * 0.35:.1f} {base_y - 18:.1f} Q{cx - hw * 0.18:.1f} {base_y - trunk_h * 0.42:.1f} {cx - hw * 0.28:.1f} {top_y + trunk_h * 0.26:.1f} '
        f'M{cx + hw * 0.42:.1f} {base_y - 24:.1f} Q{cx + hw * 0.22:.1f} {base_y - trunk_h * 0.48:.1f} {cx + hw * 0.30:.1f} {top_y + trunk_h * 0.24:.1f}" '
        f'fill="none" stroke="{rim_color}" stroke-width="1.1" opacity="0.45"/>'
        f'{"".join(twigs)}'
        f'{canopy_svg}'
        f'<path d="M{cx - canopy_r * 0.72:.1f} {top_y - 12 * s:.1f} Q{cx:.1f} {top_y - 108 * s:.1f} {cx + canopy_r * 0.72:.1f} {top_y - 12 * s:.1f}" '
        f'fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.46"/>'
        f'</g>'
    )


def build_marble_fountain_svg(
    cx: float,
    base_y: float,
    *,
    prefix: str = "sh-b28",
    rim_color: str = "#ffe5a3",
    water_color: str = "#99f6e4",
    ripple_count: int = 3,
    include_jets: bool = True,
    include_crown_jets: bool = False,
    spray_count: int = 0,
) -> str:
    """Rich stepped octagonal marble fountain with fluted pedestal, scalloped double-tier lotus bowl,
    marble vein lines, translucent multi-stream arcing water jets, surface highlights & ripples.

    Backwards compatible with ``tasbih_courtyard`` (finial nozzle sits at ``base_y - 142``).
    """
    ripples = "".join(
        f'<ellipse id="{prefix}-rip-{i}" cx="{cx:.1f}" cy="{base_y - 44:.1f}" rx="{86 + i * 24:.1f}" ry="{13 + i * 4.5:.1f}" '
        f'fill="none" stroke="{water_color}" stroke-width="1.6" opacity="0.62"/>'
        for i in range(ripple_count)
    )
    # Carved scalloped lotus lobes for lower wide bowl (y = base_y-94..base_y-80) and upper bowl (y = base_y-122..base_y-112)
    lower_lobes = "".join(
        f'<path d="M{cx + lx:.1f} {base_y - 95:.1f} Q{cx + lx + 9.5:.1f} {base_y - 80:.1f} {cx + lx + 19:.1f} {base_y - 95:.1f}" '
        f'fill="#11223a" stroke="{rim_color}" stroke-width="1.15" opacity="0.95"/>'
        for lx in (-57, -38, -19, 0, 19, 38)
    )
    upper_lobes = "".join(
        f'<path d="M{cx + ux:.1f} {base_y - 122:.1f} Q{cx + ux + 7:.1f} {base_y - 110:.1f} {cx + ux + 14:.1f} {base_y - 122:.1f}" '
        f'fill="#142844" stroke="#ffe5a3" stroke-width="1.05" opacity="0.96"/>'
        for ux in (-35, -21, -7, 7, 21)
    )
    # Delicate translucent water jet streams: Tier 1 (finial -> lower lotus bowl) & Tier 2 (lower bowl -> basin)
    jets_parts: list[str] = []
    if include_jets:
        # Tier 1 inner arcing streams from top finial down into the wide lotus bowl
        tier1_specs = (
            (-30, -172, -46, -98, 3.0, 0.28, 2.0, 0.78),
            (30, -172, 46, -98, 3.0, 0.28, 2.0, 0.78),
            (-18, -162, -26, -98, 2.2, 0.26, 1.5, 0.72),
            (18, -162, 26, -98, 2.2, 0.26, 1.5, 0.72),
        )
        for idx, (qx, qy, ex, ey, base_sw, base_op, hi_sw, hi_op) in enumerate(tier1_specs):
            d = f"M{cx:.1f} {base_y - 143:.1f} Q{cx + qx:.1f} {base_y + qy:.1f} {cx + ex:.1f} {base_y + ey:.1f}"
            jets_parts.append(
                f'<path d="{d}" fill="none" stroke="{water_color}" stroke-width="{base_sw}" stroke-linecap="round" opacity="{base_op}"/>'
                f'<path id="{prefix}-fjet-{idx}" d="{d}" fill="none" stroke="#e6fffa" stroke-width="{hi_sw}" '
                f'stroke-linecap="round" stroke-dasharray="10 8" opacity="{hi_op}"/>'
            )
        # Tier 2 spilling curtains from scalloped lower lotus bowl down into the octagonal pool
        tier2_specs = (
            (-56, -92, -82, -82, -96, -44),
            (56, -92, 82, -82, 96, -44),
            (-32, -88, -48, -76, -58, -42),
            (32, -88, 48, -76, 58, -42),
        )
        for idx, (sx, sy, qx, qy, ex, ey) in enumerate(tier2_specs):
            d = f"M{cx + sx:.1f} {base_y + sy:.1f} Q{cx + qx:.1f} {base_y + qy:.1f} {cx + ex:.1f} {base_y + ey:.1f}"
            jets_parts.append(
                f'<path d="{d}" fill="none" stroke="{water_color}" stroke-width="2.6" stroke-linecap="round" opacity="0.28"/>'
                f'<path id="{prefix}-fjet-{4 + idx}" d="{d}" fill="none" stroke="#f0fdfa" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-dasharray="9 7" opacity="0.74"/>'
            )
    if include_crown_jets:
        # Dramatic outer parabolic plume arcs from top finial directly into the outer basin water
        crown_specs = (
            (-56, -220, -118, -44),
            (56, -220, 118, -44),
        )
        for idx, (qx, qy, ex, ey) in enumerate(crown_specs):
            d = f"M{cx:.1f} {base_y - 143:.1f} Q{cx + qx:.1f} {base_y + qy:.1f} {cx + ex:.1f} {base_y + ey:.1f}"
            jets_parts.append(
                f'<path d="{d}" fill="none" stroke="{water_color}" stroke-width="3.6" stroke-linecap="round" opacity="0.26"/>'
                f'<path id="{prefix}-fjet-{8 + idx}" d="{d}" fill="none" stroke="#ffffff" stroke-width="1.8" '
                f'stroke-linecap="round" stroke-dasharray="14 10" opacity="0.82"/>'
            )
    # Splash glints & concentric micro-rings where arcs strike water
    splash_rings = "".join(
        f'<ellipse cx="{cx + sx:.1f}" cy="{base_y + sy:.1f}" rx="{rx}" ry="{ry}" fill="none" stroke="#e6fffa" stroke-width="1.1" opacity="{op}"/>'
        for sx, sy, rx, ry, op in (
            (-46, -98, 7, 2.0, 0.72),
            (46, -98, 7, 2.0, 0.72),
            (-96, -44, 13, 3.0, 0.66),
            (96, -44, 13, 3.0, 0.66),
            (-58, -42, 9, 2.2, 0.56),
            (58, -42, 9, 2.2, 0.56),
        )
    )
    if include_crown_jets:
        splash_rings += (
            f'<ellipse cx="{cx - 118:.1f}" cy="{base_y - 44:.1f}" rx="15" ry="3.2" fill="none" stroke="#fffbeb" stroke-width="1.2" opacity="0.70"/>'
            f'<ellipse cx="{cx + 118:.1f}" cy="{base_y - 44:.1f}" rx="15" ry="3.2" fill="none" stroke="#fffbeb" stroke-width="1.2" opacity="0.70"/>'
        )
    # Optional animated spray droplets (zero broken IDs when spray_count == 0)
    spray_svg = ""
    if spray_count > 0:
        spray_anchors = (
            (0.0, -146.0), (-46.0, -99.0), (46.0, -99.0),
            (-96.0, -45.0), (96.0, -45.0), (-118.0, -45.0), (118.0, -45.0),
            (-58.0, -43.0), (58.0, -43.0), (0.0, -148.0),
        )
        spray_parts: list[str] = []
        for i in range(spray_count):
            ax, ay = spray_anchors[i % len(spray_anchors)]
            r = 2.0 if i % 3 == 0 else 1.4
            col = "#fffbeb" if i % 4 == 0 else "#ccfbf1"
            spray_parts.append(
                f'<circle id="{prefix}-spray-{i}" cx="{cx + ax:.1f}" cy="{base_y + ay:.1f}" r="{r:.1f}" fill="{col}" opacity="0.86"/>'
            )
        spray_svg = "".join(spray_parts)
    # Subtle static pearl highlights on the nozzle & pool surface
    return (
        f'<g>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y + 3:.1f}" rx="208" ry="18" fill="url(#sh-dome-glow)" opacity="0.48"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y + 2:.1f}" rx="190" ry="12" fill="url(#sh-shadow-ao)" opacity="0.78"/>'
        # Lower stepped octagonal marble apron plinth
        f'<polygon points="{cx - 182:.1f},{base_y + 2:.1f} {cx + 182:.1f},{base_y + 2:.1f} {cx + 174:.1f},{base_y - 10:.1f} {cx - 174:.1f},{base_y - 10:.1f}" '
        f'fill="#091526" stroke="{rim_color}" stroke-width="1.35"/>'
        f'<line x1="{cx - 172:.1f}" y1="{base_y - 9:.1f}" x2="{cx + 172:.1f}" y2="{base_y - 9:.1f}" stroke="#fff3c4" stroke-width="1.0" opacity="0.46"/>'
        # Main octagonal basin body with shaded left-to-right facets
        f'<polygon points="{cx - 172:.1f},{base_y - 10:.1f} {cx - 106:.1f},{base_y - 10:.1f} {cx - 96:.1f},{base_y - 45:.1f} {cx - 158:.1f},{base_y - 45:.1f}" '
        f'fill="#081322" stroke="{rim_color}" stroke-width="1.2"/>'
        f'<polygon points="{cx - 106:.1f},{base_y - 10:.1f} {cx - 34:.1f},{base_y - 10:.1f} {cx - 30:.1f},{base_y - 45:.1f} {cx - 96:.1f},{base_y - 45:.1f}" '
        f'fill="#0d1d33" stroke="{rim_color}" stroke-width="1.15"/>'
        f'<polygon points="{cx - 34:.1f},{base_y - 10:.1f} {cx + 34:.1f},{base_y - 10:.1f} {cx + 30:.1f},{base_y - 45:.1f} {cx - 30:.1f},{base_y - 45:.1f}" '
        f'fill="#122642" stroke="{rim_color}" stroke-width="1.2"/>'
        f'<polygon points="{cx + 34:.1f},{base_y - 10:.1f} {cx + 106:.1f},{base_y - 10:.1f} {cx + 96:.1f},{base_y - 45:.1f} {cx + 30:.1f},{base_y - 45:.1f}" '
        f'fill="#162e4d" stroke="{rim_color}" stroke-width="1.15"/>'
        f'<polygon points="{cx + 106:.1f},{base_y - 10:.1f} {cx + 172:.1f},{base_y - 10:.1f} {cx + 158:.1f},{base_y - 45:.1f} {cx + 96:.1f},{base_y - 45:.1f}" '
        f'fill="#0e2038" stroke="{rim_color}" stroke-width="1.2"/>'
        # Carved marble vein lines & subtle diamond rosette inlays on front apron facets
        f'<path d="M{cx - 148:.1f} {base_y - 38:.1f} C{cx - 134:.1f} {base_y - 28:.1f} {cx - 126:.1f} {base_y - 22:.1f} {cx - 114:.1f} {base_y - 14:.1f}" fill="none" stroke="{water_color}" stroke-width="0.9" opacity="0.24"/>'
        f'<path d="M{cx - 86:.1f} {base_y - 40:.1f} C{cx - 72:.1f} {base_y - 26:.1f} {cx - 58:.1f} {base_y - 28:.1f} {cx - 46:.1f} {base_y - 15:.1f}" fill="none" stroke="#e2e8f0" stroke-width="0.85" opacity="0.22"/>'
        f'<path d="M{cx - 18:.1f} {base_y - 40:.1f} C{cx - 4:.1f} {base_y - 29:.1f} {cx + 10:.1f} {base_y - 25:.1f} {cx + 22:.1f} {base_y - 14:.1f}" fill="none" stroke="{water_color}" stroke-width="0.9" opacity="0.26"/>'
        f'<path d="M{cx + 46:.1f} {base_y - 38:.1f} C{cx + 62:.1f} {base_y - 28:.1f} {cx + 76:.1f} {base_y - 22:.1f} {cx + 88:.1f} {base_y - 15:.1f}" fill="none" stroke="#e2e8f0" stroke-width="0.85" opacity="0.24"/>'
        f'<path d="M{cx + 114:.1f} {base_y - 39:.1f} C{cx + 130:.1f} {base_y - 28:.1f} {cx + 140:.1f} {base_y - 21:.1f} {cx + 150:.1f} {base_y - 14:.1f}" fill="none" stroke="{water_color}" stroke-width="0.85" opacity="0.22"/>'
        f'<polygon points="{cx - 65:.1f},{base_y - 34:.1f} {cx - 57:.1f},{base_y - 27:.1f} {cx - 65:.1f},{base_y - 20:.1f} {cx - 73:.1f},{base_y - 27:.1f}" fill="none" stroke="{rim_color}" stroke-width="0.95" opacity="0.46"/>'
        f'<polygon points="{cx:.1f},{base_y - 35:.1f} {cx + 9:.1f},{base_y - 27:.1f} {cx:.1f},{base_y - 19:.1f} {cx - 9:.1f},{base_y - 27:.1f}" fill="{rim_color}" fill-opacity="0.18" stroke="#fff3c4" stroke-width="1.05" opacity="0.72"/>'
        f'<polygon points="{cx + 65:.1f},{base_y - 34:.1f} {cx + 73:.1f},{base_y - 27:.1f} {cx + 65:.1f},{base_y - 20:.1f} {cx + 57:.1f},{base_y - 27:.1f}" fill="none" stroke="{rim_color}" stroke-width="0.95" opacity="0.46"/>'
        # Molded marble coping lip & jewel-teal illuminated water pool
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 44:.1f}" rx="166" ry="22" fill="#132642" stroke="{rim_color}" stroke-width="1.8"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 44:.1f}" rx="154" ry="17.5" fill="#062c36" stroke="{water_color}" stroke-width="1.5"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 44:.1f}" rx="116" ry="12.5" fill="#0b4e58" opacity="0.58"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 44:.1f}" rx="72" ry="8.0" fill="url(#sh-dome-glow)" opacity="0.42"/>'
        # Glistening curved water rim specular highlights
        f'<path d="M{cx - 134:.1f} {base_y - 41:.1f} Q{cx - 88:.1f} {base_y - 31:.1f} {cx - 26:.1f} {base_y - 30:.1f}" fill="none" stroke="#e6fffa" stroke-width="1.1" stroke-linecap="round" opacity="0.44"/>'
        f'<path d="M{cx + 28:.1f} {base_y - 31:.1f} Q{cx + 88:.1f} {base_y - 32:.1f} {cx + 132:.1f} {base_y - 41:.1f}" fill="none" stroke="#fff3c4" stroke-width="1.1" stroke-linecap="round" opacity="0.40"/>'
        f'{ripples}'
        # Submerged collar ripple & fluted marble central baluster pedestal
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 44:.1f}" rx="34" ry="6.5" fill="none" stroke="#ccfbf1" stroke-width="1.1" opacity="0.56"/>'
        f'<path d="M{cx - 24:.1f} {base_y - 44:.1f} L{cx - 18:.1f} {base_y - 54:.1f} L{cx + 18:.1f} {base_y - 54:.1f} L{cx + 24:.1f} {base_y - 44:.1f} Z" '
        f'fill="#12243e" stroke="{rim_color}" stroke-width="1.3"/>'
        f'<path d="M{cx - 15:.1f} {base_y - 54:.1f} C{cx - 10:.1f} {base_y - 68:.1f} {cx - 13:.1f} {base_y - 80:.1f} {cx - 10:.1f} {base_y - 90:.1f} '
        f'L{cx + 10:.1f} {base_y - 90:.1f} C{cx + 13:.1f} {base_y - 80:.1f} {cx + 10:.1f} {base_y - 68:.1f} {cx + 15:.1f} {base_y - 54:.1f} Z" '
        f'fill="#162b49" stroke="{rim_color}" stroke-width="1.4"/>'
        # Fluted vertical shaft highlights + gilded knop ring
        f'<line x1="{cx - 7:.1f}" y1="{base_y - 55:.1f}" x2="{cx - 5:.1f}" y2="{base_y - 89:.1f}" stroke="#e2e8f0" stroke-width="0.9" opacity="0.34"/>'
        f'<line x1="{cx:.1f}" y1="{base_y - 55:.1f}" x2="{cx:.1f}" y2="{base_y - 89:.1f}" stroke="#fff3c4" stroke-width="1.0" opacity="0.46"/>'
        f'<line x1="{cx + 7:.1f}" y1="{base_y - 55:.1f}" x2="{cx + 5:.1f}" y2="{base_y - 89:.1f}" stroke="#e2e8f0" stroke-width="0.9" opacity="0.30"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 71:.1f}" rx="14" ry="3.6" fill="#d4a24a" stroke="#fff3c4" stroke-width="0.95"/>'
        # Lower wide scalloped lotus bowl
        f'<path d="M{cx - 60:.1f} {base_y - 97:.1f} C{cx - 50:.1f} {base_y - 80:.1f} {cx - 22:.1f} {base_y - 76:.1f} {cx:.1f} {base_y - 76:.1f} '
        f'C{cx + 22:.1f} {base_y - 76:.1f} {cx + 50:.1f} {base_y - 80:.1f} {cx + 60:.1f} {base_y - 97:.1f} Z" '
        f'fill="#0d1c32" stroke="{rim_color}" stroke-width="1.5"/>'
        f'{lower_lobes}'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 97:.1f}" rx="60" ry="9.5" fill="#0b4a54" stroke="{water_color}" stroke-width="1.4"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 97:.1f}" rx="42" ry="6.0" fill="#ccfbf1" opacity="0.34"/>'
        # Upper waisted stem & scalloped lotus bowl
        f'<path d="M{cx - 10:.1f} {base_y - 97:.1f} L{cx - 7:.1f} {base_y - 115:.1f} L{cx + 7:.1f} {base_y - 115:.1f} L{cx + 10:.1f} {base_y - 97:.1f} Z" '
        f'fill="#162b49" stroke="{rim_color}" stroke-width="1.2"/>'
        f'<path d="M{cx - 36:.1f} {base_y - 123:.1f} C{cx - 30:.1f} {base_y - 110:.1f} {cx - 14:.1f} {base_y - 107:.1f} {cx:.1f} {base_y - 107:.1f} '
        f'C{cx + 14:.1f} {base_y - 107:.1f} {cx + 30:.1f} {base_y - 110:.1f} {cx + 36:.1f} {base_y - 123:.1f} Z" '
        f'fill="#10223b" stroke="#ffe5a3" stroke-width="1.3"/>'
        f'{upper_lobes}'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 123:.1f}" rx="36" ry="6.0" fill="#0c545e" stroke="{water_color}" stroke-width="1.25"/>'
        # Bronze-and-pearl nozzle finial (tip aligned cleanly at base_y - 142 for tasbih_courtyard)
        f'<path d="M{cx - 5:.1f} {base_y - 123:.1f} L{cx - 2.6:.1f} {base_y - 140:.1f} L{cx + 2.6:.1f} {base_y - 140:.1f} L{cx + 5:.1f} {base_y - 123:.1f} Z" '
        f'fill="#d4a24a" stroke="#fff3c4" stroke-width="1.1"/>'
        f'<ellipse cx="{cx:.1f}" cy="{base_y - 131:.1f}" rx="5.5" ry="2.2" fill="#ffe5a3"/>'
        f'<circle cx="{cx:.1f}" cy="{base_y - 143:.1f}" r="4.5" fill="#fffbeb" opacity="0.96"/>'
        f'<circle cx="{cx:.1f}" cy="{base_y - 143:.1f}" r="9.5" fill="#ccfbf1" opacity="0.28"/>'
        f'{"".join(jets_parts)}'
        f'{splash_rings}'
        f'{spray_svg}'
        f'</g>'
    )


def build_carved_rahl_mushaf_svg(
    cx: float,
    y: float,
    *,
    rim_color: str = "#f4c465",
    aura_id: str | None = None,
) -> str:
    """Deeply carved geometric lattice X-rahl with beveled legs, floor AO, upward page-bounce & gilded illuminated Mushaf."""
    aura = (
        f'<circle id="{aura_id}" cx="0" cy="-22" r="168" fill="url(#sh-gold-aura)" opacity="0.72"/>'
        if aura_id
        else '<circle cx="0" cy="-22" r="162" fill="url(#sh-gold-aura)" opacity="0.62"/>'
    )
    # Subtle lattice fretwork diamond inlays along upper & lower panels of both X-stand legs
    lattice_marks: list[str] = []
    for sign in (-1, 1):
        for step in (0.20, 0.70, 0.85):
            # Parametric leg centerline from (sign*-48, -13) to (sign*48, 90)
            px = sign * (-48.0 + step * 96.0)
            py = -13.0 + step * 103.0
            lattice_marks.append(
                f'<polygon points="{px:.1f},{py - 5.2:.1f} {px + 4.4:.1f},{py:.1f} '
                f'{px:.1f},{py + 5.2:.1f} {px - 4.4:.1f},{py:.1f}" '
                f'fill="#070d18" stroke="{rim_color}" stroke-width="0.9" opacity="0.82"/>'
            )

    return (
        f'<g transform="translate({cx}, {y})">'
        # Grounded floor #sh-shadow-ao contact shadows + subtle warm floor reflection
        f'<ellipse cx="0" cy="94" rx="82" ry="11" fill="url(#sh-shadow-ao)" opacity="0.86"/>'
        f'<ellipse cx="-48" cy="92.5" rx="18" ry="4.2" fill="url(#sh-shadow-ao)" opacity="0.92"/>'
        f'<ellipse cx="48" cy="92.5" rx="18" ry="4.2" fill="url(#sh-shadow-ao)" opacity="0.92"/>'
        f'<ellipse cx="0" cy="91" rx="52" ry="7" fill="url(#sh-reflection-fade)" opacity="0.34"/>'
        # Soft feathered ambient aura (preserves aura_id when provided, zero inline transform!)
        f'{aura}'
        # Warm upward page-bounce illumination cone (#sh-ray-soft-gold rotated 180° inside static wrapper)
        f'<g transform="translate(0, -14) rotate(180)" opacity="0.54">'
        f'<polygon points="-44,0 44,0 112,185 -112,185" fill="url(#sh-ray-soft-gold)"/>'
        f'</g>'
        # Back interlocking carved walnut X-rahl leg (cooler recessed tone)
        f'<path d="M-56 88 L42 -18 L54 -8 L-40 92 Z" fill="#101a2a" stroke="{rim_color}" stroke-width="1.4"/>'
        f'<line x1="-46" y1="86" x2="46" y2="-11" stroke="{rim_color}" stroke-width="0.8" opacity="0.36"/>'
        # Front interlocking carved walnut X-rahl leg (warmer key-lit beveled edge)
        f'<path d="M56 88 L-42 -18 L-54 -8 L40 92 Z" fill="#1c2a40" stroke="{rim_color}" stroke-width="1.5"/>'
        f'<line x1="48" y1="84" x2="-44" y2="-11" stroke="#ffe5a3" stroke-width="1.1" opacity="0.48"/>'
        # Carved geometric lattice fretwork inlaid along both X-stand legs
        f'{"".join(lattice_marks)}'
        # Brass interlocking mortise collar rosette at leg crossing
        f'<circle cx="0" cy="36" r="10.5" fill="#121d30" stroke="#ffe5a3" stroke-width="1.4"/>'
        f'<polygon points="0,28 8,36 0,44 -8,36" fill="none" stroke="{rim_color}" stroke-width="1.0" opacity="0.86"/>'
        f'<circle cx="0" cy="36" r="2.8" fill="#ffe5a3"/>'
        # Stepped turned wooden base finials resting flush at y=90
        f'<circle cx="-48" cy="89.5" r="6.0" fill="#19263c" stroke="{rim_color}" stroke-width="1.3"/>'
        f'<circle cx="-48" cy="89.5" r="2.0" fill="{rim_color}" opacity="0.80"/>'
        f'<circle cx="48" cy="89.5" r="6.0" fill="#22334d" stroke="#ffe5a3" stroke-width="1.3"/>'
        f'<circle cx="48" cy="89.5" r="2.0" fill="#ffe5a3" opacity="0.90"/>'
        # Warm page-bounce light cast downward onto inner upper rim of X-stand
        f'<ellipse cx="0" cy="-6" rx="34" ry="12" fill="url(#sh-gold-aura)" opacity="0.54"/>'
        # Carved book-cradle lip brackets
        f'<rect x="-74" y="-12" width="12" height="5" rx="1.5" fill="#1f2d44" stroke="{rim_color}" stroke-width="1.0"/>'
        f'<rect x="62" y="-12" width="12" height="5" rx="1.5" fill="#24354e" stroke="#ffe5a3" stroke-width="1.0"/>'
        # Embossed morocco leather outer cover boards + brass corner bosses
        f'<path d="M-82 -22 Q-42 -45 0 -17 Q42 -45 82 -22 L73 10 Q37 -8 0 15 Q-37 -8 -73 10 Z" '
        f'fill="#1c1409" stroke="{rim_color}" stroke-width="2.0"/>'
        f'<circle cx="-74" cy="-19" r="2.4" fill="#ffe5a3" opacity="0.86"/>'
        f'<circle cx="74" cy="-19" r="2.4" fill="#ffe5a3" opacity="0.86"/>'
        f'<circle cx="-67" cy="5" r="2.0" fill="{rim_color}" opacity="0.72"/>'
        f'<circle cx="67" cy="5" r="2.0" fill="{rim_color}" opacity="0.72"/>'
        # Stacked gilded-edge parchment page block depth (3 stepped deckle rims)
        f'<path d="M-76 -24 Q-40 -46 0 -19 Q40 -46 76 -24 L68 5 Q34 -11 0 11 Q-34 -11 -68 5 Z" '
        f'fill="#e7d3a6" stroke="#b45309" stroke-width="1.0" opacity="0.92"/>'
        f'<path d="M-74 -26 Q-39 -47 0 -20 Q39 -47 74 -26 L66 3 Q33 -13 0 9 Q-33 -13 -66 3 Z" '
        f'fill="#f5e6c4" stroke="{rim_color}" stroke-width="1.0" opacity="0.95"/>'
        # Top open illuminated cream parchment pages
        f'<path d="M-72 -28 Q-38 -48 0 -20 Q38 -48 72 -28 L64 0 Q32 -16 0 7 Q-32 -16 -64 0 Z" '
        f'fill="#fffbeb" stroke="{rim_color}" stroke-width="1.8" opacity="0.98"/>'
        # Ornate gilded double-framed illumination borders (left & right spreads)
        f'<path d="M-64 -26 Q-36 -41 -7 -19 L-6 -1 Q-32 -13 -58 -4 Z" fill="none" stroke="#d97706" stroke-width="1.3" opacity="0.82"/>'
        f'<path d="M-61 -24 Q-36 -38 -10 -18 L-9 -3 Q-31 -13 -55 -6 Z" fill="none" stroke="#0f5c63" stroke-width="0.75" opacity="0.58"/>'
        f'<path d="M7 -19 Q36 -41 64 -26 L58 -4 Q32 -13 6 -1 Z" fill="none" stroke="#d97706" stroke-width="1.3" opacity="0.82"/>'
        f'<path d="M10 -18 Q36 -38 61 -24 L55 -6 Q31 -13 9 -3 Z" fill="none" stroke="#0f5c63" stroke-width="0.75" opacity="0.58"/>'
        # Decorative golden Unwan header bands & corner rosette hints
        f'<path d="M-56 -24 Q-36 -34 -15 -19" fill="none" stroke="#f4c465" stroke-width="2.4" opacity="0.62"/>'
        f'<path d="M15 -19 Q36 -34 56 -24" fill="none" stroke="#f4c465" stroke-width="2.4" opacity="0.62"/>'
        f'<circle cx="-61" cy="-24" r="2.6" fill="#f4c465" stroke="#b45309" stroke-width="0.6"/>'
        f'<circle cx="61" cy="-24" r="2.6" fill="#f4c465" stroke="#b45309" stroke-width="0.6"/>'
        f'<circle cx="-55" cy="-6" r="2.2" fill="#f4c465" stroke="#b45309" stroke-width="0.6"/>'
        f'<circle cx="55" cy="-6" r="2.2" fill="#f4c465" stroke="#b45309" stroke-width="0.6"/>'
        # Outer marginal Hizb rosette medallions
        f'<circle cx="-67" cy="-14" r="3.2" fill="#0f5c63" stroke="#ffe5a3" stroke-width="0.9" opacity="0.82"/>'
        f'<circle cx="67" cy="-14" r="3.2" fill="#0f5c63" stroke="#ffe5a3" stroke-width="0.9" opacity="0.82"/>'
        # Central shaded binding gutter crease
        f'<line x1="0" y1="-21" x2="0" y2="8" stroke="#92400e" stroke-width="2.0" opacity="0.60"/>'
        f'<line x1="-2" y1="-20" x2="-2" y2="7" stroke="#d97706" stroke-width="1.0" opacity="0.26"/>'
        f'<line x1="2" y1="-20" x2="2" y2="7" stroke="#d97706" stroke-width="1.0" opacity="0.26"/>'
        # Subtle calligraphic line rhythm texture (left page)
        f'<path d="M-54 -20 Q-35 -28 -14 -16" fill="none" stroke="#92400e" stroke-width="1.15" stroke-dasharray="6 2 3 2 5 2" opacity="0.62"/>'
        f'<path d="M-53 -15 Q-35 -23 -14 -11" fill="none" stroke="#78350f" stroke-width="1.1" stroke-dasharray="4 2 6 2 4 2" opacity="0.56"/>'
        f'<path d="M-52 -10 Q-34 -18 -14 -6" fill="none" stroke="#92400e" stroke-width="1.1" stroke-dasharray="5 2 4 2 5 2" opacity="0.54"/>'
        f'<path d="M-51 -6 Q-34 -13 -14 -2" fill="none" stroke="#78350f" stroke-width="1.0" stroke-dasharray="3 2 5 2 4 2" opacity="0.48"/>'
        # Subtle calligraphic line rhythm texture (right page)
        f'<path d="M14 -16 Q35 -28 54 -20" fill="none" stroke="#92400e" stroke-width="1.15" stroke-dasharray="5 2 4 2 6 2" opacity="0.62"/>'
        f'<path d="M14 -11 Q35 -23 53 -15" fill="none" stroke="#78350f" stroke-width="1.1" stroke-dasharray="6 2 3 2 5 2" opacity="0.56"/>'
        f'<path d="M14 -6 Q34 -18 52 -10" fill="none" stroke="#92400e" stroke-width="1.1" stroke-dasharray="4 2 5 2 4 2" opacity="0.54"/>'
        f'<path d="M14 -2 Q34 -13 51 -6" fill="none" stroke="#78350f" stroke-width="1.0" stroke-dasharray="5 2 3 2 4 2" opacity="0.48"/>'
        # Miniature gilded ayah rosette stops
        f'<circle cx="-32" cy="-19" r="1.8" fill="#f4c465" stroke="#b45309" stroke-width="0.5"/>'
        f'<circle cx="30" cy="-14" r="1.8" fill="#f4c465" stroke="#b45309" stroke-width="0.5"/>'
        # Silk woven bookmark ribbon draping gently down from the central gutter
        f'<path d="M0 7 Q2 17 -1 26 L2.5 23 L6 26 Q5 17 2 7 Z" fill="#991b1b" stroke="#f4c465" stroke-width="0.7" opacity="0.90"/>'
        f'</g>'
    )


def build_layered_dhow_svg(
    group_id: str,
    cx: float,
    cy: float,
    *,
    scale: float = 1.0,
    rim_color: str = "#ffe5a3",
    sail_id: str | None = None,
    reflection_id: str | None = None,
    lantern_id: str | None = None,
    include_reflection: bool = False,
) -> str:
    """Traditional wooden Arab sambuk/baghlah dhow with carved quarterdeck, lateen sail, lantern & optional reflection.

    Waterline sits around local ``y = 16``. Zero inline ``transform=`` is placed on any
    animated ID (``group_id``, ``sail_id``, ``reflection_id``, ``lantern_id``).
    """
    sail_open = f'<g id="{sail_id}">' if sail_id else '<g>'
    lantern_open = f'<g id="{lantern_id}">' if lantern_id else '<g>'

    reflection_markup = ""
    if include_reflection or reflection_id:
        r_attr = f' id="{reflection_id}"' if reflection_id else ""
        # Drawn natively downward (no vertical flip) so #sh-reflection-fade fades cleanly from waterline down.
        reflection_markup = (
            f'<g{r_attr} opacity="0.32">'
            f'<path d="M-84 22 Q0 28 92 20 L68 35 Q2 42 -60 35 Z" fill="url(#sh-reflection-fade)"/>'
            f'<path d="M4 22 L10 22 L8 88 L5 88 Z" fill="url(#sh-reflection-fade)" opacity="0.72"/>'
            f'<path d="M7 24 Q58 46 66 78 Q32 72 7 68 Z" fill="url(#sh-reflection-fade)" opacity="0.82"/>'
            f'<path d="M-4 32 Q-38 50 -36 72 L4 68 Z" fill="url(#sh-reflection-fade)" opacity="0.44"/>'
            f'<line x1="-58" y1="30" x2="64" y2="30" stroke="#ffe5a3" stroke-width="1.2" opacity="0.30"/>'
            f'<line x1="-38" y1="44" x2="48" y2="44" stroke="#99f6e4" stroke-width="1.0" opacity="0.22"/>'
            f'<line x1="-18" y1="60" x2="30" y2="60" stroke="#99f6e4" stroke-width="0.9" opacity="0.16"/>'
            f'</g>'
        )

    return (
        f'<g transform="translate({cx}, {cy}) scale({scale:.2f})">'
        f'{reflection_markup}'
        f'<g id="{group_id}">'
        # Standing rigging, forestay, backstay, shrouds & delicate ratline rungs
        f'<line x1="11" y1="-112" x2="105" y2="-30" stroke="{rim_color}" stroke-width="1.0" opacity="0.46"/>'
        f'<line x1="11" y1="-112" x2="-74" y2="-22" stroke="{rim_color}" stroke-width="0.95" opacity="0.40"/>'
        f'<line x1="11" y1="-108" x2="-22" y2="-2" stroke="{rim_color}" stroke-width="0.9" opacity="0.36"/>'
        f'<line x1="11" y1="-108" x2="-8" y2="-2" stroke="{rim_color}" stroke-width="0.9" opacity="0.36"/>'
        f'<line x1="-9" y1="-44" x2="2" y2="-44" stroke="{rim_color}" stroke-width="0.8" opacity="0.34"/>'
        f'<line x1="-14" y1="-30" x2="-1" y2="-30" stroke="{rim_color}" stroke-width="0.8" opacity="0.34"/>'
        f'<line x1="-18" y1="-16" x2="-4" y2="-16" stroke="{rim_color}" stroke-width="0.8" opacity="0.34"/>'
        # Secondary soft staysail tucked aft of mast
        f'<path d="M5 -102 Q-46 -62 -44 -12 Q-18 -14 5 -12 Z" fill="#fde68a" opacity="0.22" stroke="{rim_color}" stroke-width="1.0"/>'
        f'<path d="M-12 -82 Q-28 -50 -26 -14" fill="none" stroke="{rim_color}" stroke-width="0.7" opacity="0.28"/>'
        # Tapered raked mast, finial & fluttering swallow-tail pennant
        f'<path d="M3 4 L9 4 L12.5 -116 L9.5 -116 Z" fill="#172438" stroke="{rim_color}" stroke-width="1.15"/>'
        f'<circle cx="11" cy="-118" r="2.8" fill="{rim_color}" opacity="0.92"/>'
        f'<path d="M10 -116 Q-8 -118 -20 -112 Q-10 -110 -16 -106 Q-4 -108 10 -108 Z" fill="{rim_color}" opacity="0.68"/>'
        # Slanted lateen yardarm spar with lashing bands
        f'<line x1="-30" y1="-84" x2="78" y2="-122" stroke="{rim_color}" stroke-width="2.1" stroke-linecap="round" opacity="0.90"/>'
        f'<line x1="8" y1="-101" x2="14" y2="-97" stroke="#b45309" stroke-width="1.8" opacity="0.78"/>'
        # Billowing stitched lateen sail (anchored at left luff x~7 so scaleX billows cleanly from mast)
        f'{sail_open}'
        f'<path d="M8 -110 Q66 -80 78 -14 Q40 -22 8 -14 Z" fill="#fef3c7" opacity="0.46" stroke="{rim_color}" stroke-width="1.45"/>'
        f'<path d="M22 -98 Q50 -62 56 -17" fill="none" stroke="#fffbeb" stroke-width="0.85" opacity="0.34"/>'
        f'<path d="M14 -82 Q38 -52 40 -19" fill="none" stroke="#d97706" stroke-width="0.8" opacity="0.32"/>'
        f'<path d="M10 -58 Q26 -38 26 -17" fill="none" stroke="#d97706" stroke-width="0.8" opacity="0.28"/>'
        f'<path d="M8 -110 Q66 -80 78 -14" fill="none" stroke="{rim_color}" stroke-width="1.9" opacity="0.76"/>'
        f'</g>'
        # Sheet line from sail clew to hull waist
        f'<line x1="78" y1="-14" x2="62" y2="-2" stroke="{rim_color}" stroke-width="0.9" opacity="0.48"/>'
        # Rudder blade & submerged keel shadow along waterline
        f'<path d="M-66 4 L-76 6 L-78 26 L-64 25 Z" fill="#07101f" stroke="{rim_color}" stroke-width="1.0" opacity="0.90"/>'
        f'<path d="M-62 21 Q2 30 70 19 L64 27 Q0 36 -56 26 Z" fill="#040a14" opacity="0.94"/>'
        # Raised carved quarterdeck stern (left transom) with balustrade & warm cabin windows
        f'<path d="M-86 -20 L-34 -12 L-30 2 L-82 -4 Z" fill="#132238" stroke="{rim_color}" stroke-width="1.4"/>'
        f'<line x1="-88" y1="-25" x2="-34" y2="-16" stroke="{rim_color}" stroke-width="1.3" opacity="0.86"/>'
        f'<line x1="-78" y1="-23" x2="-78" y2="-17" stroke="{rim_color}" stroke-width="1.0" opacity="0.64"/>'
        f'<line x1="-64" y1="-21" x2="-64" y2="-15" stroke="{rim_color}" stroke-width="1.0" opacity="0.64"/>'
        f'<line x1="-50" y1="-19" x2="-50" y2="-13" stroke="{rim_color}" stroke-width="1.0" opacity="0.64"/>'
        f'<rect x="-74" y="-12" width="6" height="5" rx="1" fill="#fde68a" opacity="0.82"/>'
        f'<rect x="-61" y="-10" width="6" height="5" rx="1" fill="#fef3c7" opacity="0.88"/>'
        f'<rect x="-48" y="-8" width="6" height="5" rx="1" fill="#fde68a" opacity="0.72"/>'
        # Sweeping stempost & projecting bowsprit (right prow)
        f'<path d="M72 -12 Q88 -18 96 -30 L108 -34 L98 -22 Q88 -8 76 -4 Z" fill="#132238" stroke="{rim_color}" stroke-width="1.25"/>'
        # Traditional curved sambuk/baghlah hull body
        f'<path d="M-86 -8 Q-12 6 88 -14 L68 20 Q2 28 -60 21 Z" fill="#0d182b" stroke="{rim_color}" stroke-width="1.75"/>'
        # 3 curved timber plank strake seams & hull rib ticks
        f'<path d="M-76 2 Q0 12 80 -4" fill="none" stroke="{rim_color}" stroke-width="1.0" opacity="0.48"/>'
        f'<path d="M-70 9 Q2 18 75 4" fill="none" stroke="{rim_color}" stroke-width="0.9" opacity="0.34"/>'
        f'<path d="M-64 16 Q4 24 70 12" fill="none" stroke="{rim_color}" stroke-width="0.8" opacity="0.24"/>'
        f'<line x1="-22" y1="-2" x2="-22" y2="5" stroke="{rim_color}" stroke-width="0.9" opacity="0.40"/>'
        f'<line x1="-4" y1="0" x2="-4" y2="7" stroke="{rim_color}" stroke-width="0.9" opacity="0.40"/>'
        f'<line x1="14" y1="0" x2="14" y2="7" stroke="{rim_color}" stroke-width="0.9" opacity="0.40"/>'
        f'<line x1="32" y1="-2" x2="32" y2="5" stroke="{rim_color}" stroke-width="0.9" opacity="0.40"/>'
        f'<line x1="50" y1="-5" x2="50" y2="2" stroke="{rim_color}" stroke-width="0.9" opacity="0.40"/>'
        # Right-lit specular hull bevel along bow & upper sheerline
        f'<path d="M8 -2 Q48 -4 88 -14" fill="none" stroke="#fffbeb" stroke-width="2.1" opacity="0.62" stroke-linecap="round"/>'
        # Subtle warm deck bounce wash near stern lantern
        f'<ellipse cx="-66" cy="-14" rx="22" ry="11" fill="url(#sh-gold-aura)" opacity="0.44"/>'
        # Bow marker glint on prow tip
        f'<circle cx="96" cy="-28" r="2.2" fill="#fff3c4" opacity="0.86"/>'
        # Hanging brass stern lantern (static outer translate so lantern_id has zero inline transform)
        f'<g transform="translate(-76, -24)">'
        f'<path d="M2 12 Q-4 2 0 0" fill="none" stroke="{rim_color}" stroke-width="1.1" opacity="0.72"/>'
        f'{lantern_open}'
        f'<circle cx="0" cy="8" r="14" fill="url(#sh-gold-aura)" opacity="0.76"/>'
        f'<line x1="0" y1="0" x2="0" y2="4" stroke="{rim_color}" stroke-width="1.0"/>'
        f'<path d="M-3 4 L3 4 L2 10 L-2 10 Z" fill="#fef3c7" stroke="#b45309" stroke-width="0.9"/>'
        f'<path d="M-4 4 Q0 1 4 4 Z" fill="#b45309" stroke="{rim_color}" stroke-width="0.6"/>'
        f'<circle cx="0" cy="7" r="1.8" fill="#fffbeb"/>'
        f'</g></g>'
        f'</g></g>'
    )
