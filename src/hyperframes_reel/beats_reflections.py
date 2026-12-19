"""Seven richly detailed, physics-driven Heart, Sunnah & Creation Reflections scenes (Beats 46-52).

- Beat 46 (desert_blossom): Revived desert valley with swaying stems & blooming multi-petal flowers, pollen motes & kneeling witness
- Beat 47 (pomegranate_orchard): Layered palm & pomegranate canopies, bobbing crowned pomegranates, stream & biomechanical lantern walker
- Beat 48 (snow_peaks_silence): Faceted moonlit alpine glaciers, wind-driven snow crystals across depth planes & contemplative figure
- Beat 49 (compass_qiblah): Counter-rotating concentric brass astrolabe rings + damped magnetic Qiblah needle settling smoothly & seeker
- Beat 50 (dawn_fisherman): Mirror-still Fajr bay with coupled pitching skiff, rippling wake, dawn gulls & grateful witness
- Beat 51 (candle_darkness): Carved pedestal brass lamp with dual-zone flickering teardrop flame, concentric halos & contemplative devotee
- Beat 52 (eternal_horizon): Receding perspective sanctuary colonnade framing radiant dawn light & full-stride lantern walker
"""

from __future__ import annotations

import math
import random

from src.hyperframes_reel.beats_early import STAGE_GROUND_Y
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.physics import (
    build_astrolabe_ticks_svg,
    build_floating_motes,
    build_islamic_arch_svg,
    build_kneeling_devotion_tweens,
    build_ripple_rings_tweens,
    build_shadow_pulse_tweens,
    build_standing_gesture_tweens,
    build_vessel_buoyancy_tweens,
    build_walking_kinematics_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_flapping_birds_svg_and_tweens,
    build_layered_dhow_svg,
    build_sculpted_tree_svg,
)


