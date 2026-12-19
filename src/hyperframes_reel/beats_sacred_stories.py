"""Eight richly detailed, physics-driven Quranic & Prophetic Stories scenes (Beats 38-45).

- Beat 38 (parted_sea): Monumental parted curling walls of turquoise sea, buoyant spray splash, prophet staff & full biomechanical stride (Musa AS)
- Beat 39 (whales_depth): Abyssal cathedral arches, swaying kelp fronds, descending ray, bioluminescent motes & kneeling prayer aura (Yunus AS)
- Beat 40 (ark_waves): Multi-ribbed Ark with mast & billowing sail pitching over coupled waves + flapping dove carrying olive twig (Nuh AS)
- Beat 41 (mount_sinai): Terraced Sinai crag, descending Nur pillar, crackling sacred olive-bush sparks & standing witness (At-Tur)
- Beat 42 (aqsa_dome): Ribbed Dome of the Rock shrine, scalloped windows, swaying cypresses, Qibli arches, pendulum lanterns & worshiper
- Beat 43 (well_zamzam): Carved stone wellhead with pulley rope, splashing droplets, blooming water ripples & dua witness
- Beat 44 (night_ascension): Seven rotating concentric celestial star portals + astrolabe ticks ascending into zenith & upward-gazing figure
- Beat 45 (cave_spiderweb): Stratified Thawr cavern, shimmering woven spiderweb, fluttering nesting doves & TWO breathing sheltered companions
"""

from __future__ import annotations

import math
import random

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y, _hanging_lantern_svg
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import (
    build_astrolabe_ticks_svg,
    build_floating_motes,
    build_kneeling_devotion_tweens,
    build_pendulum_lantern_tweens,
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
    build_arcade_courtyard_svg,
    build_ribbed_dome_svg,
    build_stone_well_pavilion_svg,
)


def build_beat_38_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 38 (parted_sea): Towering translucent sapphire/emerald curling wave walls, misty golden seabed path, spray & grounded walker."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b38", t0, dur, seed=3838, count=18, x_min=360, x_max=720, y_min=320, y_max=gy - 40, palette=("#ccfbf1", "#fff3c4", "#99f6e4"), rise=44.0
    )
    w_step, w_reps = capped_cycle(dur, 2.05)
    r_step, r_reps = capped_cycle(dur, 2.40)

    # Animated spray droplets erupting along both curling wave crests (8 left, 8 right)
    spray_anchors = [
        (364, 444), (382, 476), (398, 514), (336, 408), (412, 558), (350, 488), (420, 610), (308, 378),
        (716, 434), (698, 468), (682, 506), (744, 396), (668, 548), (730, 476), (660, 602), (772, 368),
    ]
    spray_svg = "".join(
        f'<circle id="sh-b38-spray-{i}" cx="{sx}" cy="{sy}" r="{3.8 if i % 2 == 0 else 2.6}" '
        f'fill="{"#ffffff" if i % 3 != 0 else "#fff3c4"}" opacity="0.90"/>'
        for i, (sx, sy) in enumerate(spray_anchors)
    )

    # Wet glistening pebbles & small shells hugging curved damp edges of seabed path
    pebbles_svg = "".join(
        f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="#1a3144" stroke="#ffe5a3" stroke-width="0.7" stroke-opacity="0.38"/>'
        for px, py, rx, ry in (
            (378, 1022, 8.5, 3.2), (404, 1048, 10.5, 3.6), (418, 986, 7.0, 2.6), (446, 922, 5.5, 2.0),
            (702, 1024, 9.5, 3.4), (674, 1050, 11.0, 3.8), (660, 980, 7.5, 2.8), (632, 918, 6.0, 2.2),
        )
    )

    markup = f"""
          <!-- Beat 38: Parted Sea (Bahr) — towering translucent sapphire/emerald wave walls, feathered gold shaft & misty seabed path -->
          <g id="sh-beat-38" opacity="0" data-pace="{pace}">
            <defs>
              <linearGradient id="sh-b38-sand-fade" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#0f2536" stop-opacity="0"/>
                <stop offset="32%" stop-color="#122b3e" stop-opacity="0.52"/>
                <stop offset="72%" stop-color="#102133" stop-opacity="0.94"/>
                <stop offset="100%" stop-color="#0b1724" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b38-foam-l" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#ffffff" stop-opacity="0.88"/>
                <stop offset="55%" stop-color="#ccfbf1" stop-opacity="0.54"/>
                <stop offset="100%" stop-color="#5eead4" stop-opacity="0"/>
              </linearGradient>
              <linearGradient id="sh-b38-foam-r" x1="1" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#ffffff" stop-opacity="0.88"/>
                <stop offset="55%" stop-color="#ccfbf1" stop-opacity="0.54"/>
                <stop offset="100%" stop-color="#5eead4" stop-opacity="0"/>
              </linearGradient>
            </defs>
            <!-- Distant bright horizon escape portal + sky glow -->
            <ellipse cx="540" cy="725" rx="340" ry="260" fill="url(#sh-gold-aura)" opacity="0.52"/>
            <ellipse cx="540" cy="700" rx="225" ry="185" fill="url(#sh-dome-glow)" opacity="0.46"/>
            <!-- Feathered #sh-ray-soft-gold shaft pouring cleanly from y=0 into parted sea corridor -->
            <polygon id="sh-b38-ray" points="392,0 688,0 742,1076 338,1076" fill="url(#sh-ray-soft-gold)" opacity="0.44"/>
            <polygon points="468,0 612,0 640,1076 440,1076" fill="url(#sh-ray-soft-gold)" opacity="0.30"/>

            <!-- Softly dissolving wet glistening seabed corridor (fades smoothly into horizon light — zero boxy cutoff!) -->
            <path d="M268 1094 Q388 940 468 710 Q540 692 612 710 Q692 940 812 1094 Z" fill="url(#sh-b38-sand-fade)"/>
            <!-- Golden mirror light wash reflected straight down center of wet sand -->
            <path id="sh-b38-path-glint" d="M416 1094 Q482 930 510 715 Q540 704 570 715 Q598 930 664 1094 Z" fill="url(#sh-ray-soft-gold)" opacity="0.48"/>
            <ellipse cx="540" cy="968" rx="102" ry="24" fill="url(#sh-gold-aura)" opacity="0.36"/>
            <!-- Horizon sea-mist veil dissolving distant shoreline seamlessly -->
            <ellipse cx="540" cy="742" rx="185" ry="72" fill="url(#sh-gold-aura)" opacity="0.58"/>
            <ellipse cx="540" cy="778" rx="160" ry="52" fill="url(#sh-dome-glow)" opacity="0.42"/>
            <!-- Soft curved damp sand-ridge contours -->
            <path d="M454 868 Q540 886 626 868" fill="none" stroke="#99f6e4" stroke-width="0.95" opacity="0.22"/>
            <path d="M414 944 Q540 966 666 944" fill="none" stroke="#99f6e4" stroke-width="1.05" opacity="0.28"/>
            <path d="M368 1026 Q540 1050 712 1026" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.30"/>
            {pebbles_svg}

            <!-- Left towering sculpted translucent curling wave wall (#sh-sea-sapphire / #sh-sea-emerald strata) -->
            <g id="sh-b38-wall-l">
              <path d="M0 1094 L0 268 Q175 244 295 348 Q382 426 426 594 Q456 760 444 960 Q438 1032 418 1094 Z"
                    fill="url(#sh-sea-sapphire)" opacity="0.96"/>
              <path d="M36 1094 L36 336 Q190 318 296 410 Q374 484 410 642 Q432 798 422 978 L412 1094 Z"
                    fill="url(#sh-sea-emerald)" opacity="0.54"/>
              <path d="M0 268 Q175 244 295 348 Q382 426 426 594 Q456 760 444 960 Q438 1032 418 1094"
                    fill="none" stroke="#99f6e4" stroke-width="3.2" stroke-linecap="round" opacity="0.82"/>
              <path d="M22 390 Q206 364 316 468 Q388 552 408 742 Q418 892 400 1054"
                    fill="none" stroke="#ccfbf1" stroke-width="3.2" stroke-linecap="round" opacity="0.52"/>
              <path d="M58 492 Q220 468 322 570 Q378 654 392 842 Q396 958 380 1068"
                    fill="none" stroke="#5eead4" stroke-width="2.2" stroke-linecap="round" opacity="0.42"/>
              <path d="M96 610 Q232 588 318 688 Q364 768 372 940 L360 1072"
                    fill="none" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round" opacity="0.34"/>
              <path d="M128 748 Q242 732 308 824 Q342 892 344 1044"
                    fill="none" stroke="#ffe5a3" stroke-width="1.2" stroke-linecap="round" opacity="0.22"/>
              <!-- Sculpted organic Bezier foam-curl crest ribbon & wispy spray tendrils -->
              <path d="M150 282 Q232 288 286 336 Q312 332 330 358 Q368 382 378 424 Q404 446 408 494 Q432 528 430 578 Q418 548 398 518 Q390 486 368 462 Q350 426 320 402 Q292 370 250 352 Q210 318 150 282 Z"
                    fill="url(#sh-b38-foam-l)"/>
              <path d="M212 314 Q282 342 334 396 Q378 446 404 514 Q420 562 426 626"
                    fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="28 10 14 8" opacity="0.72"/>
              <path d="M276 350 Q314 358 342 390 M332 406 Q364 420 386 458 M378 476 Q400 494 414 538"
                    fill="none" stroke="#f0fdfa" stroke-width="1.9" stroke-linecap="round" opacity="0.68"/>
              <!-- Frothy organic base surge wave curling onto wet sand edge -->
              <path d="M294 1094 Q326 1054 366 1064 Q396 1034 428 1054 Q456 1044 472 1068 Q482 1082 478 1094 Z"
                    fill="#0d3540" stroke="#99f6e4" stroke-width="1.2" opacity="0.76"/>
              <path d="M312 1094 Q342 1062 374 1072 Q402 1048 432 1066 Q456 1058 468 1080 L466 1094 Z"
                    fill="#e6fffa" opacity="0.34"/>
            </g>

            <!-- Right towering sculpted translucent curling wave wall (#sh-sea-emerald / #sh-sea-sapphire strata) -->
            <g id="sh-b38-wall-r">
              <path d="M1080 1094 L1080 256 Q905 232 785 338 Q698 418 654 586 Q624 756 636 958 Q642 1032 662 1094 Z"
                    fill="url(#sh-sea-emerald)" opacity="0.96"/>
              <path d="M1044 1094 L1044 328 Q890 310 784 402 Q706 476 670 638 Q648 794 658 978 L668 1094 Z"
                    fill="url(#sh-sea-sapphire)" opacity="0.52"/>
              <path d="M1080 256 Q905 232 785 338 Q698 418 654 586 Q624 756 636 958 Q642 1032 662 1094"
                    fill="none" stroke="#99f6e4" stroke-width="3.2" stroke-linecap="round" opacity="0.82"/>
              <path d="M1058 380 Q874 354 764 458 Q692 544 672 738 Q662 888 680 1054"
                    fill="none" stroke="#ccfbf1" stroke-width="3.2" stroke-linecap="round" opacity="0.52"/>
              <path d="M1022 484 Q860 460 758 564 Q702 648 688 838 Q684 956 700 1068"
                    fill="none" stroke="#5eead4" stroke-width="2.2" stroke-linecap="round" opacity="0.42"/>
              <path d="M984 602 Q848 580 762 680 Q716 762 708 938 L720 1072"
                    fill="none" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round" opacity="0.34"/>
              <path d="M952 742 Q838 726 772 820 Q738 890 736 1044"
                    fill="none" stroke="#ffe5a3" stroke-width="1.2" stroke-linecap="round" opacity="0.22"/>
              <!-- Sculpted organic Bezier foam-curl crest ribbon & wispy spray tendrils -->
              <path d="M930 270 Q848 276 794 326 Q768 322 750 348 Q712 372 702 414 Q676 436 672 486 Q648 520 650 572 Q662 540 682 510 Q690 478 712 454 Q730 416 760 392 Q788 360 830 342 Q870 306 930 270 Z"
                    fill="url(#sh-b38-foam-r)"/>
              <path d="M868 302 Q798 332 746 386 Q702 436 676 506 Q660 554 654 618"
                    fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="28 10 14 8" opacity="0.72"/>
              <path d="M804 340 Q766 348 738 380 M748 396 Q716 410 694 448 M702 468 Q680 486 666 530"
                    fill="none" stroke="#f0fdfa" stroke-width="1.9" stroke-linecap="round" opacity="0.68"/>
              <!-- Frothy organic base surge wave curling onto wet sand edge -->
              <path d="M786 1094 Q754 1054 714 1064 Q684 1034 652 1054 Q624 1044 608 1068 Q598 1082 602 1094 Z"
                    fill="#0d3540" stroke="#99f6e4" stroke-width="1.2" opacity="0.76"/>
              <path d="M768 1094 Q738 1062 706 1072 Q678 1048 648 1066 Q624 1058 612 1080 L614 1094 Z"
                    fill="#e6fffa" opacity="0.34"/>
            </g>

            <!-- Animated curling wave crest spray droplets -->
            {spray_svg}
            {motes_svg}

            <!-- Grounded crossing figure (clean silhouette, no cane/staff) -->
            <g id="sh-b38-walk-wrap">
              <ellipse cx="526" cy="{gy - 4:.1f}" rx="56" ry="11" fill="url(#sh-shadow-ao)" opacity="0.84"/>
{build_articulated_figure("sh-b38", 522, gy - 6, pose="walking", show_arms=True, scale=1.38, rim_color="#ffe5a3", facing="right")}
            </g>
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b38-wall-l", {{ x: -16, skewX: -0.8, transformOrigin: "0% 100%" }}, {{ x: 12, skewX: 0.9, transformOrigin: "0% 100%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b38-wall-r", {{ x: 16, skewX: 0.8, transformOrigin: "100% 100%" }}, {{ x: -12, skewX: -0.9, transformOrigin: "100% 100%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b38-ray", {{ opacity: 0.30 }}, {{ opacity: 0.56, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b38-path-glint", {{ opacity: 0.34 }}, {{ opacity: 0.62, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_spray_burst_tweens("sh-b38", t0, dur, count=16, lift_y=-54.0, spread_x=56.0, period_s=1.45),
        f'      tl.fromTo("#sh-b38-walk-wrap", {{ y: 12, scale: 1.02, transformOrigin: "50% 100%" }}, {{ y: -48, scale: 0.86, transformOrigin: "50% 100%", duration: {dur:.2f}, ease: "power1.inOut", immediateRender: false }}, {t0:.2f});',
        build_walking_kinematics_tweens("sh-b38", t0, dur, pace=pace),
        motes_tw,
    ])
    return markup, tweens


def build_beat_39_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 39 (whales_depth): Abyssal leviathan silhouette, caustic shafts, swaying kelp blades, bubbles & Yunus prayer."""
    gy = STAGE_GROUND_Y
    rng_bub = random.Random(3901)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b39", t0, dur, seed=3939, count=24, x_min=95, x_max=985, y_min=340, y_max=gy - 20, palette=("#5eead4", "#ffe5a3")
    )
    b_step, b_reps = capped_cycle(dur, 2.35)
    ray_step, ray_reps = capped_cycle(dur, 2.85)

    # Organic swaying kelp stalks with alternating translucent leaf blades (phase-lagged lower + upper tip)
    kelp_specs = [
        (88, 1074, 295, -18),
        (168, 1074, 240, 14),
        (262, 1074, 195, -12),
        (818, 1074, 210, 13),
        (912, 1074, 255, -15),
        (992, 1074, 308, 16),
    ]
    kelp_svg_parts: list[str] = []
    kelp_tw_parts: list[str] = []
    for idx, (kx, ky, kh, bend) in enumerate(kelp_specs):
        mid_y = ky - kh * 0.48
        top_y = ky - kh
        lower_blades = []
        upper_blades = []
        for bi in range(6):
            frac = (bi + 1) / 7.0
            by = ky - kh * frac
            bx = kx + bend * (0.8 if bi % 2 == 0 else 0.35) * (1.0 - abs(frac - 0.5))
            side = -1 if bi % 2 == 0 else 1
            blen = 22.0 + (1.0 - frac * 0.45) * 18.0
            bcurve = -12.0 - (bi % 2) * 5.0
            blade_fill = "#0d4a4e" if bi % 2 == 0 else "#115e59"
            blade_svg = (
                f'<path d="M{bx:.1f} {by:.1f} '
                f'Q{bx + side * blen * 0.55:.1f} {by + bcurve:.1f} {bx + side * blen:.1f} {by - 8.0:.1f} '
                f'Q{bx + side * blen * 0.50:.1f} {by + 9.0:.1f} {bx:.1f} {by + 2.0:.1f} Z" '
                f'fill="{blade_fill}" stroke="#5eead4" stroke-width="0.9" opacity="{0.60 + (bi % 2) * 0.12:.2f}"/>'
            )
            if frac <= 0.52:
                lower_blades.append(blade_svg)
            else:
                upper_blades.append(blade_svg)

        mid_x = kx + bend * 0.55
        tip_x = kx - bend * 0.45
        kelp_svg_parts.append(
            f'<g id="sh-b39-kelp-{idx}">'
            f'<path d="M{kx} {ky} Q{kx + bend} {ky - kh * 0.25:.1f} {mid_x:.1f} {mid_y:.1f}" '
            f'fill="none" stroke="#0c3f44" stroke-width="4.2" stroke-linecap="round" opacity="0.88"/>'
            f'<path d="M{kx + 1} {ky} Q{kx + bend + 1} {ky - kh * 0.25:.1f} {mid_x + 1:.1f} {mid_y:.1f}" '
            f'fill="none" stroke="#5eead4" stroke-width="0.9" opacity="0.28"/>'
            f'{"".join(lower_blades)}'
            f'<g id="sh-b39-kelp-tip-{idx}">'
            f'<path d="M{mid_x:.1f} {mid_y:.1f} Q{mid_x - bend * 0.8:.1f} {ky - kh * 0.76:.1f} {tip_x:.1f} {top_y:.1f}" '
            f'fill="none" stroke="#0f4f52" stroke-width="3.0" stroke-linecap="round" opacity="0.86"/>'
            f'<path d="M{mid_x + 1:.1f} {mid_y:.1f} Q{mid_x - bend * 0.8 + 1:.1f} {ky - kh * 0.76:.1f} {tip_x + 1:.1f} {top_y:.1f}" '
            f'fill="none" stroke="#5eead4" stroke-width="0.8" opacity="0.34"/>'
            f'{"".join(upper_blades)}'
            f'</g></g>'
        )
        step_k, reps_k = capped_cycle(dur, 2.25 + (idx % 3) * 0.28)
        sway_amp = 4.5 + (idx % 2) * 1.8
        delay_k = round(min(dur * 0.22, idx * 0.14), 2)
        kelp_tw_parts.append(
            f'      tl.fromTo("#sh-b39-kelp-{idx}", {{ skewX: {-sway_amp:.1f}, transformOrigin: "50% 100%" }}, '
            f'{{ skewX: {sway_amp:.1f}, transformOrigin: "50% 100%", duration: {step_k:.2f}, repeat: {reps_k}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay_k:.2f});'
        )
        tip_lag = round(min(dur * 0.28, delay_k + 0.22), 2)
        tip_reps = finite_repeat(max(0.20, dur - tip_lag), step_k)
        kelp_tw_parts.append(
            f'      tl.fromTo("#sh-b39-kelp-tip-{idx}", {{ rotation: {-sway_amp * 1.25:.1f}, transformOrigin: "50% 100%" }}, '
            f'{{ rotation: {sway_amp * 1.25:.1f}, transformOrigin: "50% 100%", duration: {step_k:.2f}, repeat: {tip_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + tip_lag:.2f});'
        )

    # Rising expanding bubble columns framing kneeling figure sh-b39
    bub_svg_parts: list[str] = []
    bub_tw_parts: list[str] = []
    for i in range(16):
        is_left = (i % 2) == 0
        bx = rng_bub.randint(338, 412) if is_left else rng_bub.randint(668, 742)
        by = rng_bub.randint(960, 1048)
        br = round(rng_bub.uniform(3.2, 7.6), 1)
        rise_dist = rng_bub.randint(185, 310)
        drift_x = rng_bub.randint(-14, 14)
        bub_svg_parts.append(
            f'<g id="sh-b39-bub-{i}">'
            f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#99f6e4" fill-opacity="0.14" stroke="#ccfbf1" stroke-width="1.0" opacity="0.72"/>'
            f'<circle cx="{bx - br * 0.32:.1f}" cy="{by - br * 0.32:.1f}" r="{max(0.8, br * 0.24):.1f}" fill="#fffbeb" opacity="0.78"/>'
            f'</g>'
        )
        bub_step, _ = capped_cycle(dur, 1.95 + (i % 4) * 0.32)
        bub_delay = round(min(dur * 0.38, (i % 6) * (bub_step / 6.0)), 2)
        bub_reps = finite_repeat(max(0.20, dur - bub_delay), bub_step)
        bub_tw_parts.append(
            f'      tl.fromTo("#sh-b39-bub-{i}", {{ y: 0, x: 0, scale: 0.56, opacity: 0.78, transformOrigin: "50% 50%" }}, '
            f'{{ y: -{rise_dist}, x: {drift_x}, scale: 1.32, opacity: 0.0, transformOrigin: "50% 50%", duration: {bub_step:.2f}, repeat: {bub_reps}, ease: "power1.out", immediateRender: false }}, {t0 + bub_delay:.2f});'
        )

    # Ventral baleen groove striations curving underneath the leviathan's jaw & belly
    baleen_lines = "".join(
        f'<path d="M{515 + j * 14} {502 + j * 1.5:.1f} Q{725 + j * 8} {586 + j * 4.2:.1f} {935 - j * 10} {512 + j * 3.0:.1f}" '
        f'fill="none" stroke="{"#2dd4bf" if j % 3 == 0 else "#164e63"}" stroke-width="{1.4 if j % 3 == 0 else 1.0}" opacity="{0.36 if j % 3 == 0 else 0.52:.2f}"/>'
        for j in range(7)
    )

    markup = f"""
          <!-- Beat 39: Abyssal Prayer in the Depths (Dhun-Nun) — leviathan silhouette, caustic shafts, kelp blades & bubbles -->
          <g id="sh-beat-39" opacity="0">
            <!-- Smooth overhead caustic sunbeams extending cleanly to y=0 (zero blur filters) -->
            <polygon id="sh-b39-ray-1" points="350,0 462,0 470,1080 120,1080" fill="url(#sh-ray-soft-teal)" opacity="0.34"/>
            <polygon id="sh-b39-ray-0" points="452,0 628,0 825,1080 255,1080" fill="url(#sh-ray-soft-teal)" opacity="0.54"/>
            <polygon id="sh-b39-ray-2" points="618,0 732,0 960,1080 610,1080" fill="url(#sh-ray-soft-teal)" opacity="0.38"/>
            <!-- Abyssal leviathan silhouette arching overhead (seamless body-to-tail contour) -->
            <g>
              <!-- Soft belly under-shadow separating whale from prayer sanctuary -->
              <ellipse cx="560" cy="548" rx="390" ry="76" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <!-- Seamless monumental whale body tapering directly into curved tail fluke -->
              <path d="M18 575 Q28 525 76 492 Q46 462 22 405 Q98 446 172 478 C252 364 402 274 575 292 C735 310 885 378 968 452 C992 474 996 496 968 518 C896 574 748 594 590 568 C450 546 296 532 178 518 Q98 544 18 575 Z" fill="#04111f" stroke="#164053" stroke-width="1.6" opacity="0.94"/>
              <!-- Subtle dorsal mid-tone flank plane catching caustic bounce -->
              <path d="M196 466 C285 362 425 288 580 304 C718 318 852 374 946 446 C860 412 722 368 575 362 C428 356 295 404 196 466 Z" fill="#092438" opacity="0.56"/>
              <!-- Soft dorsal caustic rim glow (#5eead4) flowing smoothly toward tail stock -->
              <path d="M112 454 C198 408 320 278 578 294 C730 310 874 374 960 448" fill="none" stroke="#5eead4" stroke-width="5.0" stroke-linecap="round" opacity="0.20"/>
              <path d="M170 470 C272 356 420 282 582 296 C722 310 858 368 948 438" fill="none" stroke="#99f6e4" stroke-width="1.9" stroke-linecap="round" opacity="0.70"/>
              <!-- Delicate tail fluke rim highlight blending seamlessly from peduncle -->
              <path d="M22 405 Q92 446 154 474" fill="none" stroke="#5eead4" stroke-width="1.2" stroke-linecap="round" opacity="0.46"/>
              <!-- Ventral baleen groove striations -->
              {baleen_lines}
              <!-- Lower curved jaw edge & small calm eye glint -->
              <path d="M775 496 Q880 518 964 494" fill="none" stroke="#5eead4" stroke-width="1.1" opacity="0.34"/>
              <circle cx="888" cy="462" r="3.4" fill="#5eead4" opacity="0.62"/>
              <circle cx="889" cy="461" r="1.3" fill="#fffbeb" opacity="0.88"/>
              <!-- Sweeping pectoral fin contour (open top edge so it melts naturally into torso) -->
              <path d="M624 516 C652 574 714 662 798 712 C752 642 710 582 686 520 Z" fill="#051827" opacity="0.92"/>
              <path d="M626 520 C654 576 714 662 798 712 C754 644 712 584 686 524" fill="none" stroke="#5eead4" stroke-width="1.4" stroke-linecap="round" opacity="0.68"/>
              <path d="M636 526 C666 578 720 648 784 696" fill="none" stroke="#2dd4bf" stroke-width="1.0" opacity="0.34"/>
            </g>
            <!-- Abyssal sanctuary ribs framing the kneeling prayer cavern -->
            <path d="M-40 640 Q280 420 540 435 Q800 420 1120 640 L1120 1094 L-40 1094 Z" fill="#030b14" opacity="0.54"/>
            <path d="M120 1068 C165 690 320 538 540 538 C760 538 915 690 960 1068" fill="none" stroke="#164053" stroke-width="3.8" opacity="0.62"/>
            <path d="M210 1068 C248 742 368 602 540 602 C712 602 832 742 870 1068" fill="none" stroke="#5eead4" stroke-width="1.4" opacity="0.32"/>
            <!-- Grounded abyssal seabed contour -->
            <path d="M-10 1094 L-10 1034 Q270 1012 540 1032 T1090 1026 L1090 1094 Z" fill="#020810" stroke="#164e63" stroke-width="1.2" opacity="0.96"/>
            <!-- Swaying kelp stalks with alternating translucent leaf blades -->
            {"".join(kelp_svg_parts)}
            <!-- Rising expanding bubble columns framing sh-b39 -->
            {"".join(bub_svg_parts)}
            <!-- Prayer warmth aura & grounded contact AO under kneeling figure -->
            <circle id="sh-b39-aura" cx="540" cy="962" r="158" fill="url(#sh-gold-aura)" opacity="0.62"/>
            <ellipse cx="540" cy="{gy - 2}" rx="112" ry="20" fill="url(#sh-shadow-ao)" opacity="0.88"/>
            {motes_svg}
{build_articulated_figure("sh-b39", 540, gy - 4, pose="kneeling", show_arms=True, scale=1.50, rim_color="#5eead4")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b39-ray-0", {{ opacity: 0.34 }}, {{ opacity: 0.68, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b39-ray-1", {{ opacity: 0.22 }}, {{ opacity: 0.46, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        f'      tl.fromTo("#sh-b39-ray-2", {{ opacity: 0.24 }}, {{ opacity: 0.50, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.32:.2f});',
        f'      tl.fromTo("#sh-b39-aura", {{ scale: 0.88, opacity: 0.42, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.78, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *kelp_tw_parts,
        *bub_tw_parts,
        build_kneeling_devotion_tweens("sh-b39", t0, dur, sway="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_40_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 40 (ark_waves): Monumental ancient timber Ark riding storm swells with rain, spray & feathered olive dove."""
    rng_rain = random.Random(4042)
    w_step, w_reps = capped_cycle(dur, 2.75 * 0.5)
    w_mid_step, w_mid_reps = capped_cycle(dur, 1.55)
    d_step, d_reps = capped_cycle(dur, 0.46)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b40", t0, dur, seed=4040, count=12, x_min=120, x_max=960, y_min=380, y_max=930, palette=("#ccfbf1", "#ffe5a3")
    )

    # 2-plane storm rain streaks (even = far slower/dimmer, odd = near faster/brighter)
    rain_svg_parts: list[str] = []
    for i in range(24):
        is_near = (i % 2) == 1
        rx = rng_rain.randint(40, 1080)
        ry = rng_rain.randint(90, 860)
        rlen = rng_rain.randint(36, 56) if is_near else rng_rain.randint(24, 38)
        rdx = round(-rlen * 0.22, 1)
        sw = "1.15" if is_near else "0.75"
        col = "#bae6fd" if is_near else "#93c5fd"
        op = "0.34" if is_near else "0.20"
        rain_svg_parts.append(
            f'<line id="sh-b40-rain-{i}" x1="{rx}" y1="{ry}" x2="{rx + rdx:.1f}" y2="{ry + rlen}" '
            f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
        )

    # Bow spray burst droplets anchored at forward prow wave impact (850..908, 912..940)
    spray_svg = "".join(
        f'<circle id="sh-b40-spray-{i}" cx="{852 + (i % 5) * 12}" cy="{930 - (i % 3) * 6}" '
        f'r="{2.4 + (i % 3) * 1.1:.1f}" fill="{"#fffbeb" if i % 3 == 0 else "#ccfbf1"}" opacity="0.82"/>'
        for i in range(10)
    )

    # Vertical outer timber rib frames following the Ark hull cross-section
    rib_xs = [258, 314, 370, 426, 482, 538, 594, 650, 706, 762, 818]
    ribs_svg = "".join(
        f'<path d="M{rx} {818 + int(abs(rx - 538) * 0.018)} Q{rx + (rx - 538) * 0.025:.1f} {888} {rx + (538 - rx) * 0.14:.1f} {956 - abs(rx - 538) * 0.055:.1f}" '
        f'fill="none" stroke="{"#f59e0b" if 355 <= rx <= 655 else "#6b4423"}" stroke-width="4.2" stroke-linecap="round" opacity="{"0.52" if 355 <= rx <= 655 else "0.68"}"/>'
        f'<path d="M{rx + 1.5:.1f} {818 + int(abs(rx - 538) * 0.018)} Q{rx + 1.5 + (rx - 538) * 0.025:.1f} {888} {rx + 1.5 + (538 - rx) * 0.14:.1f} {956 - abs(rx - 538) * 0.055:.1f}" '
        f'fill="none" stroke="{"#ffe5a3" if rx >= 650 else "#99f6e4"}" stroke-width="0.9" opacity="{"0.44" if rx >= 650 else "0.24"}"/>'
        for rx in rib_xs
    )

    # Rivet ticks along riveted multi-strake hull planks
    rivets_svg = "".join(
        f'<circle cx="{rx}" cy="{row_y + (rx - 540) ** 2 * -0.00018:.1f}" r="1.5" fill="#d4a24a" opacity="0.68"/>'
        for row_y in (856, 892, 926)
        for rx in range(280, 820, 48)
    )

    # 5 arched shuttered deckhouse portholes glowing warm amber + light pooling downward onto wet deck ribs
    porthole_xs = [360, 428, 496, 564, 632]
    portholes_svg = "".join(
        f'<g>'
        # Warm light pool spilling downward onto wet deck & outer ribs
        f'<polygon points="{px - 14},800 {px + 14},800 {px + 30},896 {px - 30},896" fill="url(#sh-ray-soft-gold)" opacity="0.34"/>'
        # Hinged wooden side shutters
        f'<rect x="{px - 22}" y="768" width="7" height="29" rx="1" fill="#2c1d12" stroke="#b45309" stroke-width="0.9"/>'
        f'<rect x="{px + 15}" y="768" width="7" height="29" rx="1" fill="#2c1d12" stroke="#b45309" stroke-width="0.9"/>'
        # Arched porthole opening with warm amber glow
        f'<path d="M{px - 13} 798 L{px - 13} 775 A13 13 0 0 1 {px + 13} 775 L{px + 13} 798 Z" fill="#fef3c7" stroke="#f4c465" stroke-width="1.8"/>'
        f'<path d="M{px - 9} 796 L{px - 9} 776 A9 9 0 0 1 {px + 9} 776 L{px + 9} 796 Z" fill="#f59e0b" opacity="0.58"/>'
        f'<line x1="{px}" y1="762" x2="{px}" y2="798" stroke="#2c1d12" stroke-width="1.4" opacity="0.82"/>'
        f'<line x1="{px - 13}" y1="782" x2="{px + 13}" y2="782" stroke="#2c1d12" stroke-width="1.2" opacity="0.72"/>'
        f'</g>'
        for px in porthole_xs
    )

    # Timber guardrail stanchions on aftdeck and foredeck
    guard_posts = "".join(
        f'<line x1="{gx}" y1="{gy_top}" x2="{gx}" y2="{gy_bot}" stroke="#d4a24a" stroke-width="2.0" opacity="0.82"/>'
        for gx, gy_top, gy_bot in [
            (238, 792, 814), (266, 796, 816), (294, 798, 816),
            (708, 798, 816), (738, 796, 815), (768, 792, 812), (798, 786, 808), (828, 779, 802),
        ]
    )

    # Pitched cedar roof plank ribs
    roof_ribs = "".join(
        f'<line x1="{rx}" y1="696" x2="{rx - 14}" y2="736" stroke="#7c4a21" stroke-width="1.4" opacity="0.62"/>'
        for rx in range(326, 688, 22)
    )

    markup = f"""
          <!-- Beat 40: Ark Upon the Swells — monumental timber vessel, storm rain, bow spray & feathered olive dove -->
          <g id="sh-beat-40" opacity="0">
            <!-- Storm sky cloud banks framing upper-right golden cloud break -->
            <path d="M-20 0 L1100 0 L1100 285 Q920 320 790 250 Q660 190 540 275 Q340 345 160 280 Q40 245 -20 315 Z" fill="#060e1a" opacity="0.72"/>
            <path d="M-20 265 Q190 215 390 285 Q520 325 650 240 L-20 390 Z" fill="#0b1a2d" stroke="#99f6e4" stroke-width="1.0" opacity="0.34"/>
            <!-- Cloud-break volumetric beam upper-right extending cleanly to y=0 -->
            <ellipse cx="760" cy="295" rx="340" ry="190" fill="url(#sh-gold-aura)" opacity="0.56"/>
            <polygon id="sh-b40-beam" points="688,0 928,0 775,980 285,980" fill="url(#sh-ray-soft-gold)" opacity="0.62"/>
            <!-- 2-plane storm rain sheet kept behind the Ark so glowing portholes stay crisp -->
            <g opacity="0.58">{"".join(rain_svg_parts)}</g>
            <!-- Back storm swell (#sh-sea-sapphire) -->
            <path id="sh-b40-sw-back" d="M-60 912 Q160 848 390 906 T850 886 T1160 916 L1160 1094 L-60 1094 Z" fill="url(#sh-sea-sapphire)" stroke="#99f6e4" stroke-width="1.4" opacity="0.88"/>
            <!-- Mid churning wave swell -->
            <path id="sh-b40-sw-mid" d="M-70 946 Q180 888 430 942 T900 924 T1170 956 L1170 1094 L-70 1094 Z" fill="url(#sh-sea-sapphire)" stroke="#5eead4" stroke-width="1.8" opacity="0.94"/>
            <!-- Dark trough ambient occlusion under hull belly -->
            <ellipse id="sh-b40-shadow" cx="540" cy="952" rx="330" ry="34" fill="url(#sh-shadow-ao)" opacity="0.72"/>
            <!-- Monumental Sculpted Ancient Timber Ark -->
            <g id="sh-b40-ark">
              <!-- Standing rigging stays & shrouds -->
              <line x1="572" y1="472" x2="906" y2="738" stroke="#ffe5a3" stroke-width="1.3" opacity="0.52"/>
              <line x1="572" y1="472" x2="425" y2="528" stroke="#ffe5a3" stroke-width="1.1" opacity="0.44"/>
              <line x1="425" y1="528" x2="156" y2="732" stroke="#99f6e4" stroke-width="1.1" opacity="0.42"/>
              <line x1="572" y1="484" x2="665" y2="732" stroke="#f4c465" stroke-width="1.0" opacity="0.38"/>
              <line x1="425" y1="540" x2="342" y2="732" stroke="#d4a24a" stroke-width="1.0" opacity="0.36"/>
              <!-- Aft mast & yardarm -->
              <path d="M420 718 L430 718 L427 522 L423 522 Z" fill="#2c1d12" stroke="#f4c465" stroke-width="1.2"/>
              <line x1="392" y1="544" x2="498" y2="532" stroke="#d4a24a" stroke-width="2.4" stroke-linecap="round"/>
              <path d="M424 522 Q406 518 394 524 Q408 528 424 529 Z" fill="#99f6e4" opacity="0.62"/>
              <!-- Aft stitched billowing sail (luff at x=425 for clean 0% 50% billow) -->
              <g id="sh-b40-sail-aft">
                <path d="M425 540 Q482 586 492 668 Q458 656 425 662 Z" fill="#fde68a" stroke="#f4c465" stroke-width="1.4" opacity="0.42"/>
                <path d="M442 548 Q468 594 470 661" fill="none" stroke="#fffbeb" stroke-width="0.9" opacity="0.34"/>
                <path d="M428 576 Q456 610 455 659" fill="none" stroke="#d97706" stroke-width="0.85" opacity="0.34"/>
              </g>
              <!-- Main stepped mast & yardarm -->
              <path d="M565 702 L579 702 L575 462 L569 462 Z" fill="#2c1d12" stroke="#ffe5a3" stroke-width="1.4"/>
              <circle cx="572" cy="460" r="3.8" fill="#ffe5a3" opacity="0.94"/>
              <path d="M570 462 Q546 456 526 464 Q544 468 570 470 Z" fill="#ffe5a3" opacity="0.78"/>
              <line x1="534" y1="494" x2="682" y2="476" stroke="#ffe5a3" stroke-width="3.0" stroke-linecap="round"/>
              <!-- Main stitched billowing sail (luff anchored at x=572) -->
              <g id="sh-b40-sail">
                <path d="M572 486 Q664 552 680 658 Q628 646 572 652 Z" fill="#fef3c7" stroke="#ffe5a3" stroke-width="1.8" opacity="0.52"/>
                <path d="M594 498 Q640 562 648 648" fill="none" stroke="#fffbeb" stroke-width="1.1" opacity="0.42"/>
                <path d="M582 522 Q620 578 622 649" fill="none" stroke="#d97706" stroke-width="0.95" opacity="0.36"/>
                <path d="M576 558 Q602 598 602 649" fill="none" stroke="#d97706" stroke-width="0.9" opacity="0.32"/>
                <path d="M572 486 Q664 552 680 658" fill="none" stroke="#fffbeb" stroke-width="2.0" opacity="0.74"/>
              </g>
              <!-- Pitched ribbed cedar deckhouse -->
              <rect x="312" y="732" width="376" height="86" rx="4" fill="#171210" stroke="#d4a24a" stroke-width="1.8"/>
              <path d="M298 736 L500 692 L702 736 Z" fill="#2b1c12" stroke="#ffe5a3" stroke-width="1.8"/>
              <line x1="298" y1="736" x2="500" y2="692" stroke="#99f6e4" stroke-width="1.4" opacity="0.42"/>
              <line x1="500" y1="692" x2="702" y2="736" stroke="#fffbeb" stroke-width="2.2" opacity="0.72"/>
              {roof_ribs}
              <line x1="306" y1="744" x2="694" y2="744" stroke="#f4c465" stroke-width="1.5" opacity="0.58"/>
              <!-- 5 arched shuttered portholes glowing warm amber & pooling onto wet deck ribs -->
              {portholes_svg}
              <!-- Timber guardrail on aftdeck & foredeck -->
              <path d="M214 790 Q262 798 312 798" fill="none" stroke="#d4a24a" stroke-width="2.2" opacity="0.86"/>
              <path d="M688 798 Q772 794 848 772" fill="none" stroke="#ffe5a3" stroke-width="2.2" opacity="0.88"/>
              {guard_posts}
              <!-- Standing figure sh-b40 grounded on raised forward deck -->
{build_articulated_figure("sh-b40", 764, 808, pose="standing", show_arms=True, scale=1.06, rim_color="#ffe5a3", facing="right")}
              <!-- Sweeping ancient timber hull with curved prow & sternpost -->
              <path d="M148 732 Q194 756 226 802 Q536 832 848 792 Q886 764 916 738 Q928 772 908 812 L846 942 Q540 982 238 942 L172 806 Q152 768 148 732 Z" fill="#131620" stroke="#f4c465" stroke-width="2.4"/>
              <!-- Deeper shadow belly keel under waterline -->
              <path d="M244 926 Q540 962 842 924 L824 952 Q540 986 260 950 Z" fill="#060b14" opacity="0.92"/>
              <!-- Multi-strake horizontal plank seams -->
              <path d="M196 842 Q540 872 886 832" fill="none" stroke="#d4a24a" stroke-width="1.6" opacity="0.54"/>
              <path d="M216 876 Q540 904 868 866" fill="none" stroke="#b45309" stroke-width="1.5" opacity="0.46"/>
              <path d="M236 910 Q540 936 850 900" fill="none" stroke="#92400e" stroke-width="1.4" opacity="0.44"/>
              <!-- Vertical outer timber rib frames & plank rivets -->
              {ribs_svg}
              {rivets_svg}
              <!-- Directional hull rims: cool storm mist left, warm gold cloud-break right -->
              <path d="M148 732 Q178 796 222 882" fill="none" stroke="#99f6e4" stroke-width="2.2" stroke-linecap="round" opacity="0.48"/>
              <path d="M620 818 Q776 806 848 792 Q886 764 916 738" fill="none" stroke="#fffbeb" stroke-width="2.6" stroke-linecap="round" opacity="0.82"/>
              <circle cx="916" cy="738" r="3.4" fill="#ffe5a3" opacity="0.90"/>
            </g>
            <!-- Bow spray burst droplets around sweeping prow wave impact -->
            {spray_svg}
            <!-- Front churning storm wave swell with curling foam crests -->
            <path id="sh-b40-sw-front" d="M-80 996 Q170 930 420 986 T910 962 T1180 1002 L1180 1094 L-80 1094 Z" fill="url(#sh-sea-sapphire)" stroke="#5eead4" stroke-width="2.2" opacity="0.98"/>
            <path d="M65 966 Q180 946 290 968 M475 974 Q605 954 715 972 M845 968 Q945 948 1030 970" fill="none" stroke="#ccfbf1" stroke-width="3.0" stroke-linecap="round" opacity="0.48"/>
            <!-- Upgraded multi-feathered herald dove carrying leafy olive sprig -->
            <g transform="translate(838, 502)">
              <g id="sh-b40-dove">
                <!-- Far wing shaded slightly behind body -->
                <path d="M-4 -4 Q-16 -32 -38 -24 Q-20 -10 -4 0 Z" fill="#cbd5e1" opacity="0.74"/>
                <!-- Fanned tail feathers -->
                <path d="M-16 6 L-44 0 L-39 8 L-46 15 L-18 12 Z" fill="#fef3c7" stroke="#f4c465" stroke-width="0.9" opacity="0.92"/>
                <!-- Streamlined body, breast & head -->
                <path d="M-18 8 Q-4 -8 18 -4 Q28 -6 34 0 Q27 6 18 8 Q2 16 -18 8 Z" fill="#fffbeb" stroke="#fde68a" stroke-width="1.0"/>
                <circle cx="26" cy="-1" r="1.4" fill="#1e293b"/>
                <path d="M33 0 L41 2 L32 4 Z" fill="#f59e0b"/>
                <!-- Leafy olive sprig carried in beak -->
                <path d="M38 2 Q52 -4 64 -14" stroke="#34d399" stroke-width="2.0" fill="none" stroke-linecap="round"/>
                <ellipse cx="46" cy="-4" rx="4.5" ry="2.2" transform="rotate(-35 46 -4)" fill="#10b981"/>
                <ellipse cx="53" cy="-2" rx="4.5" ry="2.2" transform="rotate(15 53 -2)" fill="#34d399"/>
                <ellipse cx="56" cy="-11" rx="4.6" ry="2.2" transform="rotate(-48 56 -11)" fill="#10b981"/>
                <ellipse cx="64" cy="-14" rx="4.2" ry="2.0" transform="rotate(-22 64 -14)" fill="#6ee7b7"/>
                <!-- Near multi-feathered wing (animated at shoulder joint) -->
                <g id="sh-b40-wing">
                  <path d="M4 -2 Q-10 -34 -42 -28 Q-34 -18 -46 -12 Q-30 -6 -38 0 Q-18 4 -2 6 Z" fill="#fffbeb" stroke="#fde68a" stroke-width="1.1" opacity="0.96"/>
                  <path d="M-10 -12 Q-26 -16 -38 -14 M-6 -4 Q-20 -6 -32 -4" fill="none" stroke="#d97706" stroke-width="0.7" opacity="0.34"/>
                </g>
              </g>
            </g>
            {motes_svg}
          </g>"""

    aft_lag = round(min(dur * 0.16, 0.20), 2)
    aft_reps = finite_repeat(max(0.20, dur - aft_lag), w_step)
    tweens = "\n".join([
        build_vessel_buoyancy_tweens(
            "sh-b40-ark",
            t0,
            dur,
            waterline_lx=540.0,
            waterline_ly=932.0,
            heave_px=14.0,
            pitch_deg=3.8,
            period_s=2.75,
            sail_id="sh-b40-sail",
            shadow_id="sh-b40-shadow",
        ),
        f'      tl.fromTo("#sh-b40-sail-aft", {{ scaleX: 0.90, skewX: -2.0, transformOrigin: "0% 50%" }}, {{ scaleX: 1.10, skewX: 2.6, transformOrigin: "0% 50%", duration: {w_step:.2f}, repeat: {aft_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + aft_lag:.2f});',
        f'      tl.fromTo("#sh-b40-beam", {{ opacity: 0.44 }}, {{ opacity: 0.72, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b40-sw-back", {{ x: -24 }}, {{ x: 24, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b40-sw-mid", {{ x: 18 }}, {{ x: -20, duration: {w_mid_step:.2f}, repeat: {w_mid_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.14:.2f});',
        f'      tl.fromTo("#sh-b40-sw-front", {{ x: 30 }}, {{ x: -30, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_spray_burst_tweens("sh-b40", t0, dur, count=10, lift_y=-44.0, spread_x=42.0, period_s=1.45),
        build_rain_sheet_tweens("sh-b40", t0, dur, count=24, fall_y=165.0, slant_x=-36.0, period_s=0.92),
        f'      tl.fromTo("#sh-b40-dove", {{ x: 115, y: -38 }}, {{ x: -165, y: 22, duration: {dur:.2f}, ease: "power1.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b40-wing", {{ scaleY: 0.34, transformOrigin: shLocalOrigin("#sh-b40-wing", 2, 4) }}, {{ scaleY: 1.18, transformOrigin: shLocalOrigin("#sh-b40-wing", 2, 4), duration: {d_step:.2f}, repeat: {d_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_standing_gesture_tweens("sh-b40", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_41_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 41 (mount_sinai): Sculpted At-Tur peak, feathered Nur shaft from y=0, glowing olive bush on rock ledge & grounded witness."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.25)
    r_step, r_reps = capped_cycle(dur, 2.60)
    m_step, m_reps = capped_cycle(dur, 3.80)
    fl_step, fl_reps = capped_cycle(dur, 1.45)

    motes_svg, motes_tw = build_floating_motes(
        "sh-b41",
        t0,
        dur,
        seed=4141,
        count=18,
        x_min=555,
        x_max=735,
        y_min=615,
        y_max=880,
        palette=("#fffbeb", "#ffe5a3", "#fb923c"),
        rise=64.0,
    )

    # Organic layered olive-thorn bush canopy lobes seated solidly on rocky outcrop ledge
    bush_lobes = "".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.3" opacity="{op:.2f}"/>'
        for cx, cy, rx, ry, fill, stroke, op in (
            (598, 848, 28, 20, "#0a221f", "#f4c465", 0.96),
            (684, 846, 29, 20, "#0a221f", "#ffe5a3", 0.96),
            (614, 822, 30, 23, "#0d2b26", "#fde68a", 0.96),
            (668, 820, 31, 22, "#0d2b26", "#fde68a", 0.96),
            (641, 804, 34, 26, "#10362f", "#fffbeb", 0.97),
            (641, 832, 26, 18, "#173d31", "#fb923c", 0.85),
        )
    )

    # Small glowing sacred ember tongues tucked inside branches (deterministic, zero blur filters)
    bush_sparks = "".join(
        f'<path id="sh-b41-flame-{i}" d="M{fx - fw:.1f} {fy:.1f} Q{fx - fw * 0.4:.1f} {fy - fh * 0.55:.1f} {fx:.1f} {fy - fh:.1f} '
        f'Q{fx + fw * 0.4:.1f} {fy - fh * 0.55:.1f} {fx + fw:.1f} {fy:.1f} Z" fill="{col}" opacity="0.88"/>'
        for i, (fx, fy, fw, fh, col) in enumerate((
            (622, 832, 6.0, 18.0, "#fb923c"),
            (641, 826, 8.5, 28.0, "#fde68a"),
            (660, 834, 6.0, 19.0, "#fb923c"),
            (641, 822, 4.5, 16.0, "#fffbeb"),
        ))
    )

    markup = f"""
          <!-- Beat 41: Sacred Mount Sinai (At-Tur) — dramatic layered massif, feathered Nur shaft from y=0 & glowing sacred bush -->
          <g id="sh-beat-41" opacity="0">
            <defs>
              <radialGradient id="sh-b41-sky-glow" cx="59%" cy="30%" r="58%">
                <stop offset="0%" stop-color="#f4c465" stop-opacity="0.28"/>
                <stop offset="42%" stop-color="#2c2a3e" stop-opacity="0.22"/>
                <stop offset="100%" stop-color="#060b16" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="sh-b41-rock-lit" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#3c342f" stop-opacity="0.98"/>
                <stop offset="48%" stop-color="#1e2230" stop-opacity="0.99"/>
                <stop offset="100%" stop-color="#0a101d" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b41-rock-dark" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#131c2e" stop-opacity="0.98"/>
                <stop offset="100%" stop-color="#060b16" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b41-ground" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#161f30" stop-opacity="1"/>
                <stop offset="38%" stop-color="#0b1220" stop-opacity="1"/>
                <stop offset="100%" stop-color="#04070e" stop-opacity="1"/>
              </linearGradient>
              <radialGradient id="sh-b41-bush-pool" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#fde68a" stop-opacity="0.56"/>
                <stop offset="45%" stop-color="#f97316" stop-opacity="0.24"/>
                <stop offset="100%" stop-color="#0b1220" stop-opacity="0"/>
              </radialGradient>
            </defs>

            <!-- Night-to-revelation sky wash & subtle stars -->
            <rect x="0" y="0" width="1080" height="960" fill="url(#sh-b41-sky-glow)"/>
            <circle cx="148" cy="186" r="1.5" fill="#cbd5e1" opacity="0.56"/>
            <circle cx="242" cy="134" r="1.8" fill="#fffbeb" opacity="0.68"/>
            <circle cx="318" cy="248" r="1.2" fill="#99f6e4" opacity="0.48"/>
            <circle cx="886" cy="172" r="1.6" fill="#fffbeb" opacity="0.62"/>
            <circle cx="964" cy="244" r="1.4" fill="#cbd5e1" opacity="0.50"/>
            <circle cx="820" cy="128" r="1.2" fill="#ffe5a3" opacity="0.58"/>

            <!-- Luminous summit aura halo behind At-Tur peak -->
            <ellipse id="sh-b41-summit-glow" cx="640" cy="360" rx="310" ry="230" fill="url(#sh-gold-aura)" opacity="0.64"/>

            <!-- Feathered golden Nur revelation shafts starting cleanly at y=0 (zero blur filters) -->
            <polygon points="390,0 890,0 1005,948 275,948" fill="url(#sh-ray-soft-teal)" opacity="0.16"/>
            <polygon id="sh-b41-nur" points="480,0 800,0 885,952 395,952" fill="url(#sh-ray-soft-gold)" opacity="0.54"/>
            <polygon id="sh-b41-nur-core" points="562,0 718,0 765,952 515,952" fill="url(#sh-ray-soft-gold)" opacity="0.44"/>

            <!-- Far flanking mountain ridges (cool shadow plane for atmospheric depth) -->
            <path d="M0 956 L0 704 L118 618 L244 684 L388 594 L520 676 L520 956 Z" fill="#070e1c" opacity="0.92"/>
            <path d="M0 704 L118 618 L244 684 L388 594 L520 676" fill="none" stroke="#5eead4" stroke-width="1.0" opacity="0.22"/>
            <path d="M740 956 L740 656 L868 584 L986 648 L1080 598 L1080 956 Z" fill="#070e1c" opacity="0.92"/>
            <path d="M740 656 L868 584 L986 648 L1080 598" fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.28"/>

            <!-- Central towering sculpted massif of Mount Sinai (At-Tur) — lit zenith/right face vs dark left slope -->
            <path d="M188 958 L322 762 L446 656 L552 468 L640 342 L732 456 L844 624 L966 786 L1080 958 Z"
                  fill="url(#sh-b41-rock-dark)"/>
            <!-- Sunlit/Nur-lit ridge facets facing summit light -->
            <path d="M640 342 L732 456 L844 624 L966 786 L786 958 L612 958 L636 692 L608 518 Z"
                  fill="url(#sh-b41-rock-lit)"/>
            <path d="M552 468 L640 342 L608 518 L518 648 L472 786 L342 958 L188 958 L322 762 L446 656 Z"
                  fill="#0a1222" opacity="0.65"/>
            <!-- Crisp summit light rim & layered geological strata lines -->
            <path d="M552 468 L640 342 L732 456 L844 624" fill="none" stroke="#fff3c4" stroke-width="2.2" opacity="0.78"/>
            <path d="M322 762 L446 656 L552 468" fill="none" stroke="#f4c465" stroke-width="1.3" opacity="0.38"/>
            <path d="M598 468 L698 492 M544 590 L748 622 M648 708 L832 746 M420 742 L532 758"
                  fill="none" stroke="#ffe5a3" stroke-width="1.0" opacity="0.24"/>

            <!-- Low drifting valley mist strata hugging base of At-Tur -->
            <g id="sh-b41-mist-l">
              <path d="M-60 946 Q90 842 250 868 Q390 844 510 912 L510 960 L-60 960 Z" fill="url(#sh-ray-soft-teal)" opacity="0.18"/>
            </g>
            <g id="sh-b41-mist-r">
              <path d="M1140 946 Q990 838 830 864 Q690 840 570 912 L570 960 L1140 960 Z" fill="url(#sh-ray-soft-gold)" opacity="0.20"/>
            </g>

            <!-- Grounded desert-stone foreground terrace (y=942..1094) -->
            <path d="M0 1094 L0 954 Q280 936 560 948 Q840 934 1080 950 L1080 1094 Z" fill="url(#sh-b41-ground)"/>
            <path d="M180 944 Q560 934 890 944" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.30"/>

            <!-- Stepped rocky outcrop ledge supporting the sacred bush flush (zero floating!) -->
            <ellipse cx="642" cy="960" rx="145" ry="22" fill="url(#sh-shadow-ao)" opacity="0.82"/>
            <path d="M518 958 L544 904 L608 880 L692 882 L746 912 L772 958 Z"
                  fill="#101828" stroke="#f4c465" stroke-width="1.2"/>
            <path d="M544 904 L608 880 L692 882 L746 912" fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.68"/>
            <path d="M608 880 L692 882 L712 958 L586 958 Z" fill="#1d2433" opacity="0.72"/>

            <!-- Warm amber light pool spilling from sacred bush onto stone outcrop & floor -->
            <ellipse id="sh-b41-bush-glow" cx="641" cy="832" rx="152" ry="138" fill="url(#sh-ember-glow)" opacity="0.76"/>
            <ellipse cx="641" cy="952" rx="170" ry="30" fill="url(#sh-b41-bush-pool)" opacity="0.68"/>
            <polygon points="560,944 722,944 786,1094 496,1094" fill="url(#sh-reflection-fade)" opacity="0.28"/>

            <!-- Sculpted sacred glowing olive-thorn bush seated flush on rock outcrop -->
            <ellipse cx="641" cy="884" rx="48" ry="10" fill="url(#sh-shadow-ao)" opacity="0.85"/>
            <g>
              <path d="M626 886 Q632 862 630 838 L652 838 Q650 862 658 886 Z" fill="#1e1714" stroke="#f4c465" stroke-width="1.1"/>
              <path d="M636 860 L612 838 M646 856 L672 838 M641 852 L641 820" stroke="#fde68a" stroke-width="1.8" stroke-linecap="round" opacity="0.72"/>
              {bush_lobes}
              {bush_sparks}
            </g>

            <!-- Grounded dark basalt foreground boulders flanking the rocky valley -->
            <g>
              <ellipse cx="142" cy="1038" rx="108" ry="18" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <path d="M44 1038 L78 982 L148 962 L218 994 L244 1038 Z" fill="#09101c" stroke="#334155" stroke-width="1.2"/>
              <path d="M148 962 L218 994 L244 1038" fill="none" stroke="#f4c465" stroke-width="1.5" opacity="0.54"/>
            </g>
            <g>
              <ellipse cx="946" cy="1032" rx="94" ry="16" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <path d="M856 1032 L886 986 L944 966 L1012 988 L1036 1032 Z" fill="#09101c" stroke="#334155" stroke-width="1.2"/>
              <path d="M886 986 L944 966" fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.62"/>
            </g>

            {motes_svg}

            <!-- Leftward cast shadow away from sacred bush + AO contact shadow under standing witness -->
            <ellipse id="sh-b41-cast-shadow" cx="322" cy="{gy - 12:.1f}" rx="84" ry="13" fill="url(#sh-shadow-ao)" opacity="0.64"/>
            <ellipse cx="386" cy="{gy - 14:.1f}" rx="54" ry="11" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b41", 386, gy - 16, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3", facing="right")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b41-nur", {{ opacity: 0.36 }}, {{ opacity: 0.68, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b41-nur-core", {{ opacity: 0.28 }}, {{ opacity: 0.60, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.14:.2f});',
        f'      tl.fromTo("#sh-b41-summit-glow", {{ scale: 0.92, opacity: 0.46, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.78, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b41-bush-glow", {{ scale: 0.90, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.16, opacity: 0.88, transformOrigin: "50% 50%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *[
            f'      tl.fromTo("#sh-b41-flame-{i}", {{ scaleY: 0.82, opacity: 0.70, transformOrigin: "50% 100%" }}, {{ scaleY: 1.18, opacity: 1.0, transformOrigin: "50% 100%", duration: {fl_step:.2f}, repeat: {fl_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.12:.2f});'
            for i in range(4)
        ],
        f'      tl.fromTo("#sh-b41-mist-l", {{ x: -16 }}, {{ x: 18, duration: {m_step:.2f}, repeat: {m_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b41-mist-r", {{ x: 16 }}, {{ x: -18, duration: {m_step:.2f}, repeat: {m_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        build_shadow_pulse_tweens("sh-b41-cast-shadow", t0, dur, period_s=2.90, shift_x=5.0, min_opacity=0.46, max_opacity=0.72),
        build_standing_gesture_tweens("sh-b41", t0, dur, gesture="heart", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_42_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 42 (aqsa_dome): Octagonal Qubbat as-Sakhrah with ribbed gold dome, cobalt tile frieze, mawaazeen arcades & limestone terrace."""
    gy = STAGE_GROUND_Y
    g_step, g_reps = capped_cycle(dur, 2.40)
    r_step, r_reps = capped_cycle(dur, 2.80)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b42", t0, dur, seed=4242, count=16, x_min=190, x_max=890, y_min=360, y_max=930, palette=("#fffbeb", "#ffe5a3", "#99f6e4")
    )

    # Geometric glazed ceramic diamond mosaic band running across octagonal cornice frieze
    tile_diamonds = "".join(
        f'<polygon points="{tx},742 {tx + 12},754 {tx},766 {tx - 12},754" fill="{"#14b8a6" if idx % 2 == 0 else "#f4c465"}" opacity="0.54"/>'
        for idx, tx in enumerate(range(314, 774, 28))
    )

    # Subtle crenellation merlons crowning the octagonal roofline
    merlons = "".join(
        f'<rect x="{mx}" y="721" width="16" height="11" rx="2" fill="#13233e" stroke="#ffe5a3" stroke-width="0.9" opacity="0.88"/>'
        for mx in range(304, 768, 28)
    )

    # Perspective limestone courtyard paving seams fanning downward from sanctuary facade
    paving_lines = "".join(
        f'<line x1="{540 + dx_t}" y1="950" x2="{540 + dx_b}" y2="1094" stroke="{col}" stroke-width="0.95" opacity="{op:.2f}"/>'
        for dx_t, dx_b, col, op in (
            (-420, -610, "#5eead4", 0.14),
            (-295, -455, "#f4c465", 0.20),
            (-175, -280, "#ffe5a3", 0.24),
            (-76, -134, "#ffe5a3", 0.28),
            (76, 134, "#ffe5a3", 0.28),
            (175, 280, "#ffe5a3", 0.24),
            (295, 455, "#f4c465", 0.20),
            (420, 610, "#5eead4", 0.14),
        )
    )

    # Recessed arched lancet windows glowing gently inside octagonal blind arches
    lancet_xs = (336, 412, 488, 592, 668, 744)
    lancets = "".join(
        f'<path d="M{lx - 11} 856 L{lx - 11} 826 Q{lx} 808 {lx + 11} 826 L{lx + 11} 856 Z" '
        f'fill="#122b3e" stroke="#5eead4" stroke-width="1.0" opacity="0.72"/>'
        f'<circle cx="{lx}" cy="832" r="5" fill="#fde68a" opacity="0.52"/>'
        for lx in lancet_xs
    )

    markup = f"""
          <!-- Beat 42: Al-Aqsa Sanctuary — octagonal Qubbat as-Sakhrah, ribbed gilded dome, cobalt tile frieze, mawaazeen arcades & terrace -->
          <g id="sh-beat-42" opacity="0">
            <defs>
              <radialGradient id="sh-b42-sky-wash" cx="50%" cy="38%" r="60%">
                <stop offset="0%" stop-color="#22375a" stop-opacity="0.54"/>
                <stop offset="52%" stop-color="#0f1e36" stop-opacity="0.34"/>
                <stop offset="100%" stop-color="#060c18" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="sh-b42-tile-frieze" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#0c283d" stop-opacity="1"/>
                <stop offset="50%" stop-color="#134e63" stop-opacity="1"/>
                <stop offset="100%" stop-color="#0c283d" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b42-marble-main" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#14233b" stop-opacity="1"/>
                <stop offset="55%" stop-color="#0e1a2e" stop-opacity="1"/>
                <stop offset="100%" stop-color="#0a1322" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b42-terrace" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#132033" stop-opacity="1"/>
                <stop offset="40%" stop-color="#0b1322" stop-opacity="1"/>
                <stop offset="100%" stop-color="#050912" stop-opacity="1"/>
              </linearGradient>
            </defs>

            <!-- Serene dawn sanctuary sky wash & subtle stars -->
            <rect x="0" y="0" width="1080" height="952" fill="url(#sh-b42-sky-wash)"/>
            <circle cx="152" cy="184" r="1.4" fill="#fffbeb" opacity="0.54"/>
            <circle cx="298" cy="138" r="1.3" fill="#99f6e4" opacity="0.48"/>
            <circle cx="786" cy="146" r="1.6" fill="#fffbeb" opacity="0.60"/>
            <circle cx="928" cy="204" r="1.3" fill="#cbd5e1" opacity="0.46"/>

            <!-- Golden sanctuary aura behind gilded dome + feathered ray shafts from y=0 -->
            <circle id="sh-b42-halo" cx="540" cy="542" r="345" fill="url(#sh-gold-aura)" opacity="0.68"/>
            <polygon points="320,0 760,0 910,952 170,952" fill="url(#sh-ray-soft-teal)" opacity="0.16"/>
            <polygon id="sh-b42-ray" points="424,0 656,0 778,954 302,954" fill="url(#sh-ray-soft-gold)" opacity="0.34"/>

            <!-- Flanking stepped stone colonnade arcades (mawaazeen) framing Qubbat as-Sakhrah -->
            <g>
              <path d="M18 950 L18 796 L282 796 L282 950 L256 950 L256 854 Q228 824 200 854 L200 950 L176 950 L176 854 Q148 824 120 854 L120 950 L96 950 L96 854 Q68 824 40 854 L40 950 Z"
                    fill="#0b1526" stroke="#f4c465" stroke-width="1.3" opacity="0.92"/>
              <path d="M18 796 L282 796" stroke="#ffe5a3" stroke-width="2.0" opacity="0.68"/>
              <path d="M798 950 L798 796 L1062 796 L1062 950 L1040 950 L1040 854 Q1012 824 984 854 L984 950 L960 950 L960 854 Q932 824 904 854 L904 950 L880 950 L880 854 Q852 824 824 854 L824 950 Z"
                    fill="#0b1526" stroke="#f4c465" stroke-width="1.3" opacity="0.92"/>
              <path d="M798 796 L1062 796" stroke="#ffe5a3" stroke-width="2.0" opacity="0.68"/>
            </g>

            <!-- Wrought-iron lantern brackets anchored solidly to mawaazeen inner piers -->
            <path d="M254 812 L286 812 L286 822 M254 824 Q270 818 282 812" fill="none" stroke="#d4a24a" stroke-width="2.0" opacity="0.86"/>
            <path d="M826 812 L794 812 L794 822 M826 824 Q810 818 798 812" fill="none" stroke="#d4a24a" stroke-width="2.0" opacity="0.86"/>

            <!-- Terraced Mediterranean cypresses rooted in low limestone planter curbs -->
            <g id="sh-b42-cyp-l">
              <ellipse cx="192" cy="952" rx="34" ry="8" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <path d="M186 950 L198 950 L195 856 L189 856 Z" fill="#181512"/>
              <path d="M164 892 C150 814 156 728 174 646 C182 608 186 582 192 560 C198 582 202 608 210 646 C228 728 234 814 220 892 Q192 910 164 892 Z"
                    fill="#081d25" stroke="#5eead4" stroke-width="1.2"/>
              <path d="M192 560 C198 582 202 608 210 646 C228 728 234 814 220 892"
                    fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.62"/>
              <path d="M186 672 Q198 696 196 742 M182 764 Q204 794 198 852"
                    fill="none" stroke="#14b8a6" stroke-width="1.0" opacity="0.34"/>
            </g>
            <g id="sh-b42-cyp-r">
              <ellipse cx="888" cy="952" rx="34" ry="8" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <path d="M882 950 L894 950 L891 856 L885 856 Z" fill="#181512"/>
              <path d="M860 892 C846 814 852 728 870 646 C878 608 882 582 888 560 C894 582 898 608 906 646 C924 728 930 814 916 892 Q888 910 860 892 Z"
                    fill="#081d25" stroke="#5eead4" stroke-width="1.2"/>
              <path d="M888 560 C882 582 878 608 870 646 C852 728 846 814 860 892"
                    fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.62"/>
              <path d="M894 672 Q882 696 884 742 M898 764 Q876 794 882 852"
                    fill="none" stroke="#14b8a6" stroke-width="1.0" opacity="0.34"/>
            </g>
            <rect x="158" y="942" width="68" height="10" rx="2" fill="#111d30" stroke="#f4c465" stroke-width="0.9"/>
            <rect x="854" y="942" width="68" height="10" rx="2" fill="#111d30" stroke="#f4c465" stroke-width="0.9"/>

            <!-- Iconic ribbed golden dome & clerestory drum -->
            {build_ribbed_dome_svg(540, 732, radius_x=138, dome_h=160, drum_h=56, fill="#241a08", rim_color="#ffe5a3", ribs=11, arcade_arches=7, fin_h=46)}
            <path d="M472 608 Q540 538 608 608" fill="none" stroke="#fffbeb" stroke-width="1.6" opacity="0.36"/>

            <!-- Octagonal shrine base: 3D side facets + cobalt/gold tile frieze + merlons + recessed blind arches -->
            <ellipse cx="540" cy="954" rx="268" ry="18" fill="url(#sh-shadow-ao)" opacity="0.82"/>
            {merlons}
            <!-- Angled recessed octagonal left/right facets -->
            <polygon points="296,742 372,732 372,950 296,950" fill="#091222" stroke="#f4c465" stroke-width="1.5"/>
            <polygon points="784,742 708,732 708,950 784,950" fill="#091222" stroke="#f4c465" stroke-width="1.5"/>
            <!-- Main central facade marble & cobalt/gold glazed tile band -->
            <rect x="372" y="732" width="336" height="218" fill="url(#sh-b42-marble-main)" stroke="#f4c465" stroke-width="2.0"/>
            <rect x="296" y="732" width="488" height="42" fill="url(#sh-b42-tile-frieze)" stroke="#ffe5a3" stroke-width="1.6"/>
            {tile_diamonds}
            <line x1="296" y1="774" x2="784" y2="774" stroke="#f4c465" stroke-width="1.8" opacity="0.90"/>
            <!-- Recessed blind arches framing octagonal facade & central sanctuary entrance -->
            <path d="M312 950 L312 820 Q336 792 360 820 L360 950 M388 950 L388 818 Q412 786 436 818 L436 950 M464 950 L464 818 Q488 786 512 818 L512 950 M568 950 L568 818 Q592 786 616 818 L616 950 M644 950 L644 818 Q668 786 692 818 L692 950 M720 950 L720 820 Q744 792 768 820 L768 950"
                  fill="#070e1c" stroke="#f4c465" stroke-width="1.5" opacity="0.90"/>
            {lancets}
            <!-- Central doorway portal glowing softly warm amber from within -->
            <path d="M518 950 L518 824 Q540 792 562 824 L562 950 Z" fill="#1d1810" stroke="#ffe5a3" stroke-width="2.0"/>
            <path d="M524 950 L524 830 Q540 806 556 830 L556 950 Z" fill="url(#sh-gold-aura)" opacity="0.48"/>
            <rect x="296" y="868" width="488" height="82" fill="none" stroke="#5eead4" stroke-width="1.0" opacity="0.28"/>

            <!-- Grounded brass sanctuary lanterns suspended cleanly from mawaazeen iron brackets -->
            {_hanging_lantern_svg("sh-b42-lan-l", 286, 812, 46, 0.78)}
            {_hanging_lantern_svg("sh-b42-lan-r", 794, 812, 46, 0.78)}

            <!-- Full-bleed limestone courtyard terrace with perspective paving & golden door reflection -->
            <rect x="0" y="950" width="1080" height="144" fill="url(#sh-b42-terrace)"/>
            <line x1="0" y1="950" x2="1080" y2="950" stroke="#f4c465" stroke-width="1.8" opacity="0.58"/>
            <line x1="0" y1="964" x2="1080" y2="964" stroke="#5eead4" stroke-width="0.9" opacity="0.22"/>
            {paving_lines}
            <polygon id="sh-b42-floor-spill" points="484,950 596,950 698,1094 382,1094" fill="url(#sh-reflection-fade)" opacity="0.46"/>

            {motes_svg}

            <!-- Grounded ambient occlusion contact shadow flush beneath kneeling worshiper -->
            <ellipse cx="540" cy="{gy - 8:.1f}" rx="56" ry="12" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b42", 540, gy - 12, pose="kneeling", show_arms=True, scale=1.38, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b42-halo", {{ scale: 0.92, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: 0.82, transformOrigin: "50% 50%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b42-ray", {{ opacity: 0.24 }}, {{ opacity: 0.48, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b42-floor-spill", {{ opacity: 0.30 }}, {{ opacity: 0.58, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b42-cyp-l", {{ skewX: -2.2, transformOrigin: "50% 100%" }}, {{ skewX: 2.2, transformOrigin: "50% 100%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b42-cyp-r", {{ skewX: -2.2, transformOrigin: "50% 100%" }}, {{ skewX: 2.2, transformOrigin: "50% 100%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.14:.2f});',
        build_pendulum_lantern_tweens("sh-b42-lan-l", t0, dur, amplitude=2.8),
        build_pendulum_lantern_tweens("sh-b42-lan-r", t0, dur, amplitude=-2.8, phase_offset=0.14),
        build_kneeling_devotion_tweens("sh-b42", t0, dur, sway="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_43_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 43 (well_zamzam): Coursed stone Zamzam pavilion, spoked brass pulley, banded bucket & ripples."""
    gy = STAGE_GROUND_Y
    motes_svg, motes_tw = build_floating_motes(
        "sh-b43", t0, dur, seed=4343, count=14, x_min=420, x_max=680, y_min=720, y_max=960, palette=("#ccfbf1", "#99f6e4")
    )
    r_step, r_reps = capped_cycle(dur, 1.90)
    markup = f"""
          <!-- Beat 43: Well of Zamzam — sanctuary stone arcade backdrop, coursed stone well pavilion & bubbling pool -->
          <g id="sh-beat-43" opacity="0">
            <ellipse cx="540" cy="830" rx="380" ry="205" fill="url(#sh-dome-glow)" opacity="0.56"/>
            {build_arcade_courtyard_svg(gy=gy, arch_count=5, rim_color="#f4c465", teal="#99f6e4", fill="#081221", top_y=760, floor_y=gy, marble_floor=False)}
            <path d="M0 1094 L0 945 Q260 910 540 935 T1080 925 L1080 1094 Z" fill="#091220" opacity="0.94"/>
            {build_stone_well_pavilion_svg(560, gy - 4, prefix="sh-b43", rim_color="#f4c465", water_color="#99f6e4", ripple_count=4)}
            {motes_svg}
{build_articulated_figure("sh-b43", 325, gy - 4, pose="standing", show_arms=True, scale=1.45, rim_color="#99f6e4")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b43-bucket", {{ y: 12 }}, {{ y: -12, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_ripple_rings_tweens("sh-b43", t0, dur, count=4, ideal_step=1.90, max_scale=1.70),
        build_standing_gesture_tweens("sh-b43", t0, dur, gesture="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_44_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 44 (night_ascension): Seven concentric celestial portals, layered astrolabe zenith, feathered volumetric rays & cloud strata."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.35)
    c_step, c_reps = capped_cycle(dur, 3.60)
    r_step, r_reps = capped_cycle(dur, 2.65)
    tw_step, tw_reps = capped_cycle(dur, 1.85)
    zen_x, zen_y = 540, 326

    motes_svg, motes_tw = build_floating_motes(
        "sh-b44",
        t0,
        dur,
        seed=4444,
        count=20,
        x_min=190,
        x_max=890,
        y_min=150,
        y_max=890,
        palette=("#fffbeb", "#ffe5a3", "#99f6e4"),
        rise=56.0,
    )

    # Deterministic 4-point hero stars & subtle flanking constellations (single key light centered at zenith)
    rng_sky = random.Random(4408)
    bg_stars_svg = "".join(
        f'<circle cx="{rng_sky.randint(36, 1044)}" cy="{rng_sky.randint(38, 760)}" '
        f'r="{round(rng_sky.uniform(0.9, 2.1), 1)}" '
        f'fill="{"#fffbeb" if i % 3 != 0 else "#99f6e4"}" '
        f'opacity="{round(rng_sky.uniform(0.24, 0.72), 2)}"/>'
        for i in range(44)
    )

    def _spark_path(cx: float, cy: float, r: float) -> str:
        t = r * 0.22
        return (
            f"M{cx:.1f} {cy - r:.1f} Q{cx + t:.1f} {cy - t:.1f} {cx + r:.1f} {cy:.1f} "
            f"Q{cx + t:.1f} {cy + t:.1f} {cx:.1f} {cy + r:.1f} "
            f"Q{cx - t:.1f} {cy + t:.1f} {cx - r:.1f} {cy:.1f} "
            f"Q{cx - t:.1f} {cy - t:.1f} {cx:.1f} {cy - r:.1f} Z"
        )

    const_left = [(118, 224), (174, 178), (242, 198), (206, 276), (146, 312)]
    const_right = [(962, 218), (904, 174), (838, 196), (874, 274), (936, 308)]
    const_lines = []
    const_sparks = []
    for grp_idx, pts in enumerate((const_left, const_right)):
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3)):
            x1, y1 = pts[a]
            x2, y2 = pts[b]
            const_lines.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="#99f6e4" stroke-width="0.9" stroke-dasharray="4 5" opacity="0.28"/>'
            )
        for pt_idx, (sx, sy) in enumerate(pts):
            sr = 6.2 if pt_idx in (1, 3) else 4.2
            s_fill = "#fffbeb" if pt_idx % 2 == 0 else "#ccfbf1"
            const_sparks.append(
                f'<path id="sh-b44-star-{grp_idx * 5 + pt_idx}" d="{_spark_path(sx, sy, sr)}" '
                f'fill="{s_fill}" opacity="0.82"/>'
            )

    # Seven concentric celestial arches sweeping above zenith portal & grounding behind terrace parapet
    arch_base_y = 956
    arches_svg_parts: list[str] = []
    for i in range(7):
        rx = 504 - i * 44
        ry = 796 - i * 68
        x_l = 540 - rx
        x_r = 540 + rx
        is_gold = (i % 2 == 0)
        main_col = "#ffe5a3" if is_gold else "#5eead4"
        halo_col = "#f4c465" if is_gold else "#2dd4bf"
        sw_main = 2.1 if i in (0, 3, 6) else 1.4
        base_op = 0.34 + i * 0.08
        apex_y = arch_base_y - ry

        # Jewel constellation nodes symmetrically placed along each arc (polar angle 20°..160°)
        nodes = ""
        if i in (0, 2, 4, 6):
            for deg in (28, 56, 90, 124, 152):
                rad = math.radians(deg)
                nx = 540.0 + math.cos(rad) * rx
                ny = arch_base_y - math.sin(rad) * ry
                nr = 3.0 if deg == 90 else 2.0
                nodes += (
                    f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="{nr + 2.6:.1f}" fill="{halo_col}" opacity="0.22"/>'
                    f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="{nr:.1f}" fill="#fffbeb" opacity="0.88"/>'
                )

        # Subtle dashed inner engraved orbital track on alternating vaults
        inner_dash = ""
        if i in (1, 3, 5):
            irx = rx - 10
            iry = ry - 10
            inner_dash = (
                f'<path d="M{540 - irx} {arch_base_y} A{irx} {iry} 0 0 1 {540 + irx} {arch_base_y}" '
                f'fill="none" stroke="{main_col}" stroke-width="0.9" stroke-dasharray="5 9" opacity="0.38"/>'
            )

        apex_star = ""
        if i in (0, 2, 4, 6):
            apex_star = f'<path d="{_spark_path(540, apex_y, 7.8 if i == 0 else 5.6)}" fill="#fffbeb" opacity="0.92"/>'

        arches_svg_parts.append(
            f'<g id="sh-b44-arch-{i}" opacity="{base_op:.2f}">'
            f'<path d="M{x_l} {arch_base_y} A{rx} {ry} 0 0 1 {x_r} {arch_base_y}" '
            f'fill="none" stroke="{halo_col}" stroke-width="{sw_main + 4.8:.1f}" opacity="0.16"/>'
            f'<path d="M{x_l} {arch_base_y} A{rx} {ry} 0 0 1 {x_r} {arch_base_y}" '
            f'fill="none" stroke="{main_col}" stroke-width="{sw_main:.1f}" opacity="0.90"/>'
            f'{inner_dash}{nodes}{apex_star}</g>'
        )

    # Outer cardinal nodes on rotating ring (r=214)
    outer_nodes = "".join(
        f'<circle cx="{math.cos(math.radians(a)) * 214:.1f}" cy="{math.sin(math.radians(a)) * 214:.1f}" '
        f'r="{3.6 if a % 90 == 0 else 2.2}" fill="{"#fffbeb" if a % 90 == 0 else "#99f6e4"}" opacity="0.88"/>'
        for a in range(0, 360, 30)
    )

    # Octagram geometric lattice vertices (r=112) inside inner astrolabe dial
    oct_r = 112.0
    oct_s = round(oct_r * math.cos(math.radians(45)), 1)

    # Perspective radial marble inlay lines fanning from center beneath the ascending shaft
    terrace_inlays = "".join(
        f'<line x1="{540 + dx_top}" y1="956" x2="{540 + dx_bot}" y2="1094" '
        f'stroke="{col}" stroke-width="1.0" opacity="{op:.2f}"/>'
        for dx_top, dx_bot, col, op in (
            (-420, -640, "#5eead4", 0.16),
            (-300, -470, "#5eead4", 0.20),
            (-190, -310, "#f4c465", 0.24),
            (-92, -162, "#ffe5a3", 0.30),
            (0, 0, "#fff3c4", 0.28),
            (92, 162, "#ffe5a3", 0.30),
            (190, 310, "#f4c465", 0.24),
            (300, 470, "#5eead4", 0.20),
            (420, 640, "#5eead4", 0.16),
        )
    )

    markup = f"""
          <!-- Beat 44: Night Journey & Seven Heavens (Al-Miraj) — 7 layered celestial portals, astrolabe zenith, feathered light shafts & cloud strata -->
          <g id="sh-beat-44" opacity="0">
            <defs>
              <radialGradient id="sh-b44-sky-wash" cx="50%" cy="30%" r="62%">
                <stop offset="0%" stop-color="#1d3557" stop-opacity="0.72"/>
                <stop offset="44%" stop-color="#0f233f" stop-opacity="0.52"/>
                <stop offset="100%" stop-color="#050a18" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="sh-b44-cloud-far" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#1d3354" stop-opacity="0.82"/>
                <stop offset="48%" stop-color="#0d192e" stop-opacity="0.90"/>
                <stop offset="100%" stop-color="#050a16" stop-opacity="0.96"/>
              </linearGradient>
              <linearGradient id="sh-b44-cloud-near" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#13233d" stop-opacity="0.92"/>
                <stop offset="42%" stop-color="#0a1324" stop-opacity="0.96"/>
                <stop offset="100%" stop-color="#040812" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b44-horizon-mist" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#99f6e4" stop-opacity="0"/>
                <stop offset="56%" stop-color="#1b3a4b" stop-opacity="0.34"/>
                <stop offset="100%" stop-color="#ffe5a3" stop-opacity="0.18"/>
              </linearGradient>
              <linearGradient id="sh-b44-terrace-grad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#121e33" stop-opacity="1"/>
                <stop offset="32%" stop-color="#0a1222" stop-opacity="1"/>
                <stop offset="100%" stop-color="#04070f" stop-opacity="1"/>
              </linearGradient>
              <radialGradient id="sh-b44-light-pool" cx="50%" cy="22%" r="58%">
                <stop offset="0%" stop-color="#fff3c4" stop-opacity="0.54"/>
                <stop offset="42%" stop-color="#f4c465" stop-opacity="0.24"/>
                <stop offset="100%" stop-color="#0a1222" stop-opacity="0"/>
              </radialGradient>
            </defs>

            <!-- Deep indigo zenith sky wash & flanking starfield constellations -->
            <rect x="0" y="0" width="1080" height="960" fill="url(#sh-b44-sky-wash)"/>
            {bg_stars_svg}
            {"".join(const_lines)}
            {"".join(const_sparks)}

            <!-- Luminous ascending focal portal aura (cool outer corona + warm golden core) -->
            <ellipse cx="{zen_x}" cy="{zen_y + 12}" rx="410" ry="310" fill="url(#sh-dome-glow)" opacity="0.34"/>
            <circle id="sh-b44-zenith" cx="{zen_x}" cy="{zen_y}" r="275" fill="url(#sh-gold-aura)" opacity="0.74"/>
            <circle id="sh-b44-core" cx="{zen_x}" cy="{zen_y}" r="118" fill="url(#sh-gold-aura)" opacity="0.88"/>

            <!-- Feathered volumetric light shafts (all starting cleanly at y=0, zero blur filters) -->
            <polygon points="300,0 780,0 950,964 130,964" fill="url(#sh-ray-soft-teal)" opacity="0.26"/>
            <polygon points="180,0 380,0 540,780 60,720" fill="url(#sh-ray-soft-teal)" opacity="0.10"/>
            <polygon points="700,0 900,0 1020,720 540,780" fill="url(#sh-ray-soft-teal)" opacity="0.10"/>
            <polygon id="sh-b44-ray-gold" points="402,0 678,0 780,986 300,986" fill="url(#sh-ray-soft-gold)" opacity="0.48"/>
            <polygon id="sh-b44-ray-core" points="484,0 596,0 648,986 432,986" fill="url(#sh-ray-soft-gold)" opacity="0.40"/>

            <!-- Seven concentric celestial portals -->
            {"".join(arches_svg_parts)}

            <!-- 3-tier rotating celestial astrolabe zenith dial (static wrapper protects GSAP pivot) -->
            <g transform="translate({zen_x}, {zen_y})">
              <g id="sh-b44-dial-outer">
                <circle cx="0" cy="0" r="214" fill="none" stroke="#5eead4" stroke-width="1.3" opacity="0.34"/>
                <circle cx="0" cy="0" r="198" fill="none" stroke="#99f6e4" stroke-width="0.9" stroke-dasharray="4 10" opacity="0.42"/>
                {build_astrolabe_ticks_svg(0, 0, 214, step_deg=15, color="#5eead4", opacity=0.40)}
                {outer_nodes}
              </g>
              <g id="sh-b44-dial">
                <circle cx="0" cy="0" r="154" fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.48"/>
                <circle cx="0" cy="0" r="134" fill="none" stroke="#f4c465" stroke-width="0.9" opacity="0.36"/>
                <circle cx="0" cy="0" r="{oct_s:.1f}" fill="none" stroke="#fff3c4" stroke-width="0.9" stroke-dasharray="6 6" opacity="0.34"/>
                {build_astrolabe_ticks_svg(0, 0, 154, step_deg=10, color="#ffe5a3", opacity=0.56)}
                <polygon points="0,-{oct_r:.0f} {oct_r:.0f},0 0,{oct_r:.0f} -{oct_r:.0f},0" fill="none" stroke="#ffe5a3" stroke-width="1.15" opacity="0.42"/>
                <polygon points="{oct_s:.1f},-{oct_s:.1f} {oct_s:.1f},{oct_s:.1f} -{oct_s:.1f},{oct_s:.1f} -{oct_s:.1f},-{oct_s:.1f}" fill="none" stroke="#99f6e4" stroke-width="1.05" opacity="0.38"/>
              </g>
              <!-- Crisp radiant ascending focal star core -->
              <circle cx="0" cy="0" r="24" fill="#fffbeb" opacity="0.22"/>
              <path d="{_spark_path(0, 0, 38)}" fill="#fffbeb" opacity="0.90"/>
              <line x1="0" y1="-84" x2="0" y2="84" stroke="#fff3c4" stroke-width="1.2" opacity="0.54"/>
              <line x1="-84" y1="0" x2="84" y2="0" stroke="#fff3c4" stroke-width="1.2" opacity="0.54"/>
            </g>

            <!-- Soft atmospheric horizon mist dissolving lower heavens into distant night clouds -->
            <rect x="0" y="710" width="1080" height="252" fill="url(#sh-b44-horizon-mist)"/>

            <!-- Far night cloud strata with warm zenith-facing inner rim & cool outer crest -->
            <g id="sh-b44-cloud-far-l">
              <path d="M-90 956 L-90 742 Q-18 708 58 726 Q116 690 194 720 Q268 696 332 746 Q392 744 432 790 Q466 832 456 956 Z"
                    fill="url(#sh-b44-cloud-far)"/>
              <path d="M-40 730 Q58 712 116 698 Q194 716 268 708 Q332 746 392 752 Q432 786 452 830"
                    fill="none" stroke="#5eead4" stroke-width="1.4" opacity="0.28"/>
              <path d="M268 708 Q332 746 392 752 Q432 786 452 830"
                    fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.44"/>
            </g>
            <g id="sh-b44-cloud-far-r">
              <path d="M1170 956 L1170 736 Q1098 702 1022 722 Q964 686 886 716 Q812 694 748 744 Q688 742 648 788 Q614 832 624 956 Z"
                    fill="url(#sh-b44-cloud-far)"/>
              <path d="M1120 726 Q1022 708 964 694 Q886 712 812 704 Q748 744 688 750 Q648 784 628 828"
                    fill="none" stroke="#5eead4" stroke-width="1.4" opacity="0.28"/>
              <path d="M812 704 Q748 744 688 750 Q648 784 628 828"
                    fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.44"/>
            </g>

            <!-- Symmetrical distant low sanctuary mountain ridge centered under overhead zenith light -->
            <path d="M0 956 L0 882 Q130 854 275 886 Q390 856 540 872 Q690 856 805 886 Q950 854 1080 882 L1080 956 Z"
                  fill="#070e1c" opacity="0.90"/>
            <path d="M275 886 Q390 856 540 872 Q690 856 805 886"
                  fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.34"/>
            <path d="M0 882 Q130 854 275 886 M805 886 Q950 854 1080 882"
                  fill="none" stroke="#5eead4" stroke-width="1.0" opacity="0.22"/>

            <!-- Near billowing night cloud strata framing flanks with crisp warm rim-lights facing shaft -->
            <g id="sh-b44-cloud-near-l">
              <path d="M-80 958 L-80 828 Q16 798 94 824 Q170 792 252 830 Q320 828 368 874 Q404 912 396 958 Z"
                    fill="url(#sh-b44-cloud-near)"/>
              <path d="M16 812 Q94 818 170 798 Q252 828 320 832 Q368 872 392 918"
                    fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.38"/>
            </g>
            <g id="sh-b44-cloud-near-r">
              <path d="M1160 958 L1160 824 Q1064 796 986 822 Q910 790 828 828 Q760 826 712 872 Q676 910 684 958 Z"
                    fill="url(#sh-b44-cloud-near)"/>
              <path d="M1064 810 Q986 816 910 796 Q828 826 760 830 Q712 870 688 916"
                    fill="none" stroke="#ffe5a3" stroke-width="1.6" opacity="0.38"/>
            </g>

            {motes_svg}

            <!-- Full-bleed curved celestial observation terrace grounded seamlessly to y=1094 -->
            <path d="M0 1094 L0 958 Q540 944 1080 958 L1080 1094 Z" fill="url(#sh-b44-terrace-grad)"/>
            <!-- Low beveled stone parapet rim illuminated warmest beneath central zenith shaft -->
            <path d="M0 958 Q540 944 1080 958" fill="none" stroke="#5eead4" stroke-width="1.6" opacity="0.32"/>
            <path d="M235 952 Q540 944 845 952" fill="none" stroke="#ffe5a3" stroke-width="2.1" opacity="0.68"/>
            <path d="M0 970 Q540 958 1080 970" fill="none" stroke="#f4c465" stroke-width="1.0" opacity="0.28"/>
            <!-- Delicate flanking parapet stone bollards anchoring sanctuary horizon width -->
            <g>
              <ellipse cx="148" cy="962" rx="22" ry="5" fill="url(#sh-shadow-ao)" opacity="0.65"/>
              <path d="M134 960 L134 926 L148 914 L162 926 L162 960 Z" fill="#0d1729" stroke="#5eead4" stroke-width="1.2" opacity="0.86"/>
              <path d="M148 914 L162 926 L162 958" fill="none" stroke="#ffe5a3" stroke-width="1.4" opacity="0.68"/>
              <circle cx="148" cy="908" r="3.4" fill="#ffe5a3" opacity="0.72"/>
            </g>
            <g>
              <ellipse cx="932" cy="962" rx="22" ry="5" fill="url(#sh-shadow-ao)" opacity="0.65"/>
              <path d="M918 960 L918 926 L932 914 L946 926 L946 960 Z" fill="#0d1729" stroke="#5eead4" stroke-width="1.2" opacity="0.86"/>
              <path d="M932 914 L918 926 L918 958" fill="none" stroke="#ffe5a3" stroke-width="1.4" opacity="0.68"/>
              <circle cx="932" cy="908" r="3.4" fill="#ffe5a3" opacity="0.72"/>
            </g>

            <!-- Perspective inlaid marble terrace lines & soft golden zenith bounce reflection pool -->
            {terrace_inlays}
            <ellipse id="sh-b44-floor-glow" cx="540" cy="996" rx="255" ry="56" fill="url(#sh-b44-light-pool)" opacity="0.72"/>
            <polygon points="418,950 662,950 742,1094 338,1094" fill="url(#sh-reflection-fade)" opacity="0.34"/>

            <!-- Grounded ambient occlusion contact shadow flush beneath upward-gazing witness -->
            <ellipse cx="540" cy="{gy - 5:.1f}" rx="58" ry="12" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b44", 540, gy - 8, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    rot_dur = round(min(12.0, max(2.2, dur)), 2)
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b44-zenith", {{ scale: 0.92, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: 0.88, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-core", {{ scale: 0.88, opacity: 0.68, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.98, transformOrigin: "50% 50%", duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-ray-gold", {{ opacity: 0.34 }}, {{ opacity: 0.62, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-ray-core", {{ opacity: 0.28 }}, {{ opacity: 0.56, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.16:.2f});',
        f'      tl.fromTo("#sh-b44-floor-glow", {{ scaleX: 0.90, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scaleX: 1.12, opacity: 0.84, transformOrigin: "50% 50%", duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-dial", {{ rotation: -12, transformOrigin: shLocalOrigin("#sh-b44-dial", 0, 0) }}, {{ rotation: 18, transformOrigin: shLocalOrigin("#sh-b44-dial", 0, 0), duration: {rot_dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-dial-outer", {{ rotation: 10, transformOrigin: shLocalOrigin("#sh-b44-dial-outer", 0, 0) }}, {{ rotation: -14, transformOrigin: shLocalOrigin("#sh-b44-dial-outer", 0, 0), duration: {rot_dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-cloud-far-l", {{ x: -16 }}, {{ x: 18, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-cloud-far-r", {{ x: 16 }}, {{ x: -18, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b44-cloud-near-l", {{ x: -24 }}, {{ x: 22, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.12:.2f});',
        f'      tl.fromTo("#sh-b44-cloud-near-r", {{ x: 24 }}, {{ x: -22, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.12:.2f});',
        *[
            f'      tl.fromTo("#sh-b44-arch-{i}", {{ opacity: {0.26 + i * 0.04:.2f} }}, {{ opacity: {0.66 + (i % 2) * 0.22:.2f}, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.14:.2f});'
            for i in range(7)
        ],
        *[
            f'      tl.fromTo("#sh-b44-star-{i}", {{ scale: 0.72, opacity: 0.34, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.96, transformOrigin: "50% 50%", duration: {tw_step:.2f}, repeat: {tw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.22:.2f});'
            for i in (1, 3, 6, 8)
        ],
        build_standing_gesture_tweens("sh-b44", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_45_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 45 (cave_spiderweb): Sanctuary cave of Thawr framing starlit dunes, catenary dew-silk web, rock-perched doves & TWO sheltered companions."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.40)
    w_step, w_reps = capped_cycle(dur, 3.10)
    d_step, d_reps = capped_cycle(dur, 1.95)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b45",
        t0,
        dur,
        seed=4545,
        count=16,
        x_min=360,
        x_max=720,
        y_min=620,
        y_max=980,
        palette=("#fffbeb", "#ffe5a3", "#99f6e4"),
        rise=42.0,
    )

    # Authentic sagging catenary radial silk spiderweb anchored to jagged cave mouth walls
    web_cx, web_cy = 540.0, 578.0
    spoke_ends = [
        (332, 496), (402, 444), (484, 422), (540, 418), (602, 422), (682, 446),
        (748, 502), (766, 588), (746, 676), (674, 728), (540, 742), (404, 726),
        (334, 670), (316, 586),
    ]
    spokes_svg = "".join(
        f'<line x1="{web_cx:.1f}" y1="{web_cy:.1f}" x2="{ex}" y2="{ey}" '
        f'stroke="#e2e8f0" stroke-width="1.0" opacity="0.48"/>'
        for ex, ey in spoke_ends
    )
    n_sp = len(spoke_ends)
    ring_paths = []
    dew_drops = []
    for ring_idx, t in enumerate((0.20, 0.36, 0.52, 0.68, 0.84)):
        segs = []
        pts = [
            (web_cx + (ex - web_cx) * t, web_cy + (ey - web_cy) * t)
            for ex, ey in spoke_ends
        ]
        for j in range(n_sp):
            x1, y1 = pts[j]
            x2, y2 = pts[(j + 1) % n_sp]
            mx = (x1 + x2) * 0.5
            my = (y1 + y2) * 0.5
            # Pull control point slightly toward web center for natural concave silk tension
            cx = mx + (web_cx - mx) * 0.14
            cy = my + (web_cy - my) * 0.14
            if j == 0:
                segs.append(f"M{x1:.1f} {y1:.1f}")
            segs.append(f"Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}")
            if (ring_idx + j) % 5 == 0 and ring_idx in (1, 2, 3, 4):
                dew_drops.append(
                    f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{2.4 if ring_idx >= 3 else 1.8}" '
                    f'fill="#ccfbf1" opacity="0.90"/>'
                    f'<circle cx="{x1 - 0.6:.1f}" cy="{y1 - 0.6:.1f}" r="0.8" fill="#ffffff" opacity="0.95"/>'
                )
        sw = 1.25 if ring_idx < 2 else 0.95
        op = 0.66 - ring_idx * 0.08
        ring_paths.append(
            f'<path d="{" ".join(segs)} Z" fill="none" stroke="{"#f0fdfa" if ring_idx % 2 == 0 else "#cbd5e1"}" '
            f'stroke-width="{sw}" opacity="{op:.2f}"/>'
        )

    # Subtle scattered desert pebbles resting inside cave mouth threshold
    pebbles = "".join(
        f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="#141e30" stroke="#475569" stroke-width="0.8"/>'
        f'<ellipse cx="{px}" cy="{py + ry - 0.8:.1f}" rx="{rx * 1.1:.1f}" ry="{ry * 0.55:.1f}" fill="url(#sh-shadow-ao)" opacity="0.55"/>'
        for px, py, rx, ry in (
            (368, 976, 11, 4.2), (402, 1002, 8.5, 3.2), (682, 984, 12, 4.4),
            (726, 1012, 9.5, 3.6), (432, 956, 7.0, 2.8), (646, 958, 7.5, 3.0),
        )
    )

    markup = f"""
          <!-- Beat 45: Sanctuary Cave of Thawr (La Tahzan) — basalt cavern, starlit dune horizon, dew-silk web, perched doves & companions -->
          <g id="sh-beat-45" opacity="0">
            <defs>
              <linearGradient id="sh-b45-cave-rock" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#0b1322" stop-opacity="1"/>
                <stop offset="52%" stop-color="#070d19" stop-opacity="1"/>
                <stop offset="100%" stop-color="#03060d" stop-opacity="1"/>
              </linearGradient>
              <linearGradient id="sh-b45-cave-floor" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#151f32" stop-opacity="1"/>
                <stop offset="42%" stop-color="#0c1424" stop-opacity="1"/>
                <stop offset="100%" stop-color="#050811" stop-opacity="1"/>
              </linearGradient>
              <radialGradient id="sh-b45-sky-open" cx="50%" cy="46%" r="54%">
                <stop offset="0%" stop-color="#1e3a5f" stop-opacity="0.72"/>
                <stop offset="60%" stop-color="#0c1d36" stop-opacity="0.46"/>
                <stop offset="100%" stop-color="#060b16" stop-opacity="0"/>
              </radialGradient>
            </defs>

            <!-- Starlit night desert sky seen outside the cave mouth -->
            <rect x="250" y="390" width="580" height="580" fill="url(#sh-b45-sky-open)"/>
            <circle cx="446" cy="482" r="1.5" fill="#fffbeb" opacity="0.78"/>
            <circle cx="512" cy="462" r="1.2" fill="#99f6e4" opacity="0.66"/>
            <circle cx="654" cy="518" r="1.6" fill="#fffbeb" opacity="0.72"/>
            <circle cx="388" cy="560" r="1.2" fill="#cbd5e1" opacity="0.62"/>
            <!-- Delicate crescent moon glimpsed high through the cave arch -->
            <g transform="translate(612, 488)">
              <circle cx="0" cy="0" r="20" fill="#e2e8f0" opacity="0.90"/>
              <circle cx="7" cy="-5" r="17" fill="#102138"/>
            </g>

            <!-- Feathered cool moonlight shaft entering cave opening from y=0 -->
            <polygon id="sh-b45-moon-ray" points="430,0 710,0 680,960 365,960" fill="url(#sh-ray-soft-teal)" opacity="0.24"/>

            <!-- Distant moonlit desert dunes seen through the Thawr cavern mouth -->
            <path d="M260 950 L260 764 Q396 716 542 752 Q688 718 820 756 L820 950 Z" fill="#091324" opacity="0.92"/>
            <path d="M260 764 Q396 716 542 752 Q688 718 820 756" fill="none" stroke="#5eead4" stroke-width="1.2" opacity="0.30"/>
            <path d="M260 950 L260 822 Q430 792 560 826 Q710 788 820 824 L820 950 Z" fill="#0d182b" opacity="0.94"/>

            <!-- Warm inner sakinah sanctuary glow wrapping the sheltered companions -->
            <ellipse id="sh-b45-glow" cx="542" cy="884" rx="285" ry="185" fill="url(#sh-gold-aura)" opacity="0.66"/>

            <!-- Grounded sandy cavern floor inside entrance -->
            <path d="M210 1094 L210 936 Q380 918 540 928 Q700 916 870 938 L870 1094 Z" fill="url(#sh-b45-cave-floor)"/>
            <path d="M310 928 Q540 918 770 930" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.26"/>
            <ellipse cx="544" cy="996" rx="188" ry="42" fill="url(#sh-reflection-fade)" opacity="0.34"/>
            {pebbles}

            <!-- Detailed catenary dew-silk spiderweb anchored directly to cave walls -->
            <g transform="translate(0, 0)">
              <g id="sh-b45-web">
                {spokes_svg}
                {"".join(ring_paths)}
                {"".join(dew_drops)}
              </g>
            </g>

            <!-- Inner recessed basalt depth rim around cave opening -->
            <path d="M0 1094 L0 368 L210 412 L318 476 C378 398 706 398 766 476 L878 412 L1080 368 L1080 1094 L778 1094 C798 762 778 526 672 446 C598 398 482 398 408 446 C302 526 282 762 302 1094 Z"
                  fill="#0b1526" opacity="0.90"/>

            <!-- Stratified jagged outer cave wall framing left, overhang & right -->
            <path d="M0 1094 L0 342 L198 384 L302 458 L352 444 L416 420 L540 412 L664 420 L734 446 L786 462 L890 384 L1080 342 L1080 1094 L792 1094 L778 898 L754 762 L768 622 L746 498 L680 444 L540 426 L402 444 L334 498 L314 622 L328 762 L304 898 L288 1094 Z"
                  fill="url(#sh-b45-cave-rock)" stroke="#334155" stroke-width="1.8"/>
            <!-- Cool moonlight rim along upper jagged cave mouth overhang -->
            <path d="M334 498 L402 444 L540 426 L680 444 L746 498" fill="none" stroke="#99f6e4" stroke-width="2.0" opacity="0.54"/>
            <!-- Subtle warm bounce rim along lower inner walls facing sheltered companions -->
            <path d="M314 786 L304 898 L294 988 M768 786 L778 898 L788 988" fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.34"/>
            <!-- Angular limestone strata crack lines -->
            <path d="M26 520 L196 558 L158 724 M84 824 L232 802 M1052 512 L882 554 L924 726 M996 818 L850 798"
                  fill="none" stroke="#1e293b" stroke-width="2.0" opacity="0.72"/>

            <!-- Rock shelf ledge + twig nest cradling two peaceful doves (zero floating!) -->
            <g>
              <path d="M264 908 L382 908 L374 934 L256 934 Z" fill="#0d1729" stroke="#475569" stroke-width="1.1"/>
              <path d="M264 908 L382 908" stroke="#ffe5a3" stroke-width="1.4" opacity="0.46"/>
              <path d="M278 908 Q322 920 368 908" fill="none" stroke="#92400e" stroke-width="2.4" opacity="0.78"/>
              <path d="M284 906 Q322 914 362 906" fill="none" stroke="#d4a24a" stroke-width="1.2" opacity="0.56"/>
              <g id="sh-b45-doves">
                <!-- Left dove perched flush inside twig nest -->
                <ellipse cx="304" cy="898" rx="19" ry="9.5" fill="#fffbeb" opacity="0.94"/>
                <path d="M288 896 Q302 872 322 886 Q312 900 288 900 Z" fill="#fef3c7" stroke="#f4c465" stroke-width="0.7" opacity="0.96"/>
                <circle cx="319" cy="884" r="5.5" fill="#fffbeb"/>
                <path d="M324 884 L331 886 L324 888 Z" fill="#f59e0b"/>
                <circle cx="320" cy="883" r="0.9" fill="#1e293b"/>
                <!-- Right dove nestled beside partner -->
                <ellipse cx="348" cy="901" rx="17" ry="8.5" fill="#fef3c7" opacity="0.92"/>
                <path d="M336 899 Q346 878 364 890 Q356 903 336 903 Z" fill="#fffbeb" stroke="#fde68a" stroke-width="0.7" opacity="0.94"/>
                <circle cx="337" cy="888" r="4.8" fill="#fef3c7"/>
                <path d="M333 888 L327 890 L333 892 Z" fill="#f59e0b"/>
                <circle cx="336" cy="887" r="0.8" fill="#1e293b"/>
              </g>
            </g>

            {motes_svg}

            <!-- Grounded ambient occlusion contact shadows beneath both sheltered companions -->
            <ellipse cx="488" cy="{gy - 5:.1f}" rx="48" ry="10" fill="url(#sh-shadow-ao)" opacity="0.86"/>
            <ellipse cx="600" cy="{gy - 5:.1f}" rx="46" ry="10" fill="url(#sh-shadow-ao)" opacity="0.86"/>
{build_articulated_figure("sh-b45a", 488, gy - 8, pose="kneeling", show_arms=True, scale=1.34, rim_color="#ffe5a3", facing="right")}
{build_articulated_figure("sh-b45b", 600, gy - 8, pose="kneeling", show_arms=True, scale=1.30, rim_color="#99f6e4", facing="left")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b45-glow", {{ scale: 0.90, opacity: 0.48, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.80, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b45-moon-ray", {{ opacity: 0.16 }}, {{ opacity: 0.34, duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b45-web", {{ opacity: 0.56, scale: 0.985, rotation: -0.9, transformOrigin: "50% 50%" }}, {{ opacity: 0.94, scale: 1.015, rotation: 0.9, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b45-doves", {{ y: 0 }}, {{ y: -2.2, duration: {d_step:.2f}, repeat: {d_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_kneeling_devotion_tweens("sh-b45a", t0, dur, sway="dua", facing="right"),
        build_kneeling_devotion_tweens("sh-b45b", t0 + 0.12, max(0.35, dur - 0.12), sway="dua", facing="left"),
        motes_tw,
    ])
    return markup, tweens