def build_beat_46_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 46 (desert_blossom): Cracked desert earth reviving with dew-kissed multi-petal blossoms, golden bounce & dawn rays."""
    gy = STAGE_GROUND_Y
    safe_dur = max(0.8, float(dur))
    ray_step, ray_reps = capped_cycle(safe_dur, 2.75)
    dew_step, dew_reps = capped_cycle(safe_dur, 1.95)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b46", t0, safe_dur, seed=4646, count=18, x_min=140, x_max=960, y_min=520, y_max=gy - 40, palette=("#fffbeb", "#ffe5a3", "#99f6e4"), rise=42.0
    )

    # Helper to render a sculpted layered multi-petal blossom (local origin at stem base (0, 0))
    def _blossom_group(idx: int, bx: float, by: float, stem_h: float, scale: float, variant: str, lean: float, has_dew: bool = False) -> str:
        back_fill = "url(#sh-b46-petal-gold-back)" if variant == "gold" else "url(#sh-b46-petal-teal-back)"
        front_fill = "url(#sh-b46-petal-gold)" if variant == "gold" else "url(#sh-b46-petal-teal)"
        rim_col = "#fffbeb" if variant == "gold" else "#ccfbf1"
        core_col = "#fbbf24" if variant == "gold" else "#fde68a"
        tip_y = -stem_h
        # Five back petals + five staggered inner front petals for organic botanical depth
        back_petals = []
        front_petals = []
        for p in range(5):
            ang = -90 + p * 72
            back_petals.append(
                f'<path d="M0 0 C-7 -10 -8 -24 0 -30 C8 -24 7 -10 0 0 Z" '
                f'transform="rotate({ang})" fill="{back_fill}" stroke="{rim_col}" stroke-width="0.45" stroke-opacity="0.42"/>'
            )
        for p in range(5):
            ang = -54 + p * 72
            front_petals.append(
                f'<path d="M0 0 C-5.5 -8 -6.2 -19 0 -23.5 C6.2 -19 5.5 -8 0 0 Z" '
                f'transform="rotate({ang})" fill="{front_fill}" stroke="{rim_col}" stroke-width="0.5" stroke-opacity="0.65"/>'
            )
        dew_svg = ""
        if has_dew:
            dew_svg = (
                f'<g id="sh-b46-dew-{idx}">'
                f'<ellipse cx="14" cy="{tip_y + 11:.1f}" rx="3.4" ry="2.2" fill="url(#sh-b46-dew)" stroke="#ccfbf1" stroke-width="0.4"/>'
                f'<circle cx="15.0" cy="{tip_y + 10.2:.1f}" r="0.9" fill="#ffffff"/>'
                f'<ellipse cx="-11" cy="{tip_y + 20:.1f}" rx="2.4" ry="1.6" fill="url(#sh-b46-dew)" stroke="#ccfbf1" stroke-width="0.35"/>'
                f'<circle cx="-10.3" cy="{tip_y + 19.4:.1f}" r="0.65" fill="#ffffff"/>'
                f"</g>"
            )
        leaf_col = "#0f3d33"
        leaf_rim = "#34d399"
        return (
            f'<ellipse cx="{bx - 8 * scale:.1f}" cy="{by + 2:.1f}" rx="{20 * scale:.1f}" ry="{4.5 * scale:.1f}" fill="url(#sh-shadow-ao)" opacity="0.68"/>'
            f'<g transform="translate({bx:.1f}, {by:.1f}) scale({scale:.2f})">'
            f'<g id="sh-b46-flw-{idx}">'
            # Basal lance leaves grounded at (0, 0), right-facing sunlit rim
            f'<path d="M-2 0 Q-20 -8 -28 -22 Q-14 -14 0 -4 Z" fill="{leaf_col}" stroke="#10b981" stroke-width="0.7" opacity="0.92"/>'
            f'<path d="M2 0 Q20 -9 30 -24 Q16 -14 0 -4 Z" fill="#134e40" stroke="{leaf_rim}" stroke-width="0.85" opacity="0.95"/>'
            # Curved botanical stem with fine sunlit right-edge highlight
            f'<path d="M0 0 Q{lean * 0.55:.1f} {-stem_h * 0.52:.1f} {lean:.1f} {tip_y:.1f}" fill="none" stroke="#0d7a5f" stroke-width="3.0" stroke-linecap="round"/>'
            f'<path d="M1.1 0 Q{lean * 0.55 + 1.1:.1f} {-stem_h * 0.52:.1f} {lean + 0.9:.1f} {tip_y:.1f}" fill="none" stroke="#6ee7b7" stroke-width="1.0" stroke-linecap="round" opacity="0.68"/>'
            # Layered flower head translated statically to stem tip
            f'<g transform="translate({lean:.1f}, {tip_y:.1f})">'
            f'{"".join(back_petals)}'
            f'{"".join(front_petals)}'
            # Delicate stamen dots + luminous golden center disc
            f'<circle cx="0" cy="0" r="6.8" fill="#78350f" opacity="0.68"/>'
            f'<circle cx="0" cy="0" r="5.0" fill="{core_col}" stroke="#fffbeb" stroke-width="0.7"/>'
            f'<circle cx="1.6" cy="-1.4" r="2.2" fill="#fffbeb" opacity="0.92"/>'
            f"</g>"
            f"{dew_svg}"
            f"</g></g>"
        )

    # Frame the kneeling witness at x=540 without obscuring face/hands; two hero dew-kissed blossoms flank mid-foreground
    blossom_specs = [
        (82, 1020, 62, 0.72, "teal", -5, False),
        (164, 996, 76, 0.86, "gold", 6, False),
        (248, 1032, 68, 0.80, "teal", -4, False),
        (338, 1004, 88, 1.14, "gold", 8, True),    # Hero left-mid dew blossom
        (414, 1044, 58, 0.76, "teal", -6, False),
        (666, 1046, 56, 0.74, "gold", 5, False),
        (734, 998, 92, 1.20, "gold", -7, True),    # Hero right-mid dew blossom (catches strongest dawn light)
        (818, 1030, 74, 0.88, "teal", 6, False),
        (896, 992, 82, 0.94, "gold", -5, True),
        (978, 1026, 66, 0.78, "teal", 4, False),
        (1038, 1048, 52, 0.66, "gold", -4, False),
    ]
    blooms_svg: list[str] = []
    blooms_tw: list[str] = []
    for i, (bx, by, sh, sc, var, lean, has_dew) in enumerate(blossom_specs):
        blooms_svg.append(_blossom_group(i, bx, by, sh, sc, var, lean, has_dew=has_dew))
        b_step, b_reps = capped_cycle(safe_dur, 1.95 + (i % 4) * 0.28)
        sway_a = -3.8 - (i % 3) * 0.8
        sway_b = 4.6 + (i % 2) * 1.1
        blooms_tw.append(
            f'      tl.fromTo("#sh-b46-flw-{i}", {{ rotation: {sway_a:.1f}, opacity: 0.88, transformOrigin: shLocalOrigin("#sh-b46-flw-{i}", 0, 0) }}, '
            f'{{ rotation: {sway_b:.1f}, opacity: 1.0, transformOrigin: shLocalOrigin("#sh-b46-flw-{i}", 0, 0), duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.14:.2f});'
        )
        if has_dew:
            blooms_tw.append(
                f'      tl.fromTo("#sh-b46-dew-{i}", {{ opacity: 0.56 }}, {{ opacity: 1.0, duration: {dew_step:.2f}, repeat: {dew_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 3) * 0.25:.2f});'
            )

    # Deterministic cracked desert clay fissures (shadow groove + morning-lit right-hand bevel edge)
    crack_paths = [
        "M24 988 L88 1004 L132 1034 L182 1046",
        "M88 1004 L118 978 L166 972",
        "M132 1034 L106 1068 L142 1090",
        "M192 982 L248 996 L288 1022 L338 1018",
        "M248 996 L264 968",
        "M288 1022 L268 1066 L296 1092",
        "M346 1062 L412 1048 L466 1064 L506 1090",
        "M412 1048 L398 1016",
        "M584 1086 L628 1054 L692 1046 L748 1072",
        "M628 1054 L646 1022 L696 1008",
        "M748 1072 L794 1092",
        "M768 1014 L828 1000 L884 1026 L944 1014",
        "M828 1000 L842 972",
        "M884 1026 L866 1062 L908 1088",
        "M944 1014 L992 1042 L1052 1038",
        "M992 1042 L978 1078",
    ]
    cracks_svg = []
    for cp in crack_paths:
        # Sunlit warm right-edge bevel first (shifted +1.5px right, +1.0px down) + dark fissure crevice on top
        cracks_svg.append(f'<g transform="translate(1.6, 1.0)"><path d="{cp}" fill="none" stroke="#d4a24a" stroke-width="1.0" stroke-linecap="round" stroke-linejoin="round" opacity="0.22"/></g>')
        cracks_svg.append(f'<path d="{cp}" fill="none" stroke="#020508" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>')

    # Delicate morning dew droplets resting on dampened desert stones & foreground clay
    ground_dew = [
        (214, 1024, 2.2), (294, 1044, 1.9), (446, 1068, 2.1),
        (612, 1066, 2.3), (786, 1048, 2.4), (848, 1026, 2.0),
        (932, 1052, 1.8), (144, 1054, 1.7),
    ]
    ground_dew_svg = "".join(
        f'<g><ellipse cx="{dx}" cy="{dy}" rx="{dr:.1f}" ry="{dr * 0.65:.1f}" fill="url(#sh-b46-dew)" opacity="0.82"/>'
        f'<circle cx="{dx + dr * 0.3:.1f}" cy="{dy - dr * 0.25:.1f}" r="{max(0.55, dr * 0.28):.2f}" fill="#ffffff"/></g>'
        for dx, dy, dr in ground_dew
    )

    markup = f"""
          <!-- Beat 46: Desert Awakening in Blossom — cracked desert earth, morning dew, layered blossoms & Fajr bounce light -->
          <g id="sh-beat-46" opacity="0">
            <defs>
              <linearGradient id="sh-b46-earth-far" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#1b2c30"/>
                <stop offset="55%" stop-color="#0e1b1f"/>
                <stop offset="100%" stop-color="#071014"/>
              </linearGradient>
              <linearGradient id="sh-b46-earth-mid" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#1b221e"/>
                <stop offset="48%" stop-color="#0e1617"/>
                <stop offset="100%" stop-color="#060c10"/>
              </linearGradient>
              <linearGradient id="sh-b46-earth-fg" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#161b18"/>
                <stop offset="40%" stop-color="#0b1113"/>
                <stop offset="100%" stop-color="#04070b"/>
              </linearGradient>
              <radialGradient id="sh-b46-petal-gold" cx="62%" cy="32%" r="72%">
                <stop offset="0%" stop-color="#fffbeb"/>
                <stop offset="52%" stop-color="#ffe5a3"/>
                <stop offset="100%" stop-color="#c99337"/>
              </radialGradient>
              <radialGradient id="sh-b46-petal-gold-back" cx="60%" cy="35%" r="75%">
                <stop offset="0%" stop-color="#fde68a"/>
                <stop offset="100%" stop-color="#8a5e1a"/>
              </radialGradient>
              <radialGradient id="sh-b46-petal-teal" cx="62%" cy="32%" r="72%">
                <stop offset="0%" stop-color="#f0fdfa"/>
                <stop offset="54%" stop-color="#99f6e4"/>
                <stop offset="100%" stop-color="#0d7a72"/>
              </radialGradient>
              <radialGradient id="sh-b46-petal-teal-back" cx="58%" cy="36%" r="75%">
                <stop offset="0%" stop-color="#5eead4"/>
                <stop offset="100%" stop-color="#0b4f4a"/>
              </radialGradient>
              <radialGradient id="sh-b46-dew" cx="64%" cy="32%" r="68%">
                <stop offset="0%" stop-color="#ffffff" stop-opacity="0.96"/>
                <stop offset="52%" stop-color="#ccfbf1" stop-opacity="0.62"/>
                <stop offset="100%" stop-color="#5eead4" stop-opacity="0.18"/>
              </radialGradient>
            </defs>

            <!-- Single key light: rising dawn glow right-of-center (775, 760) + cool left sky separation -->
            <ellipse cx="260" cy="740" rx="340" ry="185" fill="url(#sh-dome-glow)" opacity="0.34"/>
            <circle cx="775" cy="760" r="320" fill="url(#sh-gold-aura)" opacity="0.62"/>
            <circle cx="775" cy="760" r="170" fill="url(#sh-ember-glow)" opacity="0.36"/>
            <ellipse cx="775" cy="760" rx="68" ry="68" fill="#ffe5a3" opacity="0.18"/>

            <!-- Feathered diagonal morning sunbeams starting cleanly at y=0 (zero feGaussianBlur) -->
            <polygon id="sh-b46-ray-0" points="690,0 910,0 680,1040 420,1040" fill="url(#sh-ray-soft-gold)" opacity="0.44"/>
            <polygon id="sh-b46-ray-1" points="820,0 990,0 870,1020 695,1020" fill="url(#sh-ray-soft-gold)" opacity="0.28"/>

            <!-- Layered desert valley ridges with cool left rims & warm right dawn crests -->
            <path d="M-10 1094 L-10 862 Q195 814 425 858 Q660 902 895 832 Q1000 806 1090 822 L1090 1094 Z" fill="url(#sh-b46-earth-far)" opacity="0.94"/>
            <path d="M-10 862 Q195 814 425 858" fill="none" stroke="#5eead4" stroke-width="1.2" opacity="0.34"/>
            <path d="M660 902 Q895 832 1090 822" fill="none" stroke="#fde68a" stroke-width="1.6" opacity="0.54"/>

            <!-- Midground desert basin transitioning to revived emerald-damp loam -->
            <path d="M-10 1094 L-10 924 Q240 886 520 930 Q790 966 1090 902 L1090 1094 Z" fill="url(#sh-b46-earth-mid)" opacity="0.97"/>
            <path d="M-10 924 Q240 886 520 930" fill="none" stroke="#99f6e4" stroke-width="1.1" opacity="0.28"/>
            <path d="M520 930 Q790 966 1090 902" fill="none" stroke="#ffe5a3" stroke-width="1.5" opacity="0.46"/>
            <!-- Subtle wind-rippled desert sand ridges -->
            <path d="M60 946 Q210 934 360 950" fill="none" stroke="#5eead4" stroke-width="0.9" opacity="0.18"/>
            <path d="M680 958 Q830 942 990 934" fill="none" stroke="#fde68a" stroke-width="1.0" opacity="0.26"/>

            <!-- Foreground cracked desert earth & polygonal desiccation fissures -->
            <path d="M-10 1094 L-10 968 Q280 948 560 974 Q820 996 1090 958 L1090 1094 Z" fill="url(#sh-b46-earth-fg)"/>
            <path d="M560 974 Q820 996 1090 958" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.34"/>
            <!-- Soft emerald revival wash & golden dawn bounce pool beneath witness & hero blooms -->
            <ellipse id="sh-b46-bounce" cx="620" cy="1028" rx="340" ry="52" fill="url(#sh-gold-aura)" opacity="0.36"/>
            <ellipse cx="540" cy="1038" rx="285" ry="38" fill="url(#sh-dome-glow)" opacity="0.26"/>
            <!-- Textured desiccation cracks -->
            {"".join(cracks_svg)}

            <!-- Grounded desert limestone stones with #sh-shadow-ao contact shadows & warm right rim highlights -->
            <g>
              <ellipse cx="194" cy="1024" rx="54" ry="11" fill="url(#sh-shadow-ao)" opacity="0.78"/>
              <polygon points="154,1022 232,1022 106,1040 62,1034" fill="#02050a" opacity="0.46"/>
              <path d="M150 1020 Q162 988 196 984 Q228 986 244 1020 Z" fill="#131c1e" stroke="#2c3a3e" stroke-width="1.0"/>
              <path d="M196 984 Q228 986 244 1020" fill="none" stroke="#fde68a" stroke-width="1.6" stroke-linecap="round" opacity="0.62"/>
              <path d="M150 1020 Q162 988 196 984" fill="none" stroke="#5eead4" stroke-width="1.0" stroke-linecap="round" opacity="0.28"/>
            </g>
            <g>
              <ellipse cx="836" cy="1018" rx="64" ry="13" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <polygon points="784,1016 888,1016 716,1042 660,1034" fill="#02050a" opacity="0.50"/>
              <path d="M778 1014 Q798 972 842 968 Q878 974 898 1014 Z" fill="#161d1c" stroke="#36423d" stroke-width="1.1"/>
              <path d="M842 968 Q878 974 898 1014" fill="none" stroke="#ffe5a3" stroke-width="1.9" stroke-linecap="round" opacity="0.74"/>
              <path d="M778 1014 Q798 972 842 968" fill="none" stroke="#99f6e4" stroke-width="0.9" stroke-linecap="round" opacity="0.26"/>
            </g>
            <!-- Small grounded pebbles -->
            <ellipse cx="468" cy="1058" rx="14" ry="6" fill="#161d1c" stroke="#d4a24a" stroke-width="0.6" stroke-opacity="0.45"/>
            <ellipse cx="628" cy="1062" rx="11" ry="4.5" fill="#161d1c" stroke="#fde68a" stroke-width="0.6" stroke-opacity="0.52"/>
            <ellipse cx="308" cy="1050" rx="9" ry="3.8" fill="#131c1e" stroke="#99f6e4" stroke-width="0.5" stroke-opacity="0.34"/>

            <!-- Morning dew droplets glistening on dampened clay & stone bases -->
            {ground_dew_svg}

            <!-- Delicate layered multi-petal desert blossoms swaying gently in the morning breeze -->
            {"".join(blooms_svg)}

            <!-- Floating dawn pollen & morning mist motes -->
            {motes_svg}

            <!-- Grounded witness contact AO & leftward cast shadow from rising dawn key light (775, 760) -->
            <polygon id="sh-b46-cast-shadow" points="502,{gy - 8} 584,{gy - 6} 348,{gy + 22} 252,{gy + 12}" fill="#02050a" opacity="0.58"/>
            <ellipse cx="540" cy="{gy - 6}" rx="74" ry="13" fill="url(#sh-shadow-ao)" opacity="0.90"/>
{build_articulated_figure("sh-b46", 540, gy - 8, pose="kneeling", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        *blooms_tw,
        f'      tl.fromTo("#sh-b46-ray-0", {{ opacity: 0.30, x: -8 }}, {{ opacity: 0.56, x: 8, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b46-ray-1", {{ opacity: 0.18, x: 6 }}, {{ opacity: 0.38, x: -6, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.35:.2f});',
        f'      tl.fromTo("#sh-b46-bounce", {{ scaleX: 0.94, opacity: 0.28, transformOrigin: "50% 50%" }}, {{ scaleX: 1.08, opacity: 0.48, transformOrigin: "50% 50%", duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b46-cast-shadow", t0, safe_dur, period_s=5.50, shift_x=3.5, min_opacity=0.46, max_opacity=0.66, skew_deg=1.8),
        build_kneeling_devotion_tweens("sh-b46", t0, safe_dur, sway="dua", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_47_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 47 (pomegranate_orchard): Terraced Jannah orchard with ruby pomegranates & full-stride walker."""
    gy = STAGE_GROUND_Y
    b_step, b_reps = capped_cycle(dur, 2.30)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b47", t0, dur, seed=4747, count=14, x_min=140, x_max=940, y_min=520, y_max=940
    )
    fruits_svg = [
        f'<g transform="translate({210 + i * 115}, {645 + (i % 3) * 32})">'
        f'<g id="sh-b47-fruit-{i}">'
        f'<line x1="0" y1="-28" x2="0" y2="-10" stroke="#f4c465" stroke-width="1.6"/>'
        f'<circle cx="0" cy="0" r="11" fill="#fb7185" stroke="#ffe5a3" stroke-width="1.6" opacity="0.90"/>'
        f'<circle cx="0" cy="0" r="4.5" fill="#fffbeb" opacity="0.54"/>'
        f"</g></g>"
        for i in range(6)
    ]
    fruits_tw = [
        f'      tl.fromTo("#sh-b47-fruit-{i}", {{ rotation: -5, transformOrigin: shLocalOrigin("#sh-b47-fruit-{i}", 0, -28) }}, {{ rotation: 6, transformOrigin: shLocalOrigin("#sh-b47-fruit-{i}", 0, -28), duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.14:.2f});'
        for i in range(6)
    ]
    markup = f"""
          <!-- Beat 47: Pomegranate & Date-Palm Orchard — sculpted canopies, stream & biomechanical lantern walker -->
          <g id="sh-beat-47" opacity="0" data-pace="{pace}">
            <ellipse cx="540" cy="720" rx="410" ry="210" fill="url(#sh-gold-aura)" opacity="0.50"/>
            {build_sculpted_tree_svg(235, 960, trunk_h=340, trunk_w=26, canopy_r=175, leaf_dark="#071e22", leaf_mid="#0c3130", rim_color="#99f6e4")}
            {build_sculpted_tree_svg(845, 960, trunk_h=340, trunk_w=26, canopy_r=175, leaf_dark="#071e22", leaf_mid="#0c3130", rim_color="#99f6e4")}
            <path d="M0 1094 L0 945 Q540 905 1080 945 L1080 1094 Z" fill="#091622" stroke="#5eead4" stroke-width="1.0"/>
            <path d="M0 990 Q360 960 720 995 T1080 982" fill="none" stroke="#5eead4" stroke-width="7" opacity="0.42"/>
            {"".join(fruits_svg)}
            {motes_svg}
            <g id="sh-b47-walk-wrap">
{build_articulated_figure("sh-b47", 360, gy - 8, pose="walking", carry_lantern=True, scale=1.42, rim_color="#ffe5a3")}
            </g>
          </g>"""

    tweens = "\n".join([
        build_walking_kinematics_tweens("sh-b47", t0, dur, pace=pace, wrap_id="sh-b47-walk-wrap", start_x=-24, end_x=245, carry_lantern=True),
        *fruits_tw,
        motes_tw,
    ])
    return markup, tweens


def build_beat_48_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 48 (snow_peaks_silence): Faceted alpine snow peaks, calm glacial tarn reflection, wind-snow wisps & grounded witness."""
    rng = random.Random(4848)
    gy = STAGE_GROUND_Y
    safe_dur = max(0.8, float(dur))
    ray_step, ray_reps = capped_cycle(safe_dur, 3.10)
    wisp_step, wisp_reps = capped_cycle(safe_dur, 2.65)
    tarn_step, tarn_reps = capped_cycle(safe_dur, 2.40)

    # Fine falling alpine snow crystals across far (smaller/dimmer) & near depth planes
    flakes_svg: list[str] = []
    flakes_tw: list[str] = []
    for i in range(24):
        is_near = (i % 2) == 1
        cx = rng.randint(50, 1030)
        cy = rng.randint(180, gy - 35)
        r = round(rng.uniform(2.0, 3.6) if is_near else rng.uniform(1.1, 2.1), 1)
        op = 0.78 if is_near else 0.44
        flakes_svg.append(
            f'<circle id="sh-b48-snow-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{"#f8fafc" if is_near else "#cbd5e1"}" opacity="{op}"/>'
        )
        step, reps = capped_cycle(safe_dur, 1.75 + (i % 4) * 0.28)
        drift_y = 48 if is_near else 30
        drift_x = -20 if is_near else -10
        flakes_tw.append(
            f'      tl.fromTo("#sh-b48-snow-{i}", {{ y: {-drift_y * 0.55:.1f}, x: {-drift_x * 0.5:.1f}, opacity: {op * 0.35:.2f} }}, '
            f'{{ y: {drift_y * 0.65:.1f}, x: {drift_x:.1f}, opacity: {min(0.95, op * 1.18):.2f}, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.14:.2f});'
        )

    # Luminous wind-drifted snow wisps across the high-altitude basin
    motes_svg, motes_tw = build_floating_motes(
        "sh-b48", t0, safe_dur, seed=4849, count=14, x_min=90, x_max=990, y_min=420, y_max=910, palette=("#f8fafc", "#e0f2fe", "#99f6e4"), rise=24.0
    )

    # Calm horizontal tarn reflection glints directly beneath sunlit hero spire & right ridge
    tarn_ripples = [
        (605, 900, 74, 1.4, 0.38),
        (595, 916, 112, 1.6, 0.30),
        (825, 908, 56, 1.4, 0.26),
        (575, 936, 146, 1.8, 0.22),
        (465, 954, 96, 1.6, 0.16),
    ]
    tarn_svg = "".join(
        f'<ellipse id="sh-b48-tarn-{i}" cx="{tx}" cy="{ty}" rx="{trx}" ry="{try_}" '
        f'fill="{"#e0f2fe" if i < 2 else "#99f6e4"}" opacity="{top}"/>'
        for i, (tx, ty, trx, try_, top) in enumerate(tarn_ripples)
    )

    markup = f"""
          <!-- Beat 48: Snow Peaks of Contemplation — faceted moonlit alpine peaks, glacial tarn reflection, wind-snow wisps & witness -->
          <g id="sh-beat-48" opacity="0">
            <defs>
              <linearGradient id="sh-b48-snow-lit" x1="88%" y1="12%" x2="12%" y2="88%">
                <stop offset="0%" stop-color="#f8fafc"/>
                <stop offset="46%" stop-color="#cbd5e1"/>
                <stop offset="100%" stop-color="#64748b"/>
              </linearGradient>
              <linearGradient id="sh-b48-snow-shd" x1="85%" y1="12%" x2="15%" y2="90%">
                <stop offset="0%" stop-color="#1e3a5f"/>
                <stop offset="52%" stop-color="#0f2038"/>
                <stop offset="100%" stop-color="#060d1b"/>
              </linearGradient>
              <linearGradient id="sh-b48-far-lit" x1="80%" y1="10%" x2="20%" y2="90%">
                <stop offset="0%" stop-color="#94a3b8" stop-opacity="0.72"/>
                <stop offset="100%" stop-color="#334155" stop-opacity="0.45"/>
              </linearGradient>
              <linearGradient id="sh-b48-far-shd" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#172a45" stop-opacity="0.68"/>
                <stop offset="100%" stop-color="#091221" stop-opacity="0.48"/>
              </linearGradient>
              <linearGradient id="sh-b48-tarn" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#10273d"/>
                <stop offset="48%" stop-color="#071525"/>
                <stop offset="100%" stop-color="#030812"/>
              </linearGradient>
              <linearGradient id="sh-b48-rock-lit" x1="88%" y1="10%" x2="12%" y2="90%">
                <stop offset="0%" stop-color="#475569"/>
                <stop offset="48%" stop-color="#1e293b"/>
                <stop offset="100%" stop-color="#0a111f"/>
              </linearGradient>
            </defs>

            <!-- Single key light: high-altitude pale moonlight upper-right (810, 0) -->
            <ellipse cx="620" cy="540" rx="430" ry="230" fill="url(#sh-dome-glow)" opacity="0.34"/>
            <polygon id="sh-b48-ray-0" points="650,0 915,0 645,940 355,940" fill="url(#sh-ray-soft-teal)" opacity="0.38"/>
            <polygon id="sh-b48-ray-1" points="825,0 1015,0 855,920 695,920" fill="url(#sh-ray-soft-teal)" opacity="0.24"/>

            <!-- Distant alpine background spires (soft cool atmospheric depth) -->
            <g opacity="0.82">
              <polygon points="80,884 265,612 292,884" fill="url(#sh-b48-far-shd)"/>
              <polygon points="265,612 430,884 292,884" fill="url(#sh-b48-far-lit)"/>
              <polygon points="340,884 485,638 502,884" fill="url(#sh-b48-far-shd)"/>
              <polygon points="485,638 640,884 502,884" fill="url(#sh-b48-far-lit)"/>
              <polygon points="735,884 912,592 938,884" fill="url(#sh-b48-far-shd)"/>
              <polygon points="912,592 1085,884 938,884" fill="url(#sh-b48-far-lit)"/>
            </g>

            <!-- Hero faceted alpine peaks: distinct warm-white sunlit right faces vs cool slate-indigo shadow faces -->
            <!-- Left glacier peak (175, 580) -->
            <g>
              <polygon points="-20,884 175,580 148,884" fill="url(#sh-b48-snow-shd)"/>
              <polygon points="175,580 358,884 148,884" fill="url(#sh-b48-snow-lit)"/>
              <polyline points="175,580 358,884" fill="none" stroke="#fffbeb" stroke-width="1.5" opacity="0.64"/>
              <polyline points="175,580 148,884" fill="none" stroke="#60a5fa" stroke-width="1.0" opacity="0.34"/>
            </g>
            <!-- Mid-left shoulder peak (395, 654) -->
            <g>
              <polygon points="225,884 395,654 378,884" fill="url(#sh-b48-snow-shd)"/>
              <polygon points="395,654 550,884 378,884" fill="url(#sh-b48-snow-lit)"/>
              <polyline points="395,654 550,884" fill="none" stroke="#f8fafc" stroke-width="1.4" opacity="0.58"/>
            </g>
            <!-- Hero central towering spire (605, 452) with sweeping glacial couloir ridge -->
            <g>
              <polygon points="365,884 605,452 548,735 588,884" fill="url(#sh-b48-snow-shd)"/>
              <polygon points="605,452 848,884 588,884 548,735" fill="url(#sh-b48-snow-lit)"/>
              <!-- Dark exposed rock facet rib inside shadow face -->
              <polygon points="488,730 572,568 548,735 506,826" fill="#091529" opacity="0.68"/>
              <!-- Warm-white snow cornice & crisp central ridge crest -->
              <polyline points="605,452 848,884" fill="none" stroke="#fffbeb" stroke-width="2.0" opacity="0.86"/>
              <polyline points="605,452 548,735 588,884" fill="none" stroke="#e2e8f0" stroke-width="1.2" opacity="0.52"/>
              <polyline points="365,884 605,452" fill="none" stroke="#93c5fd" stroke-width="1.0" opacity="0.34"/>
            </g>
            <!-- Right glacier peak (845, 558) -->
            <g>
              <polygon points="695,884 845,558 815,884" fill="url(#sh-b48-snow-shd)"/>
              <polygon points="845,558 1095,884 815,884" fill="url(#sh-b48-snow-lit)"/>
              <polyline points="845,558 1095,884" fill="none" stroke="#fffbeb" stroke-width="1.7" opacity="0.78"/>
              <polyline points="845,558 815,884" fill="none" stroke="#cbd5e1" stroke-width="1.0" opacity="0.44"/>
            </g>

            <!-- High-altitude wind-blown snow plumes streaming left from hero spire ridge -->
            <path id="sh-b48-wisp-0" d="M604 452 Q536 462 468 486 Q418 502 362 500" fill="none" stroke="#f8fafc" stroke-width="3.2" stroke-linecap="round" opacity="0.30"/>
            <path id="sh-b48-wisp-1" d="M844 558 Q786 566 732 582 Q694 592 652 590" fill="none" stroke="#e0f2fe" stroke-width="2.4" stroke-linecap="round" opacity="0.24"/>

            <!-- Calm dark glacial tarn reflecting the snow peak silhouettes -->
            <rect x="-10" y="882" width="1100" height="145" fill="url(#sh-b48-tarn)"/>
            <line x1="0" y1="882" x2="1080" y2="882" stroke="#cbd5e1" stroke-width="1.2" opacity="0.48"/>
            <!-- Inverted reflected peak silhouettes faded softly downward -->
            <g opacity="0.42">
              <polygon points="405,882 605,1012 805,882" fill="url(#sh-reflection-fade)"/>
              <polygon points="710,882 845,986 1020,882" fill="url(#sh-reflection-fade)" opacity="0.78"/>
              <polygon points="30,882 175,976 320,882" fill="url(#sh-reflection-fade)" opacity="0.52"/>
            </g>
            {tarn_svg}

            <!-- Drifting wind-snow wisps & two-plane alpine snowfall -->
            {motes_svg}
            {"".join(flakes_svg)}

            <!-- Grounded foreground snow-dusted rocky shoreline ridge -->
            <path d="M-10 1094 L-10 982 Q155 954 345 984 Q560 1018 765 986 Q935 960 1090 988 L1090 1094 Z" fill="#060c18" stroke="#334155" stroke-width="1.2"/>
            <path d="M-10 982 Q155 954 345 984" fill="none" stroke="#94a3b8" stroke-width="1.4" opacity="0.46"/>
            <path d="M765 986 Q935 960 1090 988" fill="none" stroke="#f8fafc" stroke-width="1.6" opacity="0.62"/>
            <!-- Grounded sculpted foreground snow boulders with #sh-shadow-ao & leftward cast shadows -->
            <g>
              <ellipse cx="144" cy="1030" rx="74" ry="13" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <polygon points="84,1028 202,1028 38,1054 -8,1044" fill="#02050b" opacity="0.56"/>
              <path d="M74 1026 Q98 972 152 968 Q196 974 218 1026 Z" fill="url(#sh-b48-rock-lit)" stroke="#475569" stroke-width="1.0"/>
              <path d="M128 970 Q152 968 196 974 Q210 996 218 1026 L176 994 Q152 982 128 970 Z" fill="#e2e8f0" opacity="0.54"/>
              <path d="M152 968 Q196 974 218 1026" fill="none" stroke="#f8fafc" stroke-width="1.8" stroke-linecap="round" opacity="0.78"/>
            </g>
            <g>
              <ellipse cx="905" cy="1024" rx="86" ry="14" fill="url(#sh-shadow-ao)" opacity="0.84"/>
              <polygon points="834,1022 976,1022 762,1054 702,1044" fill="#02050b" opacity="0.56"/>
              <path d="M826 1020 Q856 958 914 952 Q964 960 992 1020 Z" fill="url(#sh-b48-rock-lit)" stroke="#475569" stroke-width="1.0"/>
              <path d="M886 954 Q914 952 964 960 Q980 986 992 1020 L942 982 Q914 970 886 954 Z" fill="#f1f5f9" opacity="0.62"/>
              <path d="M914 952 Q964 960 992 1020" fill="none" stroke="#fffbeb" stroke-width="1.9" stroke-linecap="round" opacity="0.82"/>
            </g>

            <!-- Grounded contemplative witness standing left-of-center gazing silently at the moonlit spire -->
            <polygon id="sh-b48-cast-shadow" points="306,{gy - 10} 372,{gy - 8} 138,{gy + 20} 58,{gy + 10}" fill="#02050b" opacity="0.62"/>
            <ellipse cx="340" cy="{gy - 8}" rx="68" ry="12" fill="url(#sh-shadow-ao)" opacity="0.90"/>
{build_articulated_figure("sh-b48", 340, gy - 10, pose="standing", show_arms=True, scale=1.42, rim_color="#e2e8f0")}
          </g>"""

    tweens = "\n".join([
        *flakes_tw,
        f'      tl.fromTo("#sh-b48-ray-0", {{ opacity: 0.26, x: -6 }}, {{ opacity: 0.48, x: 6, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b48-ray-1", {{ opacity: 0.16, x: 5 }}, {{ opacity: 0.34, x: -5, duration: {ray_step:.2f}, repeat: {ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.38:.2f});',
        f'      tl.fromTo("#sh-b48-wisp-0", {{ x: 8, opacity: 0.14 }}, {{ x: -28, opacity: 0.42, duration: {wisp_step:.2f}, repeat: {wisp_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b48-wisp-1", {{ x: 6, opacity: 0.10 }}, {{ x: -22, opacity: 0.34, duration: {wisp_step:.2f}, repeat: {wisp_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.40:.2f});',
        *[
            f'      tl.fromTo("#sh-b48-tarn-{i}", {{ x: -8, scaleX: 0.92, opacity: {top * 0.62:.2f}, transformOrigin: "50% 50%" }}, {{ x: 8, scaleX: 1.08, opacity: {min(0.55, top * 1.24):.2f}, transformOrigin: "50% 50%", duration: {tarn_step:.2f}, repeat: {tarn_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.18:.2f});'
            for i, (_, _, _, _, top) in enumerate(tarn_ripples)
        ],
        build_shadow_pulse_tweens("sh-b48-cast-shadow", t0, safe_dur, period_s=5.80, shift_x=2.6, min_opacity=0.50, max_opacity=0.68, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b48", t0, safe_dur, gesture="heart", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_49_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 49 (compass_qiblah): Grounded pedestal brass astrolabe compass, engraved degree ring, glass glint & damped Qiblah needle."""
    gy = STAGE_GROUND_Y
    cx, cy = 635.0, 595.0
    floor_y = 962.0
    plinth_y = 1046.0
    safe_dur = max(0.8, float(dur))
    b_step, b_reps = capped_cycle(safe_dur, 2.85)
    r_step, r_reps = capped_cycle(safe_dur, 3.60)
    g_step, g_reps = capped_cycle(safe_dur, 2.30)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b49", t0, safe_dur, seed=4949, count=14, x_min=340, x_max=920, y_min=280, y_max=890, palette=("#fffbeb", "#ffe5a3", "#99f6e4"), rise=36.0
    )

    # Ornate 8-point Islamic compass star rose inside dial (alternating sunlit gold & cool teal facets)
    star_points = []
    for k in range(8):
        ang_rad = math.radians(-90 + k * 45)
        is_card = k % 2 == 0
        r_tip = 128.0 if is_card else 94.0
        r_side = 22.0 if is_card else 17.0
        tip_x, tip_y = math.cos(ang_rad) * r_tip, math.sin(ang_rad) * r_tip
        left_x, left_y = math.cos(ang_rad - math.radians(22.5)) * r_side, math.sin(ang_rad - math.radians(22.5)) * r_side
        right_x, right_y = math.cos(ang_rad + math.radians(22.5)) * r_side, math.sin(ang_rad + math.radians(22.5)) * r_side
        lit_col = "#ffe5a3" if is_card else "#5eead4"
        shd_col = "#8c5d19" if is_card else "#0d5955"
        star_points.append(
            f'<polygon points="0,0 {tip_x:.1f},{tip_y:.1f} {right_x:.1f},{right_y:.1f}" fill="{lit_col}" opacity="{0.62 if is_card else 0.42}"/>'
            f'<polygon points="0,0 {tip_x:.1f},{tip_y:.1f} {left_x:.1f},{left_y:.1f}" fill="{shd_col}" opacity="{0.68 if is_card else 0.46}"/>'
        )

    # Outer ornamental cardinal studs/rivets seated cleanly on the brass bezel (r=205)
    rivets = []
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        rx = math.cos(rad) * 204.5
        ry = math.sin(rad) * 204.5
        rivets.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="2.6" fill="#2b1c07" stroke="#ffe5a3" stroke-width="0.9" opacity="0.86"/>'
            f'<circle cx="{rx + 0.7:.1f}" cy="{ry - 0.7:.1f}" r="0.8" fill="#fffbeb" opacity="0.90"/>'
        )

    # Perspective sanctuary terrace stone floor tiles
    floor_lines = [
        f'<line x1="0" y1="{fy}" x2="1080" y2="{fy}" stroke="#f4c465" stroke-width="0.85" opacity="{0.15 + idx * 0.04:.2f}"/>'
        for idx, fy in enumerate((988, 1020, 1054))
    ]
    for dx in range(-520, 620, 128):
        floor_lines.append(
            f'<line x1="{cx + dx * 0.78:.1f}" y1="{floor_y:.1f}" x2="{cx + dx * 1.48:.1f}" y2="1094" stroke="#f4c465" stroke-width="0.8" opacity="0.14"/>'
        )

    # Subtle horizon degree tick ring & cardinal markers
    ticks_fine = build_astrolabe_ticks_svg(0, 0, 194, step_deg=5, color="#f4c465", opacity=0.38)
    ticks_major = build_astrolabe_ticks_svg(0, 0, 194, step_deg=15, color="#ffe5a3", opacity=0.76)

    p1 = round(safe_dur * 0.30, 2)
    p2 = round(safe_dur * 0.22, 2)
    p3 = round(safe_dur * 0.16, 2)
    p4 = round(safe_dur * 0.14, 2)
    settle_t = round(t0 + p1 + p2 + p3 + p4, 2)
    glint_dur = round(min(0.90, max(0.35, safe_dur * 0.18)), 2)

    markup = f"""
          <!-- Beat 49: Compass & Qiblah Direction — engraved brass astrolabe mounted on stone plinth, glass glint & damped needle -->
          <g id="sh-beat-49" opacity="0">
            <defs>
              <linearGradient id="sh-b49-brass" x1="88%" y1="10%" x2="12%" y2="92%">
                <stop offset="0%" stop-color="#fff3c4"/>
                <stop offset="28%" stop-color="#f4c465"/>
                <stop offset="62%" stop-color="#9e6d21"/>
                <stop offset="100%" stop-color="#3c2608"/>
              </linearGradient>
              <linearGradient id="sh-b49-brass-rim" x1="90%" y1="8%" x2="10%" y2="92%">
                <stop offset="0%" stop-color="#fffbeb"/>
                <stop offset="45%" stop-color="#d4a24a"/>
                <stop offset="100%" stop-color="#5c3d11"/>
              </linearGradient>
              <radialGradient id="sh-b49-dial" cx="62%" cy="32%" r="72%">
                <stop offset="0%" stop-color="#14294a"/>
                <stop offset="56%" stop-color="#0a162b"/>
                <stop offset="100%" stop-color="#040a15"/>
              </radialGradient>
              <linearGradient id="sh-b49-glass" x1="88%" y1="8%" x2="14%" y2="88%">
                <stop offset="0%" stop-color="#ffffff" stop-opacity="0.28"/>
                <stop offset="26%" stop-color="#e0f2fe" stop-opacity="0.10"/>
                <stop offset="55%" stop-color="#99f6e4" stop-opacity="0"/>
                <stop offset="100%" stop-color="#fde68a" stop-opacity="0.08"/>
              </linearGradient>
              <linearGradient id="sh-b49-stone" x1="88%" y1="14%" x2="12%" y2="90%">
                <stop offset="0%" stop-color="#334155"/>
                <stop offset="45%" stop-color="#182233"/>
                <stop offset="100%" stop-color="#090f1a"/>
              </linearGradient>
              <linearGradient id="sh-b49-terrace" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#0b1526"/>
                <stop offset="100%" stop-color="#040812"/>
              </linearGradient>
            </defs>

            <!-- Single key light: upper-right celestial golden shaft starting cleanly at y=0 (zero feGaussianBlur) -->
            <ellipse cx="420" cy="640" rx="280" ry="200" fill="url(#sh-dome-glow)" opacity="0.28"/>
            <circle cx="{cx:.0f}" cy="{cy:.0f}" r="335" fill="url(#sh-gold-aura)" opacity="0.60"/>
            <polygon id="sh-b49-shaft" points="650,0 915,0 790,1048 475,1048" fill="url(#sh-ray-soft-gold)" opacity="0.40"/>

            <!-- Low observatory courtyard parapet fading softly beneath starry sky -->
            <rect x="0" y="924" width="1080" height="38" fill="#07101f" opacity="0.72"/>
            <line x1="0" y1="924" x2="1080" y2="924" stroke="#f4c465" stroke-width="1.0" opacity="0.28"/>
            <!-- Sanctuary stone courtyard terrace -->
            <rect x="0" y="{floor_y:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="url(#sh-b49-terrace)" stroke="#f4c465" stroke-width="1.0" stroke-opacity="0.34"/>
            {"".join(floor_lines)}
            <!-- Inlaid floor compass circle beneath pedestal -->
            <ellipse cx="{cx:.0f}" cy="{plinth_y:.1f}" rx="178" ry="26" fill="none" stroke="#f4c465" stroke-width="1.1" opacity="0.26"/>
            <ellipse cx="{cx:.0f}" cy="{plinth_y:.1f}" rx="146" ry="20" fill="none" stroke="#5eead4" stroke-width="0.8" stroke-dasharray="10 8" opacity="0.24"/>

            <!-- Grounded pedestal contact AO & leftward cast shadow from upper-right key light -->
            <polygon id="sh-b49-cast-shadow" points="546,{plinth_y:.1f} 722,{plinth_y:.1f} 448,1088 338,1076" fill="#02040a" opacity="0.64"/>
            <ellipse cx="{cx:.0f}" cy="{plinth_y + 2:.1f}" rx="116" ry="16" fill="url(#sh-shadow-ao)" opacity="0.90"/>

            <!-- Stepped octagonal carved stone & brass pedestal cradle physically supporting the astrolabe compass -->
            <g>
              <!-- Lower stone plinth step -->
              <polygon points="544,{plinth_y:.1f} 726,{plinth_y:.1f} 712,{plinth_y - 24:.1f} 558,{plinth_y - 24:.1f}" fill="url(#sh-b49-stone)" stroke="#475569" stroke-width="1.2"/>
              <line x1="712" y1="{plinth_y - 24:.1f}" x2="726" y2="{plinth_y:.1f}" stroke="#ffe5a3" stroke-width="1.6" opacity="0.72"/>
              <line x1="598" y1="{plinth_y:.1f}" x2="604" y2="{plinth_y - 24:.1f}" stroke="#334155" stroke-width="1.0" opacity="0.65"/>
              <line x1="672" y1="{plinth_y:.1f}" x2="666" y2="{plinth_y - 24:.1f}" stroke="#94a3b8" stroke-width="1.0" opacity="0.55"/>
              <!-- Upper beveled plinth cap with brass inlay band -->
              <polygon points="564,{plinth_y - 24:.1f} 706,{plinth_y - 24:.1f} 692,{plinth_y - 44:.1f} 578,{plinth_y - 44:.1f}" fill="#1a2436" stroke="#f4c465" stroke-width="1.2"/>
              <ellipse cx="{cx:.0f}" cy="{plinth_y - 44:.1f}" rx="57" ry="9" fill="#2c2214" stroke="#ffe5a3" stroke-width="1.3"/>
              <!-- Fluted turned brass pedestal column & collar -->
              <path d="M614 {plinth_y - 44:.1f} L620 886 L650 886 L656 {plinth_y - 44:.1f} Z" fill="url(#sh-b49-brass)" stroke="#3c2608" stroke-width="1.1"/>
              <line x1="635" y1="886" x2="635" y2="{plinth_y - 44:.1f}" stroke="#fff3c4" stroke-width="1.0" opacity="0.52"/>
              <ellipse cx="{cx:.0f}" cy="886" rx="22" ry="7" fill="url(#sh-b49-brass)" stroke="#fff3c4" stroke-width="1.1"/>
              <path d="M622 880 L626 832 L644 832 L648 880 Z" fill="url(#sh-b49-brass)" stroke="#5c3d11" stroke-width="1.0"/>
              <ellipse cx="{cx:.0f}" cy="832" rx="24" ry="7.5" fill="url(#sh-b49-brass)" stroke="#fffbeb" stroke-width="1.2"/>
              <!-- Flared brass saddle stem & collar sealing the meridian gimbal arc flush to the turned pillar -->
              <path d="M624 830 L619 816 L651 816 L646 830 Z" fill="url(#sh-b49-brass)" stroke="#5c3d11" stroke-width="1.0"/>
              <!-- Bifurcated curved brass meridian gimbal cradle holding the astrolabe bezel at 3 & 9 o'clock -->
              <path d="M{cx - 224:.0f} {cy:.0f} A224 224 0 0 0 {cx + 224:.0f} {cy:.0f}" fill="none" stroke="url(#sh-b49-brass)" stroke-width="12" stroke-linecap="round"/>
              <path d="M{cx - 224:.0f} {cy:.0f} A224 224 0 0 0 {cx + 224:.0f} {cy:.0f}" fill="none" stroke="#fff3c4" stroke-width="1.4" opacity="0.58"/>
              <rect x="{cx - 18:.0f}" y="814" width="36" height="14" rx="3" fill="url(#sh-b49-brass)" stroke="#3c2608" stroke-width="1.1"/>
              <circle cx="{cx:.0f}" cy="821" r="2.6" fill="#fffbeb" stroke="#5c3d11" stroke-width="0.9"/>
              <!-- Side trunnion pivot brackets & brass knob caps -->
              <rect x="{cx - 236:.0f}" y="{cy - 12:.0f}" width="24" height="24" rx="4" fill="url(#sh-b49-brass)" stroke="#3c2608" stroke-width="1.1"/>
              <circle cx="{cx - 224:.0f}" cy="{cy:.0f}" r="5.5" fill="#fff3c4" stroke="#5c3d11" stroke-width="1.0"/>
              <rect x="{cx + 212:.0f}" y="{cy - 12:.0f}" width="24" height="24" rx="4" fill="url(#sh-b49-brass)" stroke="#3c2608" stroke-width="1.1"/>
              <circle cx="{cx + 224:.0f}" cy="{cy:.0f}" r="5.5" fill="#fffbeb" stroke="#5c3d11" stroke-width="1.0"/>
            </g>

            <!-- Monumental Engraved Brass Astrolabe Compass centered at (635, 595) -->
            <g transform="translate({cx:.0f}, {cy:.0f})">
              <!-- Ornate crown throne (al-kursi) & brass suspension ring atop bezel -->
              <path d="M-42 -210 Q-28 -248 0 -256 Q28 -248 42 -210 Z" fill="url(#sh-b49-brass)" stroke="#fff3c4" stroke-width="1.2"/>
              <circle cx="0" cy="-232" r="7" fill="#091322" stroke="#ffe5a3" stroke-width="1.4"/>
              <circle cx="0" cy="-274" r="21" fill="none" stroke="url(#sh-b49-brass)" stroke-width="6.5"/>
              <circle cx="5" cy="-279" r="19" fill="none" stroke="#fffbeb" stroke-width="1.1" opacity="0.62"/>

              <!-- Beveled outer brass bezel housing with directional rim-light -->
              <circle cx="0" cy="0" r="216" fill="url(#sh-b49-brass)" stroke="#3c2608" stroke-width="2.0"/>
              <circle cx="0" cy="0" r="214.5" fill="none" stroke="url(#sh-b49-brass-rim)" stroke-width="2.2" opacity="0.90"/>
              <circle cx="0" cy="0" r="196" fill="url(#sh-b49-dial)" stroke="#ffe5a3" stroke-width="1.8"/>
              {"".join(rivets)}

              <!-- Engraved fine & major degree tick rings -->
              {ticks_fine}
              {ticks_major}

              <!-- Subtle cardinal brass markers (Qiblah North diamond + E / S / W glyphs) -->
              <polygon points="0,-182 8,-168 0,-156 -8,-168" fill="#ffe5a3" stroke="#fffbeb" stroke-width="0.9"/>
              <polygon points="0,182 6,168 -6,168" fill="#94a3b8" opacity="0.72"/>
              <text x="0" y="-134" text-anchor="middle" fill="#fffbeb" font-family="Georgia, serif" font-size="16" font-weight="bold" letter-spacing="1" opacity="0.92">N</text>
              <text x="158" y="6" text-anchor="middle" fill="#fde68a" font-family="Georgia, serif" font-size="14" opacity="0.80">E</text>
              <text x="0" y="150" text-anchor="middle" fill="#94a3b8" font-family="Georgia, serif" font-size="14" opacity="0.70">S</text>
              <text x="-158" y="6" text-anchor="middle" fill="#99f6e4" font-family="Georgia, serif" font-size="14" opacity="0.74">W</text>

              <!-- Delicate counter-rotating astrolabe rete filigree ring -->
              <g id="sh-b49-rete">
                <circle cx="0" cy="0" r="148" fill="none" stroke="#5eead4" stroke-width="1.3" stroke-dasharray="10 7" opacity="0.52"/>
                <circle cx="0" cy="24" r="118" fill="none" stroke="#f4c465" stroke-width="1.0" opacity="0.34"/>
                <path d="M-148 0 A148 148 0 0 1 148 0" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.28"/>
                <polygon points="104,-104 114,-100 104,-96 100,-106" fill="#fffbeb" opacity="0.72"/>
                <polygon points="-104,104 -114,100 -104,96 -100,106" fill="#99f6e4" opacity="0.56"/>
              </g>

              <!-- Rotating compass rose with 8-point geometric star & crosshairs -->
              <g id="sh-b49-rose">
                <circle cx="0" cy="0" r="118" fill="none" stroke="#f4c465" stroke-width="1.2" opacity="0.48"/>
                <path d="M0 -146 L0 146 M-146 0 L146 0" stroke="#f4c465" stroke-width="1.0" opacity="0.34"/>
                {"".join(star_points)}
                <circle cx="0" cy="0" r="24" fill="#0b182e" stroke="#f4c465" stroke-width="1.5"/>
              </g>

              <!-- Split-bevel damped magnetic Qiblah needle (lit gold right / shaded bronze left + teal south tail) -->
              <g id="sh-b49-needle">
                <!-- Needle cast shadow onto dial face shifted gently left -->
                <polygon points="-5,-138 11,4 -5,48 -21,4" fill="#02050c" opacity="0.52"/>
                <!-- North tip pointing toward Qiblah star -->
                <polygon points="0,-142 15,0 0,0" fill="#fff3c4" stroke="#fffbeb" stroke-width="0.9"/>
                <polygon points="0,-142 -15,0 0,0" fill="#b47b2b" stroke="#fde68a" stroke-width="0.6"/>
                <!-- South counterweight tail -->
                <polygon points="0,0 13,0 0,48" fill="#115e59" stroke="#5eead4" stroke-width="0.6"/>
                <polygon points="0,0 -13,0 0,48" fill="#082f34" stroke="#2dd4bf" stroke-width="0.5"/>
                <circle cx="0" cy="24" r="3.4" fill="#081326" stroke="#5eead4" stroke-width="0.9"/>
                <!-- Animated specular glint flash at Qiblah north tip on settle -->
                <g id="sh-b49-tip-glint" opacity="0">
                  <path d="M0 -158 L3 -145 L16 -142 L3 -139 L0 -126 L-3 -139 L-16 -142 L-3 -145 Z" fill="#fffbeb"/>
                </g>
              </g>

              <!-- Central domed jeweled brass pivot cap -->
              <circle cx="0" cy="0" r="14" fill="url(#sh-b49-brass)" stroke="#fffbeb" stroke-width="1.4"/>
              <circle cx="0" cy="0" r="7.5" fill="#0a162b" stroke="#ffe5a3" stroke-width="1.1"/>
              <circle cx="2.5" cy="-2.5" r="2.2" fill="#fffbeb" opacity="0.94"/>

              <!-- Crystal glass bezel sheen & directional specular reflection arcs (static upper-right key light) -->
              <circle cx="0" cy="0" r="195" fill="url(#sh-b49-glass)" pointer-events="none"/>
              <g id="sh-b49-glint">
                <path d="M58 -176 A184 184 0 0 1 174 -62 Q128 -118 58 -176 Z" fill="#ffffff" opacity="0.22"/>
                <path d="M18 -184 A185 185 0 0 1 132 -128" fill="none" stroke="#fffbeb" stroke-width="3.2" stroke-linecap="round" opacity="0.46"/>
              </g>
              <path d="M-166 86 A184 184 0 0 0 -76 168" fill="none" stroke="#99f6e4" stroke-width="1.8" stroke-linecap="round" opacity="0.18"/>
            </g>

            {motes_svg}

            <!-- Grounded seeker contact AO & leftward cast shadow standing left-of-center gazing up at the Qiblah dial -->
            <polygon points="262,{gy - 8} 328,{gy - 6} 118,{gy + 18} 36,{gy + 8}" fill="#02040a" opacity="0.62"/>
            <ellipse cx="295" cy="{gy - 7}" rx="68" ry="12" fill="url(#sh-shadow-ao)" opacity="0.90"/>
{build_articulated_figure("sh-b49", 295, gy - 8, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b49-shaft", {{ opacity: 0.28, x: -6 }}, {{ opacity: 0.50, x: 6, duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b49-rete", {{ rotation: 8, transformOrigin: shLocalOrigin("#sh-b49-rete", 0, 0) }}, {{ rotation: -8, transformOrigin: shLocalOrigin("#sh-b49-rete", 0, 0), duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b49-rose", {{ rotation: -7, transformOrigin: shLocalOrigin("#sh-b49-rose", 0, 0) }}, {{ rotation: 5, transformOrigin: shLocalOrigin("#sh-b49-rose", 0, 0), duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b49-needle", {{ rotation: -44, transformOrigin: shLocalOrigin("#sh-b49-needle", 0, 0) }}, {{ rotation: 16, transformOrigin: shLocalOrigin("#sh-b49-needle", 0, 0), duration: {p1:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.to("#sh-b49-needle", {{ rotation: -6, transformOrigin: shLocalOrigin("#sh-b49-needle", 0, 0), duration: {p2:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + p1:.2f});',
        f'      tl.to("#sh-b49-needle", {{ rotation: 2.2, transformOrigin: shLocalOrigin("#sh-b49-needle", 0, 0), duration: {p3:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + p1 + p2:.2f});',
        f'      tl.to("#sh-b49-needle", {{ rotation: 0, transformOrigin: shLocalOrigin("#sh-b49-needle", 0, 0), duration: {p4:.2f}, ease: "power2.out", immediateRender: false }}, {t0 + p1 + p2 + p3:.2f});',
        f'      tl.fromTo("#sh-b49-tip-glint", {{ scale: 0.4, opacity: 0.0, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.95, transformOrigin: "50% 50%", duration: {glint_dur * 0.5:.2f}, repeat: 1, yoyo: true, ease: "power2.out", immediateRender: false }}, {settle_t:.2f});',
        f'      tl.fromTo("#sh-b49-glint", {{ opacity: 0.55 }}, {{ opacity: 0.92, duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b49-cast-shadow", t0, safe_dur, period_s=4.60, shift_x=2.8, min_opacity=0.52, max_opacity=0.70, skew_deg=1.4),
        build_standing_gesture_tweens("sh-b49", t0, safe_dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_50_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 50 (dawn_fisherman): Layered Fajr bay, rising sun shimmer, coupled dhow reflection, rocky shore & mooring post."""
    gy = STAGE_GROUND_Y
    w_step, w_reps = capped_cycle(dur, 2.85 * 0.5)
    sw_step, sw_reps = capped_cycle(dur, 2.40)

    # Broken organic horizon water-glint ripples beneath rising Fajr sun (815, 845)
    shim_specs = [
        (815, 902, 26, 1.4, 0.56),
        (790, 916, 20, 1.6, 0.42),
        (838, 918, 22, 1.5, 0.44),
        (812, 936, 38, 1.8, 0.38),
        (772, 956, 32, 1.9, 0.30),
        (850, 962, 28, 1.7, 0.28),
        (806, 984, 52, 2.1, 0.26),
        (758, 1012, 46, 2.2, 0.20),
        (846, 1020, 38, 2.0, 0.18),
    ]
    shimmers = [
        f'<ellipse id="sh-b50-shim-{i}" cx="{sx}" cy="{sy}" rx="{srx}" ry="{sry}" '
        f'fill="{"#fffbeb" if i < 2 else "#ffe5a3" if i < 6 else "#fdba74"}" '
        f'opacity="{sop}"/>'
        for i, (sx, sy, srx, sry, sop) in enumerate(shim_specs)
    ]

    motes_svg, motes_tw = build_floating_motes(
        "sh-b50", t0, dur, seed=5050, count=14, x_min=160, x_max=1020, y_min=760, y_max=968, palette=("#ffe5a3", "#ccfbf1"), rise=32.0
    )

    bird_specs = [
        (560, 505, 1.05, 76, -34, 0.34),
        (665, 468, 0.92, 70, -28, 0.31),
        (775, 512, 0.98, 64, -24, 0.35),
    ]
    gulls_svg, gulls_tw = build_flapping_birds_svg_and_tweens(
        "sh-b50", t0, dur, specs=bird_specs, wing_color="#ffe5a3", opacity=0.84
    )

    markup = f"""
          <!-- Beat 50: Dawn Skiff & Provision (At-Tawakkul fil-Rizq) — Fajr headlands, rising sun shimmer, coupled dhow & rocky shore -->
          <g id="sh-beat-50" opacity="0">
            <!-- Rising Fajr sun glow & multi-stop disc right-horizon (815, 845) -->
            <circle cx="815" cy="845" r="285" fill="url(#sh-gold-aura)" opacity="0.68"/>
            <circle cx="815" cy="845" r="165" fill="url(#sh-ember-glow)" opacity="0.46"/>
            <circle cx="815" cy="845" r="70" fill="#fdba74" opacity="0.24"/>
            <circle cx="815" cy="845" r="46" fill="#ffe5a3" opacity="0.46"/>
            <circle cx="815" cy="845" r="30" fill="#fffbeb" opacity="0.88"/>
            <!-- Distant layered Fajr coastal headlands -->
            <path d="M-20 892 L-20 822 Q115 790 250 832 Q370 864 495 858 Q610 852 695 882 L695 892 Z" fill="#172033" opacity="0.66"/>
            <path d="M250 832 Q370 864 495 858 Q610 852 695 882" fill="none" stroke="#fdba74" stroke-width="1.2" opacity="0.38"/>
            <path d="M875 892 Q945 846 1020 828 Q1065 818 1100 830 L1100 892 Z" fill="#111a2c" opacity="0.78"/>
            <path d="M875 892 Q945 846 1020 828" fill="none" stroke="#ffe5a3" stroke-width="1.4" opacity="0.46"/>
            <path d="M-20 892 L-20 848 Q95 832 215 860 Q315 884 410 892 Z" fill="#0d1729" opacity="0.88"/>
            <path d="M215 860 Q315 884 410 892" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.42"/>
            <!-- Deep sapphire Fajr bay water & luminous horizon line -->
            <path d="M-10 890 L1090 890 L1090 1094 L-10 1094 Z" fill="url(#sh-sea-sapphire)" opacity="0.98"/>
            <line x1="0" y1="890" x2="1080" y2="890" stroke="#ffe5a3" stroke-width="1.6" opacity="0.56"/>
            <!-- Subtle bay swell contours -->
            <path id="sh-b50-swell-0" d="M-40 918 Q240 908 540 920 T1120 916" fill="none" stroke="#99f6e4" stroke-width="1.2" opacity="0.28"/>
            <path id="sh-b50-swell-1" d="M-40 962 Q280 950 610 966 T1120 958" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.24"/>
            <path id="sh-b50-swell-2" d="M-40 1018 Q320 1004 680 1020 T1120 1012" fill="none" stroke="#99f6e4" stroke-width="1.4" opacity="0.20"/>
            <!-- Tapered horizon water shimmer column -->
            {"".join(shimmers)}
            <!-- Flapping dawn gulls -->
            {gulls_svg}
            <!-- Wake ripples & hull AO shadow under dhow waterline -->
            <ellipse id="sh-b50-rip-0" cx="720" cy="938" rx="135" ry="12" fill="none" stroke="#99f6e4" stroke-width="1.5" opacity="0.58"/>
            <ellipse id="sh-b50-rip-1" cx="720" cy="938" rx="108" ry="10" fill="none" stroke="#ffe5a3" stroke-width="1.1" opacity="0.44"/>
            <ellipse id="sh-b50-hull-shadow" cx="720" cy="935" rx="116" ry="15" fill="url(#sh-shadow-ao)" opacity="0.62"/>
            <!-- Upgraded traditional sambuk dhow with reflection & hanging stern lantern -->
            {build_layered_dhow_svg("sh-b50-boat", 720, 916, scale=1.18, rim_color="#ffe5a3", sail_id="sh-b50-sail", reflection_id="sh-b50-refl", lantern_id="sh-b50-lan", include_reflection=True)}
            <!-- Subtle Fajr sea mist motes -->
            {motes_svg}
            <!-- Layered rocky foreground shore with mooring post & slack rope -->
            <path d="M-10 1094 L-10 960 Q145 942 295 966 Q395 978 468 1008 L496 1094 Z" fill="#070f1d" stroke="#1e293b" stroke-width="1.4"/>
            <path d="M295 966 Q395 978 468 1008" fill="none" stroke="#fdba74" stroke-width="2.0" opacity="0.64" stroke-linecap="round"/>
            <path d="M-10 1094 L-10 996 Q110 982 248 1002 Q348 1018 422 1042 L448 1094 Z" fill="#040a14"/>
            <!-- Subtle low foreground rock mound resting flush inside shore silhouette -->
            <path d="M-4 1016 Q48 978 122 992 Q158 1002 184 1022 L-4 1038 Z" fill="#091322" opacity="0.92"/>
            <path d="M62 984 Q108 986 142 998" fill="none" stroke="#fdba74" stroke-width="1.2" stroke-linecap="round" opacity="0.34"/>
            <!-- Weathered wooden mooring post / bollard & slack mooring line -->
            <path d="M402 992 Q465 1004 532 958" fill="none" stroke="#d4a24a" stroke-width="1.4" stroke-dasharray="1 0" opacity="0.46"/>
            <g>
              <polygon points="384,992 384,936 402,934 402,996" fill="#1e1714" stroke="#6b4423" stroke-width="1.2"/>
              <line x1="401" y1="935" x2="401" y2="995" stroke="#fdba74" stroke-width="1.6" opacity="0.72"/>
              <ellipse cx="393" cy="935" rx="9" ry="3.2" fill="#2c1d12" stroke="#ffe5a3" stroke-width="1.0"/>
              <line x1="382" y1="956" x2="404" y2="958" stroke="#d4a24a" stroke-width="2.6" stroke-linecap="round" opacity="0.84"/>
              <line x1="382" y1="961" x2="404" y2="963" stroke="#b45309" stroke-width="2.2" stroke-linecap="round" opacity="0.76"/>
              <line x1="382" y1="966" x2="404" y2="968" stroke="#d4a24a" stroke-width="2.0" stroke-linecap="round" opacity="0.72"/>
              <ellipse cx="380" cy="996" rx="28" ry="8" fill="url(#sh-shadow-ao)" opacity="0.72"/>
            </g>
            <!-- Grounded contact AO & leftward cast shadow from rising Fajr sun (815, 845) -->
            <polygon points="278,{gy - 12} 312,{gy - 10} 162,{gy + 16} 102,{gy + 10}" fill="#02050c" opacity="0.54"/>
            <ellipse cx="295" cy="{gy - 11}" rx="64" ry="12" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b50", 295, gy - 12, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3")}
          </g>"""

    tweens = "\n".join([
        build_vessel_buoyancy_tweens(
            "sh-b50-boat",
            t0,
            dur,
            waterline_lx=0.0,
            waterline_ly=16.0,
            heave_px=5.0,
            pitch_deg=1.4,
            period_s=2.85,
            sail_id="sh-b50-sail",
            reflection_id="sh-b50-refl",
            lantern_id="sh-b50-lan",
            shadow_id="sh-b50-hull-shadow",
        ),
        build_ripple_rings_tweens("sh-b50", t0, dur, count=2, ideal_step=2.20, max_scale=1.60),
        f'      tl.fromTo("#sh-b50-swell-0", {{ x: -12 }}, {{ x: 12, duration: {sw_step:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b50-swell-1", {{ x: 14 }}, {{ x: -14, duration: {sw_step:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.18:.2f});',
        f'      tl.fromTo("#sh-b50-swell-2", {{ x: -16 }}, {{ x: 16, duration: {sw_step:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.34:.2f});',
        *[
            f'      tl.fromTo("#sh-b50-shim-{i}", {{ x: -12, scaleX: 0.88, opacity: {max(0.10, sop * 0.48):.2f}, transformOrigin: "50% 50%" }}, {{ x: 14, scaleX: 1.16, opacity: {min(0.64, sop * 1.18):.2f}, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.14:.2f});'
            for i, (_, _, _, _, sop) in enumerate(shim_specs)
        ],
        gulls_tw,
        motes_tw,
        build_standing_gesture_tweens("sh-b50", t0, dur, gesture="dua", facing="right"),
    ])
    return markup, tweens


def build_beat_51_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 51 (candle_darkness): Carved pierced-filigree brass pedestal lamp, multi-zone flame, rising smoke wisps & chiaroscuro seeker."""
    gy = STAGE_GROUND_Y
    floor_y = 955.0
    lamp_cx = 575.0
    lamp_base_y = 1046.0
    f_step, f_reps = capped_cycle(dur, 0.86)
    g_step, g_reps = capped_cycle(dur, 1.85)
    sm_step, sm_reps = capped_cycle(dur, 2.75)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b51", t0, dur, seed=5151, count=14, x_min=380, x_max=760, y_min=520, y_max=910, palette=("#fffbeb", "#ffe5a3", "#fdba74"), rise=48.0
    )
    halos = [
        f'<circle id="sh-b51-halo-{i}" cx="{lamp_cx:.0f}" cy="756" r="{92 + i * 74}" fill="none" stroke="#ffe5a3" stroke-width="{1.5 - i * 0.25:.2f}" stroke-dasharray="{18 + i * 6} {12 + i * 4}" opacity="{0.42 - i * 0.11:.2f}"/>'
        for i in range(3)
    ]

    # Subtle coursed stone night chamber masonry lines (start low inside faded wall region)
    wall_courses: list[str] = []
    for row_i, wy in enumerate(range(480, 945, 76)):
        wall_courses.append(f'<line x1="0" y1="{wy}" x2="1080" y2="{wy}" stroke="#334155" stroke-width="0.9" opacity="0.18"/>')
        off = 44 if row_i % 2 == 0 else 98
        for wx in range(off, 1080, 128):
            wall_courses.append(f'<line x1="{wx}" y1="{wy - 76}" x2="{wx}" y2="{wy}" stroke="#273449" stroke-width="0.8" opacity="0.15"/>')

    # Perspective patterned stone floor tiles with inlaid diamond accents (y=955..1094)
    floor_lines: list[str] = [
        f'<line x1="0" y1="{fy}" x2="1080" y2="{fy}" stroke="#f4c465" stroke-width="0.9" opacity="{0.18 + idx * 0.04:.2f}"/>'
        for idx, fy in enumerate((984, 1018, 1054))
    ]
    for dx in range(-480, 560, 120):
        floor_lines.append(
            f'<line x1="{540 + dx}" y1="{floor_y:.1f}" x2="{540 + dx * 1.55:.1f}" y2="1094" stroke="#f4c465" stroke-width="0.85" opacity="0.16"/>'
        )
    diamonds = "".join(
        f'<polygon points="{dx},1000 {dx + 22},1010 {dx},1020 {dx - 22},1010" fill="none" stroke="#f4c465" stroke-width="0.8" opacity="0.16"/>'
        for dx in (210, 390, 575, 760, 930)
    )

    markup = f"""
          <!-- Beat 51: Single Light in the Deepest Night — carved brass pedestal lamp, multi-zone flame, smoke wisps & seeker shadow -->
          <g id="sh-beat-51" opacity="0">
            <defs>
              <linearGradient id="sh-b51-wall-fade" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#050811" stop-opacity="0"/>
                <stop offset="28%" stop-color="#050811" stop-opacity="0"/>
                <stop offset="56%" stop-color="#050811" stop-opacity="0.78"/>
                <stop offset="100%" stop-color="#050811" stop-opacity="0.98"/>
              </linearGradient>
              <radialGradient id="sh-b51-vig" cx="53%" cy="72%" r="54%">
                <stop offset="0%" stop-color="#050811" stop-opacity="0"/>
                <stop offset="58%" stop-color="#040710" stop-opacity="0.30"/>
                <stop offset="86%" stop-color="#020307" stop-opacity="0.58"/>
                <stop offset="100%" stop-color="#020307" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="sh-b51-wax" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#fef3c7"/>
                <stop offset="32%" stop-color="#f59e0b" stop-opacity="0.88"/>
                <stop offset="100%" stop-color="#78350f"/>
              </linearGradient>
            </defs>

            <!-- Quiet darkened stone sanctuary chamber dissolving seamlessly into starry night sky -->
            <rect x="0" y="0" width="1080" height="{floor_y:.1f}" fill="url(#sh-b51-wall-fade)"/>
            {"".join(wall_courses)}
            {build_islamic_arch_svg(lamp_cx, floor_y, 238, 530, stroke="#f4c465", fill="#070d19", stroke_width=1.6, opacity=0.30)}

            <!-- Warm expanding golden glow & concentric breathing halos radiating from candle flame -->
            <circle id="sh-b51-glow" cx="{lamp_cx:.0f}" cy="756" r="355" fill="url(#sh-gold-aura)" opacity="0.78"/>
            <circle cx="{lamp_cx:.0f}" cy="762" r="185" fill="url(#sh-ember-glow)" opacity="0.46"/>
            {"".join(halos)}

            <!-- Patterned stone chamber floor & warm expanding candle-light pool -->
            <rect x="0" y="{floor_y:.1f}" width="1080" height="{1094 - floor_y:.1f}" fill="#060a14" stroke="#f4c465" stroke-width="1.0" stroke-opacity="0.28"/>
            {"".join(floor_lines)}
            {diamonds}
            <ellipse id="sh-b51-floor-pool" cx="{lamp_cx - 20:.0f}" cy="1038" rx="300" ry="44" fill="url(#sh-gold-aura)" opacity="0.54"/>

            <!-- Gentle rising translucent smoke wisps curling softly above the candle flame -->
            <path id="sh-b51-smoke-0" d="M575 708 C562 674 590 644 574 606 C560 574 584 548 570 518"
                  fill="none" stroke="#e2e8f0" stroke-width="3.2" stroke-linecap="round" opacity="0.18"/>
            <path id="sh-b51-smoke-1" d="M579 712 C594 680 564 646 582 612 C594 586 572 560 584 532"
                  fill="none" stroke="#fde68a" stroke-width="2.0" stroke-linecap="round" opacity="0.14"/>

            <!-- Richly carved brass pedestal floor lamp with pierced filigree drum & beeswax pillar candle -->
            <ellipse cx="{lamp_cx:.0f}" cy="{lamp_base_y + 2:.1f}" rx="74" ry="12" fill="url(#sh-shadow-ao)" opacity="0.86"/>
            <!-- Dramatic subtle shadow cast LEFT from brass pedestal base away from flame/angle -->
            <polygon points="520,1046 595,1046 436,1078 368,1070" fill="#020308" opacity="0.48"/>
            <g>
              <!-- Stepped octagonal carved brass base plinth with bright rim highlights -->
              <polygon points="516,1046 634,1046 624,1032 526,1032" fill="#2b1e0a" stroke="#f4c465" stroke-width="1.5"/>
              <line x1="548" y1="1046" x2="552" y2="1032" stroke="#f4c465" stroke-width="1.0" opacity="0.54"/>
              <line x1="575" y1="1046" x2="575" y2="1032" stroke="#ffe5a3" stroke-width="1.0" opacity="0.62"/>
              <line x1="602" y1="1046" x2="598" y2="1032" stroke="#f4c465" stroke-width="1.0" opacity="0.54"/>
              <polygon points="530,1032 620,1032 606,1016 544,1016" fill="#3a280d" stroke="#ffe5a3" stroke-width="1.35"/>
              <ellipse cx="{lamp_cx:.0f}" cy="1016" rx="31" ry="6" fill="#5c3e12" stroke="#ffe5a3" stroke-width="1.2"/>

              <!-- Fluted lower brass shaft & lower turned knop bead -->
              <path d="M560 1016 L565 964 L585 964 L590 1016 Z" fill="#2e200b" stroke="#f4c465" stroke-width="1.3"/>
              <ellipse cx="{lamp_cx:.0f}" cy="962" rx="18" ry="6.5" fill="#784f15" stroke="#fff3c4" stroke-width="1.2"/>

              <!-- Pierced filigree carved brass lantern-drum body with warm internal amber shimmer -->
              <path d="M556 956 Q542 916 558 876 L592 876 Q608 916 594 956 Z" fill="#241808" stroke="#ffe5a3" stroke-width="1.5"/>
              <ellipse cx="{lamp_cx:.0f}" cy="916" rx="18" ry="30" fill="#78350f" opacity="0.34"/>
              <!-- Delicate diamond filigree lattice cutouts catching warm bounce light -->
              <path d="M561 886 L589 916 L561 946 M589 886 L561 916 L589 946" fill="none" stroke="#fde68a" stroke-width="1.1" opacity="0.62"/>
              <polygon points="575,894 585,916 575,938 565,916" fill="#fbbf24" fill-opacity="0.32" stroke="#fff3c4" stroke-width="0.9"/>
              <circle cx="575" cy="916" r="3.5" fill="#fef3c7" opacity="0.80"/>

              <!-- Upper turned knop collar, flared lotus stem & scalloped brass drip saucer -->
              <ellipse cx="{lamp_cx:.0f}" cy="874" rx="18" ry="6.0" fill="#784f15" stroke="#fff3c4" stroke-width="1.2"/>
              <path d="M564 868 L568 844 L582 844 L586 868 Z" fill="#3a280d" stroke="#f4c465" stroke-width="1.3"/>
              <path d="M527 838 Q575 858 623 838 Z" fill="#2d1f0a" stroke="#ffe5a3" stroke-width="1.5"/>
              <ellipse cx="{lamp_cx:.0f}" cy="838" rx="48" ry="10.5" fill="#4f3510" stroke="#fff3c4" stroke-width="1.5"/>
              <ellipse cx="{lamp_cx:.0f}" cy="838" rx="34" ry="6.5" fill="#78350f" opacity="0.68"/>

              <!-- Thick sculpted beeswax pillar candle with organic melted rim & wax drip tears -->
              <rect x="559" y="788" width="32" height="50" rx="3" fill="url(#sh-b51-wax)" stroke="#fde68a" stroke-width="1.1"/>
              <ellipse cx="{lamp_cx:.0f}" cy="788" rx="16" ry="4.5" fill="#fffbeb" stroke="#fde68a" stroke-width="0.9"/>
              <!-- Frozen amber wax drip trails down left & right sides -->
              <path d="M563 791 L563 812 C563 816 567 816 567 812 L567 792 Z" fill="#fef3c7" opacity="0.86"/>
              <path d="M582 791 L582 824 C582 828 586 828 586 824 L586 792 Z" fill="#fde68a" opacity="0.82"/>
              <line x1="{lamp_cx:.0f}" y1="780" x2="{lamp_cx:.0f}" y2="789" stroke="#1e293b" stroke-width="2.4" stroke-linecap="round"/>

              <!-- Multi-zone flickering teardrop candle flame -->
              <g id="sh-b51-flame">
                <path d="M575 724 C598 756 594 782 575 786 C556 782 552 756 575 724 Z" fill="#f97316" opacity="0.88"/>
                <path d="M575 738 C590 760 588 780 575 784 C562 780 560 760 575 738 Z" fill="#fde047" opacity="0.95"/>
                <path d="M575 754 C583 766 582 779 575 782 C568 779 567 766 575 754 Z" fill="#fffbeb"/>
              </g>
            </g>

            {motes_svg}

            <!-- Dramatic shadow vignette feathered seamlessly inside frame edges (zero hard cutoff) -->
            <rect x="0" y="0" width="1080" height="1094" fill="url(#sh-b51-vig)" pointer-events="none"/>

            <!-- Woven prayer mat border tucked under seated seeker's knees -->
            <polygon points="292,1054 446,1054 432,1072 270,1072" fill="#172033" stroke="#f4c465" stroke-width="1.2" opacity="0.86"/>
            <polygon points="300,1057 438,1057 426,1069 282,1069" fill="#0f2f34" stroke="#ffe5a3" stroke-width="0.7" opacity="0.72"/>

            <!-- Dramatic long shadow sweeping LEFT behind seated seeker away from candle flame + contact AO -->
            <polygon id="sh-b51-cast-shadow" points="334,1054 410,1054 144,1092 18,1084" fill="#020307" opacity="0.78"/>
            <ellipse cx="368" cy="{gy - 6}" rx="64" ry="12" fill="url(#sh-shadow-ao)" opacity="0.88"/>
{build_articulated_figure("sh-b51", 368, gy - 8, pose="kneeling", show_arms=True, scale=1.44, rim_color="#fdba74")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b51-flame", {{ scaleY: 0.88, scaleX: 0.94, skewX: -2.2, transformOrigin: "50% 100%" }}, {{ scaleY: 1.18, scaleX: 1.07, skewX: 2.8, transformOrigin: "50% 100%", duration: {f_step:.2f}, repeat: {f_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b51-glow", {{ scale: 0.92, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.15, opacity: 0.88, transformOrigin: "50% 50%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b51-floor-pool", {{ scaleX: 0.90, opacity: 0.38, transformOrigin: "50% 50%" }}, {{ scaleX: 1.14, opacity: 0.66, transformOrigin: "50% 50%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b51-smoke-0", {{ y: 12, x: -6, opacity: 0.08 }}, {{ y: -44, x: 10, opacity: 0.32, duration: {sm_step:.2f}, repeat: {sm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b51-smoke-1", {{ y: 18, x: 6, opacity: 0.06 }}, {{ y: -52, x: -12, opacity: 0.24, duration: {sm_step:.2f}, repeat: {sm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.42:.2f});',
        *[
            f'      tl.fromTo("#sh-b51-halo-{i}", {{ scale: 0.92, opacity: {0.36 - i * 0.09:.2f}, rotation: {-4 + i * 2}, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: {0.58 - i * 0.12:.2f}, rotation: {4 - i * 2}, transformOrigin: "50% 50%", duration: {g_step:.2f}, repeat: {g_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.18:.2f});'
            for i in range(3)
        ],
        build_shadow_pulse_tweens("sh-b51-cast-shadow", t0, dur, period_s=3.70, shift_x=4.5, min_opacity=0.60, max_opacity=0.84, skew_deg=2.4),
        build_kneeling_devotion_tweens("sh-b51", t0, dur, sway="recite", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_52_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 52 (eternal_horizon): Expansive twilight-to-dawn horizon, concentric glow arcs, cloud strata, reflective water/marble aisle & walker."""
    gy = STAGE_GROUND_Y
    hx, hy = 540.0, 818.0
    safe_dur = max(0.8, float(dur))
    b_step, b_reps = capped_cycle(safe_dur, 2.55)
    c_step, c_reps = capped_cycle(safe_dur, 3.80)
    w_step, w_reps = capped_cycle(safe_dur, 2.25)

    motes_svg, motes_tw = build_floating_motes(
        "sh-b52", t0, safe_dur, seed=5252, count=18, x_min=160, x_max=920, y_min=420, y_max=945, palette=("#fffbeb", "#ffe5a3", "#99f6e4"), rise=44.0
    )

    # Concentric soft radiant horizon glow arcs rising above the vanishing point (540, 818)
    arc_specs = [
        (145, 2.2, 0.56, "#fffbeb"),
        (225, 1.8, 0.42, "#ffe5a3"),
        (315, 1.5, 0.30, "#fde68a"),
        (420, 1.2, 0.22, "#99f6e4"),
        (535, 1.0, 0.14, "#ccfbf1"),
    ]
    glow_arcs = [
        f'<path id="sh-b52-arc-{i}" d="M{hx - r:.1f} {hy:.1f} A{r:.1f} {r:.1f} 0 0 1 {hx + r:.1f} {hy:.1f}" '
        f'fill="none" stroke="{col}" stroke-width="{sw}" opacity="{op}"/>'
        for i, (r, sw, op, col) in enumerate(arc_specs)
    ]

    # Calm horizontal horizon water glints tapering toward the viewer along the mirror reflection aisle
    shim_specs = [
        (540, 834, 48, 1.5, 0.62),
        (540, 848, 66, 1.7, 0.48),
        (526, 864, 58, 1.6, 0.40),
        (556, 874, 52, 1.6, 0.38),
        (540, 892, 96, 2.0, 0.32),
        (518, 914, 84, 2.1, 0.26),
        (562, 926, 78, 2.0, 0.24),
        (540, 944, 132, 2.3, 0.22),
    ]
    shimmers = [
        f'<ellipse id="sh-b52-shim-{i}" cx="{sx}" cy="{sy}" rx="{srx}" ry="{sry}" '
        f'fill="{"#fffbeb" if i < 2 else "#ffe5a3" if i < 6 else "#fdba74"}" opacity="{sop}"/>'
        for i, (sx, sy, srx, sry, sop) in enumerate(shim_specs)
    ]

    # Subtle perspective marble terrace paving seams converging smoothly to the central vanishing horizon
    tile_lines = [
        f'<line x1="0" y1="{fy}" x2="1080" y2="{fy}" stroke="#f4c465" stroke-width="0.9" opacity="{0.14 + idx * 0.04:.2f}"/>'
        for idx, fy in enumerate((984, 1018, 1054))
    ]
    for dx in (-460, -320, -180, -68, 68, 180, 320, 460):
        tile_lines.append(
            f'<line x1="{hx + dx * 0.56:.1f}" y1="956" x2="{hx + dx * 1.48:.1f}" y2="1094" stroke="#f4c465" stroke-width="0.85" opacity="0.16"/>'
        )

    markup = f"""
          <!-- Beat 52: Eternal Luminous Horizon — twilight-to-dawn sky, concentric glow arcs, reflective sea/marble aisle & traveler -->
          <g id="sh-beat-52" opacity="0" data-pace="{pace}">
            <defs>
              <linearGradient id="sh-b52-sky-wash" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#0b1528" stop-opacity="0"/>
                <stop offset="38%" stop-color="#15243e" stop-opacity="0.34"/>
                <stop offset="72%" stop-color="#312e47" stop-opacity="0.54"/>
                <stop offset="92%" stop-color="#7c4a38" stop-opacity="0.46"/>
                <stop offset="100%" stop-color="#fde68a" stop-opacity="0.36"/>
              </linearGradient>
              <radialGradient id="sh-b52-sun-disc" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#fffbeb" stop-opacity="0.96"/>
                <stop offset="38%" stop-color="#ffe5a3" stop-opacity="0.62"/>
                <stop offset="72%" stop-color="#fdba74" stop-opacity="0.22"/>
                <stop offset="100%" stop-color="#fdba74" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="sh-b52-water" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#293f5d"/>
                <stop offset="34%" stop-color="#12263f"/>
                <stop offset="100%" stop-color="#050b17"/>
              </linearGradient>
              <linearGradient id="sh-b52-terrace" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#131f33"/>
                <stop offset="100%" stop-color="#040812"/>
              </linearGradient>
            </defs>

            <!-- Expansive twilight-to-dawn sky gradient fading transparently at top -->
            <rect x="0" y="0" width="1080" height="{hy + 8:.1f}" fill="url(#sh-b52-sky-wash)"/>

            <!-- Radiant dawn horizon core & concentric celestial glow arcs -->
            <circle id="sh-b52-sun" cx="{hx:.0f}" cy="{hy:.0f}" r="335" fill="url(#sh-gold-aura)" opacity="0.72"/>
            <circle cx="{hx:.0f}" cy="{hy:.0f}" r="165" fill="url(#sh-b52-sun-disc)" opacity="0.82"/>
            <circle cx="{hx:.0f}" cy="{hy:.0f}" r="66" fill="#fffbeb" opacity="0.54"/>
            {"".join(glow_arcs)}

            <!-- Feathered volumetric dawn shafts starting cleanly at y=0 (zero feGaussianBlur) -->
            <polygon id="sh-b52-ray-0" points="425,0 655,0 795,880 285,880" fill="url(#sh-ray-soft-gold)" opacity="0.34"/>
            <polygon id="sh-b52-ray-1" points="295,0 445,0 420,860 175,860" fill="url(#sh-ray-soft-teal)" opacity="0.18"/>
            <polygon id="sh-b52-ray-2" points="635,0 785,0 905,860 660,860" fill="url(#sh-ray-soft-gold)" opacity="0.22"/>

            <!-- Layered luminous dawn cloud bands with warm sunlit lower rim edges -->
            <g id="sh-b52-cloud-0">
              <path d="M-40 606 Q85 574 220 596 Q315 582 395 612 L-40 622 Z" fill="#1b263d" opacity="0.74"/>
              <path d="M-20 622 Q185 616 395 612" fill="none" stroke="#fde68a" stroke-width="1.4" opacity="0.52"/>
              <path d="M715 588 Q815 556 940 578 Q1030 564 1120 594 L1120 604 L715 600 Z" fill="#1b263d" opacity="0.74"/>
              <path d="M715 600 Q910 596 1110 604" fill="none" stroke="#fde68a" stroke-width="1.4" opacity="0.52"/>
            </g>
            <g id="sh-b52-cloud-1">
              <path d="M25 696 Q145 668 275 688 Q365 674 440 704 L25 710 Z" fill="#232c44" opacity="0.62"/>
              <path d="M25 710 Q235 706 440 704" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.58"/>
              <path d="M640 698 Q750 672 870 690 Q968 676 1085 704 L1085 712 L640 708 Z" fill="#232c44" opacity="0.62"/>
              <path d="M640 708 Q860 706 1080 712" fill="none" stroke="#ffe5a3" stroke-width="1.3" opacity="0.58"/>
            </g>

            <!-- Delicate distant twin mountain silhouettes framing the luminous horizon pass -->
            <path d="M-10 826 L-10 762 Q95 734 205 772 Q305 802 412 818 L412 826 Z" fill="#131c2e" opacity="0.82"/>
            <path d="M205 772 Q305 802 412 818" fill="none" stroke="#fdba74" stroke-width="1.3" opacity="0.56"/>
            <path d="M668 826 L668 818 Q778 800 882 768 Q992 730 1090 758 L1090 826 Z" fill="#131c2e" opacity="0.82"/>
            <path d="M668 818 Q778 800 882 768" fill="none" stroke="#fdba74" stroke-width="1.3" opacity="0.56"/>

            <!-- Calm reflective twilight water band & widening golden mirror path -->
            <rect x="-10" y="822" width="1100" height="136" fill="url(#sh-b52-water)"/>
            <line x1="0" y1="822" x2="1080" y2="822" stroke="#ffe5a3" stroke-width="1.6" opacity="0.72"/>
            <polygon points="482,822 598,822 760,958 320,958" fill="url(#sh-reflection-fade)" opacity="0.78"/>
            {"".join(shimmers)}

            <!-- Expansive polished marble terrace & central luminous mirror aisle -->
            <rect x="-10" y="956" width="1100" height="138" fill="url(#sh-b52-terrace)" stroke="#f4c465" stroke-width="1.1" stroke-opacity="0.38"/>
            {"".join(tile_lines)}
            <polygon points="320,956 760,956 890,1094 190,1094" fill="url(#sh-reflection-fade)" opacity="0.38"/>
            <ellipse id="sh-b52-floor-glow" cx="{hx:.0f}" cy="968" rx="295" ry="26" fill="url(#sh-gold-aura)" opacity="0.46"/>

            <!-- Grounded low flanking terrace parapet corner piers (framing depth without obscuring the open horizon) -->
            <g>
              <ellipse cx="96" cy="962" rx="64" ry="9" fill="url(#sh-shadow-ao)" opacity="0.78"/>
              <rect x="44" y="892" width="104" height="68" fill="#0d1727" stroke="#475569" stroke-width="1.2"/>
              <line x1="148" y1="892" x2="148" y2="960" stroke="#ffe5a3" stroke-width="1.6" opacity="0.62"/>
              <polygon points="36,892 156,892 148,880 44,880" fill="#182438" stroke="#f4c465" stroke-width="1.0"/>
            </g>
            <g>
              <ellipse cx="984" cy="962" rx="64" ry="9" fill="url(#sh-shadow-ao)" opacity="0.78"/>
              <rect x="932" y="892" width="104" height="68" fill="#0d1727" stroke="#475569" stroke-width="1.2"/>
              <line x1="932" y1="892" x2="932" y2="960" stroke="#ffe5a3" stroke-width="1.6" opacity="0.62"/>
              <polygon points="924,892 1044,892 1036,880 932,880" fill="#182438" stroke="#f4c465" stroke-width="1.0"/>
            </g>

            {motes_svg}

            <!-- Full-stride lantern traveler grounded cleanly along the reflective eternal terrace -->
            <g id="sh-b52-walk-wrap">
              <ellipse cx="385" cy="{gy - 3}" rx="72" ry="12" fill="url(#sh-shadow-ao)" opacity="0.86"/>
              <ellipse cx="425" cy="{gy - 2}" rx="96" ry="18" fill="url(#sh-gold-aura)" opacity="0.34"/>
{build_articulated_figure("sh-b52", 385, gy - 4, pose="walking", carry_lantern=True, scale=1.40, rim_color="#fff3c4")}
            </g>
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b52-sun", {{ scale: 0.92, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.14, opacity: 0.88, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b52-floor-glow", {{ scaleX: 0.90, opacity: 0.34, transformOrigin: "50% 50%" }}, {{ scaleX: 1.12, opacity: 0.58, transformOrigin: "50% 50%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b52-ray-0", {{ opacity: 0.24 }}, {{ opacity: 0.44, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b52-ray-1", {{ opacity: 0.12, x: -6 }}, {{ opacity: 0.26, x: 6, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.30:.2f});',
        f'      tl.fromTo("#sh-b52-ray-2", {{ opacity: 0.14, x: 6 }}, {{ opacity: 0.30, x: -6, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.45:.2f});',
        *[
            f'      tl.fromTo("#sh-b52-arc-{i}", {{ scale: 0.96, opacity: {op * 0.68:.2f}, transformOrigin: "50% 100%" }}, {{ scale: 1.05, opacity: {min(0.88, op * 1.24):.2f}, transformOrigin: "50% 100%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.16:.2f});'
            for i, (_, _, op, _) in enumerate(arc_specs)
        ],
        f'      tl.fromTo("#sh-b52-cloud-0", {{ x: -12 }}, {{ x: 14, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b52-cloud-1", {{ x: 14 }}, {{ x: -14, duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + 0.35:.2f});',
        *[
            f'      tl.fromTo("#sh-b52-shim-{i}", {{ x: -10, scaleX: 0.90, opacity: {max(0.10, sop * 0.50):.2f}, transformOrigin: "50% 50%" }}, {{ x: 12, scaleX: 1.14, opacity: {min(0.76, sop * 1.22):.2f}, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.14:.2f});'
            for i, (_, _, _, _, sop) in enumerate(shim_specs)
        ],
        build_walking_kinematics_tweens("sh-b52", t0, safe_dur, pace=pace, wrap_id="sh-b52-walk-wrap", start_x=-16, end_x=145, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens
