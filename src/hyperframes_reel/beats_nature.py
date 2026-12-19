"""Nine intricately detailed Nature & Cosmos panoramic scenes (Beats 13-21).

- Beat 13 (flowing_rivers): Jannah terraced emerald banks, 3 shimmering rivers, weeping willow boughs, glowing sparkles & standing traveler
- Beat 14 (storm_clearing): Parting dark storm clouds, dramatic golden sunbeam breaking through, lightning glint, clearing valley & resolute traveler
- Beat 15 (cosmos_heavens): Deep Milky Way band, 3 concentric orbital astrolabe rings, crescent + ringed planet, 30 twinkling stars & stargazer
- Beat 16 (cloud_summits): 3 jagged sunlit alpine ridges piercing a billowing sea of clouds, golden peak rim-light, 5 eagles & summit traveler
- Beat 17 (autumn_dusk): Waning crimson-amber dusk sun, gnarled autumn tree, 24 drifting golden-copper leaves over twilight path & traveler
- Beat 18 (spring_meadow): Swaying wildflowers & golden wheat stalks, morning dew mist, 18 glowing pollen motes & kneeling traveler
- Beat 19 (waterfall_sanctuary): Layered rocky cliffs, multi-stream luminous waterfall, mist basin with 4 expanding ripples, hanging vines & traveler
- Beat 20 (cedar_forest): Towering cathedral cedar trunks, 4 dappled golden sunbeams piercing foliage, 22 forest motes & walking traveler
- Beat 21 (rainbow_horizon): Soft post-rain sky with luminous golden-teal atmospheric arc, glistening wet valley, clearing clouds & 5 soaring doves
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
    build_spray_burst_tweens,
    build_standing_gesture_tweens,
    build_walking_kinematics_tweens,
    capped_cycle,
)
from src.hyperframes_reel.scenery import (
    build_flapping_birds_svg_and_tweens,
    build_foliage_puff_path,
)


def _finite_repeat(window_dur: float, half_cycle_dur: float) -> int:
    if half_cycle_dur <= 0 or window_dur <= half_cycle_dur:
        return 0
    return max(0, math.floor(window_dur / half_cycle_dur) - 1)


def _capped_cycle(window_dur: float, ideal_step: float) -> tuple[float, int]:
    safe_win = max(0.20, float(window_dur))
    step = min(ideal_step, safe_win)
    return round(step, 2), _finite_repeat(safe_win, step)


def build_beat_13_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 13 (flowing_rivers): Terraced emerald Jannah valley with 3 shimmering rivers & willow boughs."""
    rng = random.Random(1313)
    gy = STAGE_GROUND_Y
    sparkles_svg: list[str] = []
    sparkles_tw: list[str] = []
    for i in range(22):
        cx = rng.randint(120, 960)
        cy = rng.randint(865, gy + 8)
        r = round(rng.uniform(1.6, 4.2), 1)
        fill = "#fffbeb" if i % 3 == 0 else "#99f6e4"
        sparkles_svg.append(f'<circle id="sh-b13-sp-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="0.58"/>')
        step, reps = _capped_cycle(dur, 1.35 + (i % 4) * 0.25)
        sparkles_tw.append(
            f'      tl.fromTo("#sh-b13-sp-{i}", {{ opacity: 0.18, x: -12 }}, {{ opacity: 0.94, x: 18, duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.12:.2f});'
        )

    boughs = [
        f'<path id="sh-b13-willow-{j}" d="M{140 + j * 18} 320 Q{120 + j * 22} 540 {155 + j * 16} 760" fill="none" stroke="#0d2926" stroke-width="{6 - j % 2}" opacity="0.86" stroke-linecap="round"/>'
        for j in range(5)
    ]

    markup = f"""
          <!-- Beat 13: Flowing Rivers of Paradise — terraced emerald banks, 3 serpentine rivers, willow boughs & sparkles -->
          <g id="sh-beat-13" opacity="0">
            <ellipse cx="540" cy="790" rx="440" ry="200" fill="url(#sh-dome-glow)" opacity="0.56"/>
            <path d="M0 1094 L0 855 Q240 805 510 850 T1080 825 L1080 1094 Z" fill="#0c2627" opacity="0.88"/>
            <path d="M0 1094 L0 905 Q320 865 640 912 T1080 890 L1080 1094 Z" fill="#091d22" opacity="0.92"/>
            <!-- 3 shimmering winding rivers -->
            <path id="sh-b13-river-0" d="M-40 935 Q240 892 520 938 T1120 915" fill="none" stroke="#5eead4" stroke-width="18" opacity="0.28" filter="url(#sh-bokeh-blur)"/>
            <path id="sh-b13-river-1" d="M-40 978 Q280 940 580 984 T1120 962" fill="none" stroke="#99f6e4" stroke-width="12" opacity="0.46"/>
            <path id="sh-b13-river-2" d="M-40 1022 Q320 990 640 1026 T1120 1008" fill="none" stroke="#ffe5a3" stroke-width="5" opacity="0.36"/>
            <!-- Overhanging weeping willow boughs -->
            <path d="M0 240 Q180 280 265 440 Q135 410 0 430 Z" fill="#071b1c" opacity="0.90"/>
            {"".join(boughs)}
            <ellipse id="sh-b13-mist" cx="540" cy="960" rx="420" ry="52" fill="#99f6e4" opacity="0.14" filter="url(#sh-canopy-blur)"/>
            {"".join(sparkles_svg)}
{build_articulated_figure("sh-b13", 730, gy - 14, pose="standing", show_arms=True, scale=1.48, rim_color="#99f6e4", facing="left")}
          </g>"""

    r_step, r_reps = _capped_cycle(dur, 2.20)
    w_step, w_reps = _capped_cycle(dur, 2.75)
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b13-river-1", {{ x: -24, opacity: 0.34 }}, {{ x: 24, opacity: 0.62, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b13-river-2", {{ x: 18 }}, {{ x: -22, duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b13-mist", {{ scaleX: 0.92, opacity: 0.10, transformOrigin: "50% 50%" }}, {{ scaleX: 1.08, opacity: 0.22, transformOrigin: "50% 50%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *[
            f'      tl.fromTo("#sh-b13-willow-{j}", {{ rotation: -2.2, transformOrigin: "50% 0%" }}, {{ rotation: 2.6, transformOrigin: "50% 0%", duration: {w_step:.2f}, repeat: {w_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + j * 0.1:.2f});'
            for j in range(5)
        ],
        *sparkles_tw,
    ])
    return markup, tweens


def build_beat_14_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 14 (storm_clearing): Parting storm clouds with golden breakthrough sunbeam ("With hardship comes ease")."""
    gy = STAGE_GROUND_Y
    rng = random.Random(1414)
    rain_lines = [
        f'<line id="sh-b14-rain-{i}" x1="{rx}" y1="{ry}" x2="{rx - 14}" y2="{ry + 62}" stroke="#94a3b8" stroke-width="1.3" opacity="0.28"/>'
        for i, (rx, ry) in enumerate((rng.randint(60, 290), rng.randint(240, 740)) for _ in range(10))
    ]
    motes_svg = [
        f'<circle id="sh-b14-mote-{i}" cx="{rng.randint(360, 720)}" cy="{rng.randint(320, gy - 30)}" r="{round(rng.uniform(2.0, 4.8), 1)}" fill="#fff3c4" opacity="0.65"/>'
        for i in range(16)
    ]

    markup = f"""
          <!-- Beat 14: Storm Clearing Into Light — parting thunderclouds, breakthrough sunbeam & resolute traveler -->
          <g id="sh-beat-14" opacity="0">
            <circle id="sh-b14-sun-halo" cx="540" cy="240" r="260" fill="url(#sh-gold-aura)" opacity="0.72"/>
            <polygon id="sh-b14-beam-main" points="455,140 625,140 850,1094 230,1094" fill="url(#sh-beam-grad)" opacity="0.64" filter="url(#sh-bokeh-blur)"/>
            <polygon id="sh-b14-beam-core" points="505,140 575,140 680,1094 400,1094" fill="#fffbeb" opacity="0.24" filter="url(#sh-soft-blur)"/>
            <!-- Parting storm cloud banks on left & right -->
            <g id="sh-b14-clouds-l">
              <ellipse cx="180" cy="255" rx="260" ry="95" fill="#0b1324" opacity="0.92"/>
              <ellipse cx="265" cy="310" rx="185" ry="64" fill="#132038" opacity="0.86"/>
              {"".join(rain_lines)}
            </g>
            <g id="sh-b14-clouds-r">
              <ellipse cx="905" cy="260" rx="255" ry="92" fill="#0b1324" opacity="0.92"/>
              <ellipse cx="810" cy="315" rx="180" ry="62" fill="#132038" opacity="0.86"/>
            </g>
            <path d="M0 1094 L0 950 Q260 910 540 965 Q820 910 1080 950 L1080 1094 Z" fill="#070e1b" opacity="0.94"/>
            {"".join(motes_svg)}
{build_articulated_figure("sh-b14", 540, gy, pose="standing", show_arms=True, scale=1.55, rim_color="#ffe5a3")}
          </g>"""

    c_step, c_reps = _capped_cycle(dur, 2.80)
    b_step, b_reps = _capped_cycle(dur, 2.20)
    mote_tw = [
        f'      tl.fromTo("#sh-b14-mote-{i}", {{ y: 20, opacity: 0.25 }}, {{ y: -68, opacity: 0.92, duration: {_capped_cycle(dur, 1.8 + (i % 4) * 0.3)[0]:.2f}, repeat: {_capped_cycle(dur, 1.8 + (i % 4) * 0.3)[1]}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.14:.2f});'
        for i in range(16)
    ]
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b14-clouds-l", {{ x: 40 }}, {{ x: -55, duration: {dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b14-clouds-r", {{ x: -40 }}, {{ x: 55, duration: {dur:.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b14-beam-main", {{ scaleX: 0.72, opacity: 0.36, transformOrigin: "50% 0%" }}, {{ scaleX: 1.12, opacity: 0.80, transformOrigin: "50% 0%", duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b14-sun-halo", {{ scale: 0.82, opacity: 0.45, transformOrigin: "50% 50%" }}, {{ scale: 1.18, opacity: 0.88, transformOrigin: "50% 50%", duration: {c_step:.2f}, repeat: {c_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *mote_tw,
    ])
    return markup, tweens


def build_beat_15_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 15 (cosmos_heavens): Deep Milky Way celestial sphere, 3 orbital astrolabe rings & stargazer."""
    rng = random.Random(1515)
    gy = STAGE_GROUND_Y
    stars_svg = []
    stars_tw = []
    for i in range(30):
        cx = rng.randint(60, 1020)
        cy = rng.randint(60, 820)
        r = round(rng.uniform(1.2, 3.4), 1)
        fill = "#ffe5a3" if i % 4 == 0 else ("#bae6fd" if i % 3 == 0 else "#ffffff")
        stars_svg.append(f'<circle id="sh-b15-star-{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="0.72"/>')
        step, reps = _capped_cycle(dur, 1.2 + (i % 5) * 0.25)
        stars_tw.append(
            f'      tl.fromTo("#sh-b15-star-{i}", {{ opacity: 0.25, scale: 0.75, transformOrigin: "50% 50%" }}, {{ opacity: 1.0, scale: 1.25, transformOrigin: "50% 50%", duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 6) * 0.12:.2f});'
        )

    markup = f"""
          <!-- Beat 15: Signs in the Heavens — Milky Way nebula, 3 rotating celestial orbital rings, ringed planet & stargazer -->
          <g id="sh-beat-15" opacity="0">
            <path d="M-60 640 Q420 420 1140 160" fill="none" stroke="#93c5fd" stroke-width="190" opacity="0.065" filter="url(#sh-canopy-blur)"/>
            <path d="M-60 660 Q430 430 1140 180" fill="none" stroke="#ffe5a3" stroke-width="75" opacity="0.055" filter="url(#sh-canopy-blur)"/>
            <!-- Sacred celestial orbital astrolabe rings -->
            <g transform="translate(540, 440)">
              <g id="sh-b15-orbit-outer">
                <circle cx="0" cy="0" r="285" fill="none" stroke="#93c5fd" stroke-width="1.3" stroke-dasharray="14 10" opacity="0.34"/>
              </g>
              <g id="sh-b15-orbit-mid">
                <circle cx="0" cy="0" r="215" fill="none" stroke="#f4c465" stroke-width="1.6" stroke-dasharray="24 14 4 14" opacity="0.44"/>
              </g>
              <g id="sh-b15-orbit-inner">
                <circle cx="0" cy="0" r="140" fill="none" stroke="#5eead4" stroke-width="1.4" stroke-dasharray="8 12" opacity="0.48"/>
              </g>
            </g>
            <!-- Ringed celestial planet & luminous crescent -->
            <g id="sh-b15-planet" transform="translate(300, 270) rotate(-18)">
              <ellipse cx="0" cy="0" rx="54" ry="13" fill="none" stroke="#ffe5a3" stroke-width="2.0" opacity="0.64"/>
              <circle cx="0" cy="0" r="22" fill="#1e293b" stroke="#ffe5a3" stroke-width="1.6"/>
            </g>
            <path d="M790 210 A42 42 0 1 0 790 294 A32 32 0 1 1 790 210 Z" fill="#fffbeb" opacity="0.88"/>
            {"".join(stars_svg)}
            <path d="M0 1094 L0 985 Q270 948 540 976 Q810 948 1080 985 L1080 1094 Z" fill="#050a14"/>
{build_articulated_figure("sh-b15", 540, gy - 4, pose="standing", show_arms=True, scale=1.48, rim_color="#bae6fd")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b15-orbit-outer", {{ rotation: 0, transformOrigin: "50% 50%" }}, {{ rotation: 48, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b15-orbit-mid", {{ rotation: 0, transformOrigin: "50% 50%" }}, {{ rotation: -65, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b15-orbit-inner", {{ rotation: 0, transformOrigin: "50% 50%" }}, {{ rotation: 90, transformOrigin: "50% 50%", duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b15-head", {{ rotation: -4.0, transformOrigin: "50% 100%" }}, {{ rotation: -14.0, transformOrigin: "50% 100%", duration: {min(2.0, dur * 0.5):.2f}, ease: "power2.out", immediateRender: false }}, {t0:.2f});',
        *stars_tw,
    ])
    return markup, tweens


def build_beat_16_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 16 (cloud_summits): Faceted dark-slate alpine peaks rising above a volumetric multi-tier sea of dawn clouds."""
    gy = STAGE_GROUND_Y
    ledge_y = gy - 115
    eagle_specs = [
        (215 + i * 148, 285 + (i % 3) * 42, 1.02 + (i % 2) * 0.16, 62, -26, 0.34 + i * 0.02)
        for i in range(5)
    ]
    eagles_svg, eagles_tw = build_flapping_birds_svg_and_tweens(
        "sh-b16", t0, dur, specs=eagle_specs, wing_color="#ffe5a3", opacity=0.88
    )
    motes_svg, motes_tw = build_floating_motes(
        "sh-b16", t0, dur, seed=1616, count=14, x_min=160, x_max=960, y_min=220, y_max=910,
        palette=("#fffbeb", "#ffe5a3", "#cbd5e1"), rise=42.0,
    )

    markup = f"""
          <!-- Beat 16: Mountain Summits Above Clouds — zenith dawn shaft, faceted slate peaks, multi-tier volumetric cloud sea & grounded summit ledge -->
          <g id="sh-beat-16" opacity="0">
            <!-- Upper-right dawn key-light aura & feathered zenith #sh-ray-soft-gold shaft from y=0 -->
            <ellipse cx="745" cy="300" rx="460" ry="265" fill="url(#sh-gold-aura)" opacity="0.46"/>
            <polygon points="520,0 960,0 845,1094 185,1094" fill="url(#sh-ray-soft-gold)" opacity="0.16"/>
            <polygon id="sh-b16-ray-main" points="610,0 845,0 715,1094 405,1094" fill="url(#sh-ray-soft-gold)" opacity="0.28"/>
            <polygon points="695,0 770,0 620,1094 495,1094" fill="url(#sh-ray-soft-gold)" opacity="0.20"/>

            <!-- Distant hazy high-altitude alpine range (low contrast aerial perspective) -->
            <g opacity="0.62">
              <path d="M-40 940 L-40 725 L105 645 L245 710 L420 585 L615 685 L790 560 L965 655 L1120 605 L1120 940 Z" fill="#0b1629"/>
              <path d="M420 585 L495 628 M790 560 L875 608 M105 645 L168 676" fill="none" stroke="#fde68a" stroke-width="1.2" opacity="0.24" stroke-linecap="round"/>
            </g>

            <!-- Sculpted dark-slate alpine peaks emerging above clouds (single key light from upper-right) -->
            <g id="sh-b16-peaks">
              <!-- Far-left sentinel peak (185, 558) -->
              <path d="M-40 940 L-40 775 L185 558 L355 668 L545 435 L685 608 L785 512 L965 612 L1120 715 L1120 940 Z" fill="#0b172b"/>
              <!-- Shadowed western slopes (cool deep indigo-slate) -->
              <polygon points="185,558 55,790 198,810" fill="#081120" opacity="0.92"/>
              <polygon points="355,668 255,815 365,830" fill="#091324" opacity="0.88"/>
              <polygon points="545,435 375,785 520,825" fill="#07101e" opacity="0.94"/>
              <polygon points="785,512 668,780 775,810" fill="#091426" opacity="0.90"/>
              <polygon points="965,612 872,795 958,820" fill="#0a1628" opacity="0.86"/>
              <!-- Sunlit eastern rock facets (upper-right key light) -->
              <polygon points="185,558 298,742 198,810" fill="#1c304f" opacity="0.86"/>
              <polygon points="185,558 252,664 214,688" fill="#415f85" opacity="0.54"/>
              <polygon points="355,668 430,762 365,830" fill="#1c3150" opacity="0.78"/>
              <polygon points="545,435 668,712 520,825" fill="#1d3354" opacity="0.90"/>
              <polygon points="545,435 628,608 558,638" fill="#3a5980" opacity="0.72"/>
              <polygon points="545,435 595,532 552,542" fill="#fde68a" opacity="0.30"/>
              <polygon points="785,512 908,735 775,810" fill="#213a5e" opacity="0.90"/>
              <polygon points="785,512 862,638 796,658" fill="#4a6b94" opacity="0.62"/>
              <polygon points="785,512 830,584 794,592" fill="#fde68a" opacity="0.36"/>
              <polygon points="965,612 1082,768 958,820" fill="#223b5e" opacity="0.84"/>
              <!-- Subtle sunlit ridge catchlight lines & snow couloirs -->
              <path d="M545 435 L668 712 M545 435 L520 825" fill="none" stroke="#fde68a" stroke-width="1.6" opacity="0.56" stroke-linecap="round"/>
              <path d="M545 435 L605 552 L578 608 L632 690" fill="none" stroke="#fef3c7" stroke-width="1.1" opacity="0.38" stroke-linecap="round"/>
              <path d="M785 512 L908 735 M785 512 L775 810" fill="none" stroke="#fde68a" stroke-width="1.7" opacity="0.62" stroke-linecap="round"/>
              <path d="M185 558 L298 742 M355 668 L428 758 M965 612 L1076 756" fill="none" stroke="#fde68a" stroke-width="1.3" opacity="0.42" stroke-linecap="round"/>
              <path d="M545 435 L375 785 M185 558 L55 790 M785 512 L668 780" fill="none" stroke="#64748b" stroke-width="1.0" opacity="0.28" stroke-linecap="round"/>
            </g>

            <!-- Tier 1: Far billowing dawn cloud deck (cool indigo bases + soft golden sunlit top crests) -->
            <g id="sh-b16-cloud-far">
              <path d="M-80 835 C-25 760 65 735 145 758 C205 702 315 696 385 748 C465 700 578 698 652 746 C730 688 855 685 935 738 C1005 700 1095 718 1160 768 L1160 890 L-80 890 Z" fill="#12223a" opacity="0.88"/>
              <path d="M-60 792 C-5 748 75 732 145 758 C210 706 312 702 385 748 C462 704 574 702 652 746 C734 694 852 690 935 738 C1005 704 1088 720 1150 762 C1085 742 1002 748 935 772 C850 732 732 736 652 778 C572 742 462 744 385 780 C310 742 208 746 145 786 C70 764 0 774 -60 792 Z" fill="#314b70" opacity="0.62"/>
              <path d="M180 718 C236 694 316 696 380 738 M442 714 C508 692 586 698 648 738 M712 704 C786 680 872 688 935 732 M992 712 C1045 698 1095 708 1138 742" fill="none" stroke="#fde68a" stroke-width="2.4" opacity="0.44" stroke-linecap="round"/>
              <ellipse cx="775" cy="738" rx="225" ry="34" fill="#ffe5a3" opacity="0.14" filter="url(#sh-canopy-blur)"/>
            </g>

            <!-- Tier 2: Mid volumetric sea of clouds (deep cool indigo underside, sculpted slate domes, warm champagne sunlit crests) -->
            <g id="sh-b16-cloud-mid">
              <!-- Cool shadowed indigo cloud base sheet -->
              <path d="M-90 948 C-20 848 75 812 165 836 C248 765 372 762 448 818 C525 752 668 748 752 812 C832 748 962 746 1042 810 C1095 784 1142 802 1185 838 L1185 985 L-90 985 Z" fill="#0d192e" opacity="0.96"/>
              <!-- Mid-body slate-blue volumetric cloud domes -->
              <path d="M-60 912 C2 838 88 816 165 842 C245 776 362 774 438 824 C518 764 656 760 742 818 C824 762 948 760 1028 818 C1082 794 1130 808 1170 840 C1085 844 1018 872 938 866 C856 858 796 892 710 882 C628 872 560 896 472 886 C388 876 322 900 236 890 C150 880 78 908 -60 912 Z" fill="#1e3454" opacity="0.90"/>
              <!-- Sunlit upper-right cream-gold cloud crown bevels -->
              <path d="M242 794 C298 764 378 770 436 816 C388 796 318 796 268 814 Z" fill="#f6dca0" opacity="0.34"/>
              <path d="M518 776 C590 748 678 756 740 810 C686 782 602 782 544 804 Z" fill="#ffe5a3" opacity="0.44"/>
              <path d="M812 772 C886 746 972 756 1028 808 C976 782 896 782 840 802 Z" fill="#fef3c7" opacity="0.48"/>
              <path d="M56 838 C98 816 142 818 176 838 C140 830 98 830 56 838 Z" fill="#fde68a" opacity="0.24"/>
              <!-- Fine sunlit rim strokes tracing volumetric cumulus tops -->
              <path d="M240 790 C298 760 380 766 438 814 M516 774 C590 744 680 752 742 808 M810 770 C888 742 974 752 1030 808" fill="none" stroke="#fff3c4" stroke-width="2.0" opacity="0.62" stroke-linecap="round"/>
              <!-- Cool internal underside crease contours -->
              <path d="M120 886 Q215 866 312 892 M408 874 Q518 852 622 878 M708 878 Q812 856 916 882" fill="none" stroke="#081222" stroke-width="2.2" opacity="0.58" stroke-linecap="round"/>
            </g>

            <!-- Tier 3: Delicate foreground mist wisps lapping the summit ledge flanks -->
            <g id="sh-b16-cloud-fore" opacity="0.82">
              <ellipse cx="195" cy="932" rx="220" ry="38" fill="#cbd5e1" opacity="0.14" filter="url(#sh-canopy-blur)"/>
              <ellipse cx="890" cy="924" rx="235" ry="40" fill="#ffe5a3" opacity="0.15" filter="url(#sh-canopy-blur)"/>
              <path d="M-40 946 Q140 906 320 942 T430 950" fill="none" stroke="#94a3b8" stroke-width="1.4" opacity="0.22" stroke-linecap="round"/>
              <path d="M665 948 Q825 904 1085 940" fill="none" stroke="#fde68a" stroke-width="1.5" opacity="0.26" stroke-linecap="round"/>
            </g>

            <!-- Grounded sculpted alpine summit promontory with flat landing ledge at y=ledge_y (949) -->
            <g id="sh-b16-summit-ledge">
              <path d="M0 1094 L0 1020 L145 978 L310 962 L442 {ledge_y - 2} L638 {ledge_y - 2} L765 960 L928 978 L1080 1018 L1080 1094 Z" fill="#070f1d"/>
              <!-- Upper-right sunlit granite slab facet -->
              <polygon points="560,{ledge_y - 2} 638,{ledge_y - 2} 765,960 928,978 1080,1018 1080,1094 615,1094" fill="#0f1f36" opacity="0.82"/>
              <polygon points="638,{ledge_y - 2} 765,960 725,998 618,988" fill="#1e3554" opacity="0.72"/>
              <!-- Left shadowed rock striations -->
              <path d="M145 978 L215 1036 M310 962 L352 1044 M442 {ledge_y - 2} L418 1052" fill="none" stroke="#040913" stroke-width="2.2" opacity="0.74" stroke-linecap="round"/>
              <!-- Crisp golden key-light ledge rim catching the eastern crest -->
              <path d="M442 {ledge_y - 2} L638 {ledge_y - 2} L765 960 L928 978 L1080 1018" fill="none" stroke="#fde68a" stroke-width="1.8" opacity="0.58" stroke-linecap="round"/>
              <path d="M0 1020 L145 978 L310 962 L442 {ledge_y - 2}" fill="none" stroke="#475569" stroke-width="1.2" opacity="0.34" stroke-linecap="round"/>
              <!-- Flanking grounded summit boulders with #sh-shadow-ao contact shadows -->
              <ellipse cx="428" cy="{ledge_y + 7}" rx="28" ry="5.5" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <path d="M402 {ledge_y + 7} L416 {ledge_y - 10} L442 {ledge_y - 8} L454 {ledge_y + 7} Z" fill="#0c1829" stroke="#475569" stroke-width="1.0" opacity="0.92"/>
              <ellipse cx="662" cy="{ledge_y + 9}" rx="34" ry="6" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <path d="M632 {ledge_y + 8} L648 {ledge_y - 14} L674 {ledge_y - 11} L692 {ledge_y + 8} Z" fill="#0d1c30"/>
              <path d="M648 {ledge_y - 14} L674 {ledge_y - 11} L692 {ledge_y + 8} L664 {ledge_y + 8} Z" fill="#264063" opacity="0.72"/>
              <path d="M648 {ledge_y - 14} L674 {ledge_y - 11} L692 {ledge_y + 8}" fill="none" stroke="#fde68a" stroke-width="1.1" opacity="0.54"/>
            </g>

            <!-- Grounded #sh-shadow-ao contact shadow & subtle leftward cast shadow under witness -->
            <path id="sh-b16-cast-shadow" d="M542 {ledge_y + 1} L428 {ledge_y + 14} Q420 {ledge_y + 8} 436 {ledge_y + 2} L532 {ledge_y - 2} Z" fill="#02050c" opacity="0.58"/>
            <ellipse cx="540" cy="{ledge_y + 2}" rx="56" ry="8.5" fill="url(#sh-shadow-ao)" opacity="0.88"/>

            {eagles_svg}
            {motes_svg}
{build_articulated_figure("sh-b16", 540, ledge_y, pose="standing", show_arms=True, scale=1.42, rim_color="#ffe5a3", facing="right")}
          </g>"""

    r_step, r_reps = capped_cycle(dur, 2.50)
    cf_step, cf_reps = capped_cycle(dur, 3.20)
    cm_step, cm_reps = capped_cycle(dur, 2.60)
    cp_step, cp_reps = capped_cycle(dur, 2.90)
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b16-ray-main", {{ opacity: 0.20, scaleX: 0.92, transformOrigin: "50% 0%" }}, {{ opacity: 0.36, scaleX: 1.06, transformOrigin: "50% 0%", duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b16-cloud-far", {{ x: 18 }}, {{ x: -24, duration: {cf_step:.2f}, repeat: {cf_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b16-cloud-mid", {{ x: -28 }}, {{ x: 32, duration: {cm_step:.2f}, repeat: {cm_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b16-cloud-fore", {{ x: 14, opacity: 0.68 }}, {{ x: -18, opacity: 0.90, duration: {cp_step:.2f}, repeat: {cp_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b16-cast-shadow", t0, dur, period_s=2.60, shift_x=2.0, min_opacity=0.44, max_opacity=0.64, skew_deg=1.6),
        build_standing_gesture_tweens("sh-b16", t0, dur, gesture="gaze", facing="right"),
        eagles_tw,
        motes_tw,
    ])
    return markup, tweens


def build_beat_17_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 17 (autumn_dusk): Waning crimson-amber dusk sun, sculpted autumn tree, falling botanical leaves & long cast shadows."""
    rng = random.Random(1717)
    gy = STAGE_GROUND_Y
    s_step, s_reps = _capped_cycle(dur, 2.30)
    sw_step, sw_reps = _capped_cycle(dur, 2.80)
    sh_step, sh_reps = _capped_cycle(dur, 2.80)
    motes_svg, motes_tw = build_floating_motes(
        "sh-b17", t0, dur, seed=1717, count=14, x_min=160, x_max=920, y_min=440, y_max=960
    )

    # 26 organic multi-lobed autumn foliage clusters across 3 depth tiers (base x=245, crown around 250,575)
    foliage_specs = [
        # Tier 0: Deep shadowed plum-burgundy / mahogany back clusters
        (112, 616, 56, 36, -18, "#2d111a", 0.92, 0),
        (158, 540, 62, 38, -12, "#3b1318", 0.92, 0),
        (218, 478, 68, 40, -6, "#2d111a", 0.94, 0),
        (288, 474, 66, 40, 4, "#3b1318", 0.94, 0),
        (356, 514, 60, 36, 12, "#451616", 0.92, 0),
        (408, 580, 54, 34, 18, "#451616", 0.90, 0),
        (172, 668, 52, 32, -8, "#2d111a", 0.88, 0),
        (258, 652, 64, 34, 0, "#3b1318", 0.88, 0),
        (352, 646, 52, 32, 8, "#451616", 0.86, 0),
        # Tier 1: Mid burnt-sienna / rust-crimson masses
        (134, 594, 48, 30, -14, "#7c2d12", 0.92, 1),
        (188, 526, 52, 32, -8, "#9a3412", 0.94, 1),
        (244, 484, 56, 34, -2, "#9a3412", 0.95, 1),
        (312, 492, 54, 32, 6, "#b45309", 0.94, 1),
        (376, 542, 48, 30, 14, "#9a3412", 0.92, 1),
        (206, 616, 52, 32, -4, "#7c2d12", 0.90, 1),
        (278, 592, 56, 34, 2, "#9a3412", 0.92, 1),
        (336, 612, 46, 28, 7, "#b45309", 0.90, 1),
        (414, 606, 42, 26, 16, "#b45309", 0.88, 1),
        # Tier 2: Sun-kissed amber / copper / gold rim puffs facing the dusk sun (right & upper crown)
        (232, 468, 42, 24, -4, "#d97706", 0.78, 2),
        (294, 466, 46, 26, 3, "#ea580c", 0.82, 2),
        (348, 498, 42, 24, 9, "#f59e0b", 0.84, 2),
        (394, 548, 38, 22, 14, "#f59e0b", 0.86, 2),
        (422, 594, 34, 20, 18, "#fde68a", 0.72, 2),
        (316, 564, 40, 22, 4, "#d97706", 0.76, 2),
        (372, 606, 36, 20, 10, "#ea580c", 0.78, 2),
        (322, 460, 32, 18, 6, "#fde68a", 0.62, 2),
    ]
    foliage_svg: list[str] = []
    foliage_tw: list[str] = []
    for i, (cx, cy, rx, ry, rot, fill, op, tier) in enumerate(foliage_specs):
        stroke_attr = (
            ' stroke="#fed7aa" stroke-width="1.2" stroke-opacity="0.42"'
            if tier == 2
            else ' stroke="#210d12" stroke-width="1.0"'
        )
        foliage_svg.append(
            f'<g transform="translate({cx}, {cy}) rotate({rot})">'
            f'<path id="sh-b17-foliage-{i}" d="{build_foliage_puff_path(rx, ry)}" '
            f'fill="{fill}" opacity="{op}"{stroke_attr}/></g>'
        )
        drift_x = 1.6 + (i % 4) * 0.55 if tier == 2 else 1.1 + (i % 3) * 0.4
        rot_w = 1.8 + (i % 3) * 0.5
        s_amt = 1.024 + (i % 3) * 0.008
        delay = (i * 0.08) % 1.3
        tw_dur = sw_step + (i % 4) * 0.22
        foliage_tw.append(
            f'      tl.fromTo("#sh-b17-foliage-{i}", '
            f'{{ x: {-drift_x:.1f}, rotation: {-rot_w:.1f}, scale: 0.985, transformOrigin: "50% 50%" }}, '
            f'{{ x: {drift_x:.1f}, rotation: {rot_w:.1f}, scale: {s_amt:.3f}, transformOrigin: "50% 50%", '
            f'duration: {tw_dur:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + delay:.2f});'
        )

    # Multi-depth botanical falling leaves (pointed leaf blade + petiole stem + midrib vein)
    leaf_palette = ("#fde68a", "#f59e0b", "#ea580c", "#dc2626")
    leaves_svg: list[str] = []
    leaves_tw: list[str] = []
    for i in range(30):
        is_canopy_sweep = i < 22
        if is_canopy_sweep:
            lx = rng.randint(155, 480)
            ly = rng.randint(470, 745)
            dx = rng.randint(75, 210)
            dy = rng.randint(70, 190)
            scale = round(rng.uniform(0.70, 1.25), 2)
            op_hi = round(rng.uniform(0.78, 0.95), 2)
        else:
            lx = rng.randint(360, 820)
            ly = rng.randint(760, gy - 65)
            dx = rng.randint(48, 120)
            dy = rng.randint(28, 72)
            scale = round(rng.uniform(0.82, 1.30), 2)
            op_hi = round(rng.uniform(0.68, 0.88), 2)
        fill = leaf_palette[i % len(leaf_palette)]
        vein_col = "#7c2d12" if i % 4 == 0 else "#fed7aa"
        rot0 = rng.randint(-55, 55)
        rot_end = rng.randint(45, 165) if i % 2 == 0 else rng.randint(-150, -45)
        leaves_svg.append(
            f'<g transform="translate({lx}, {ly}) rotate({rot0})">'
            f'<g id="sh-b17-leaf-{i}" opacity="{op_hi}">'
            f'<path d="M0 {-8.5 * scale:.1f} C{5.2 * scale:.1f} {-3.2 * scale:.1f} {4.8 * scale:.1f} {3.6 * scale:.1f} 0 {7.8 * scale:.1f} '
            f'C{-4.8 * scale:.1f} {3.6 * scale:.1f} {-5.2 * scale:.1f} {-3.2 * scale:.1f} 0 {-8.5 * scale:.1f} Z" '
            f'fill="{fill}"/>'
            f'<path d="M0 {7.8 * scale:.1f} L0 {10.5 * scale:.1f} M0 {-6.2 * scale:.1f} L0 {6.5 * scale:.1f}" '
            f'fill="none" stroke="{vein_col}" stroke-width="0.9" stroke-linecap="round" opacity="0.58"/>'
            f'</g></g>'
        )
        leaves_tw.append(
            f'      tl.fromTo("#sh-b17-leaf-{i}", '
            f'{{ x: -16, y: -18, rotation: -18, opacity: 0.28, transformOrigin: "50% 50%" }}, '
            f'{{ x: {dx}, y: {dy}, rotation: {rot_end}, opacity: {op_hi}, transformOrigin: "50% 50%", '
            f'duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 7) * 0.11:.2f});'
        )

    # 22 fallen autumn leaves resting around exposed roots & twilight path (shaded in shadow zone, warmer in sun)
    carpet_svg: list[str] = []
    for i in range(22):
        if i < 11:
            fx = rng.randint(110, 395)
        else:
            fx = rng.randint(415, 885)
        fy = rng.randint(int(gy - 10), int(gy + 22))
        frot = rng.randint(-28, 28)
        fsc = round(rng.uniform(0.75, 1.35), 2)
        if fx < 280:
            fcol = "#4c1d24" if i % 3 == 0 else ("#6c2218" if i % 3 == 1 else "#853418")
            fop = 0.72
        else:
            fcol = "#d97706" if i % 3 == 0 else ("#ea580c" if i % 3 == 1 else "#f59e0b")
            fop = 0.84
        carpet_svg.append(
            f'<g transform="translate({fx}, {fy}) rotate({frot})">'
            f'<path d="M{-6.5 * fsc:.1f} 0 Q0 {-3.8 * fsc:.1f} {6.8 * fsc:.1f} 0 Q0 {3.2 * fsc:.1f} {-6.5 * fsc:.1f} 0 Z" '
            f'fill="{fcol}" opacity="{fop}"/>'
            f'</g>'
        )

    markup = f"""
          <!-- Beat 17: Autumn Dusk & Fleeting Time — setting amber sun, sculpted autumn tree, cast shadows & falling botanical leaves -->
          <g id="sh-beat-17" opacity="0">
            <!-- Waning dusk sun, glowing corona & warm slanting light shafts -->
            <circle id="sh-b17-sun-halo" cx="745" cy="852" r="285" fill="url(#sh-ember-glow)" opacity="0.78"/>
            <polygon points="735,775 245,455 180,695 695,910" fill="url(#sh-ember-glow)" opacity="0.18" filter="url(#sh-soft-blur)"/>
            <polygon points="745,820 350,875 430,1045 840,945" fill="url(#sh-ember-glow)" opacity="0.16" filter="url(#sh-soft-blur)"/>
            <circle cx="745" cy="852" r="78" fill="#ea580c" opacity="0.88"/>
            <circle cx="745" cy="852" r="68" fill="#fb923c" opacity="0.90"/>
            <circle cx="740" cy="846" r="52" fill="#fdba74" opacity="0.45" filter="url(#sh-soft-blur)"/>
            <circle cx="738" cy="842" r="32" fill="#fef3c7" opacity="0.34" filter="url(#sh-soft-blur)"/>

            <!-- Layered rolling dusk hills (distant violet ridge + foreground silhouette with warm copper rim) -->
            <path d="M0 1094 L0 936 Q220 892 490 946 Q780 886 1080 944 L1080 1094 Z" fill="#1b1020" opacity="0.94"/>
            <path d="M0 1094 L0 992 Q290 956 590 996 Q850 960 1080 984 L1080 1094 Z" fill="#160c18" opacity="0.96"/>
            <path d="M0 992 Q290 956 590 996 Q850 960 1080 984" fill="none" stroke="#c2591a" stroke-width="1.6" opacity="0.52"/>
            <!-- Sunlit ground wash sweeping leftward from sun to make cast shadows read clearly -->
            <ellipse cx="640" cy="{gy + 8:.1f}" rx="460" ry="44" fill="url(#sh-ember-glow)" opacity="0.46"/>
            <path d="M0 {gy - 4:.1f} L1080 {gy - 4:.1f} L1080 1094 L0 1094 Z" fill="#1c0f16" opacity="0.55"/>

            <!-- Directional Low-Sun Cast Shadows (leftward from sun at x=745) -->
            <g id="sh-b17-tree-shadow" opacity="0.78">
              <path d="M250 {gy + 6:.1f} L10 {gy + 18:.1f} Q-14 {gy + 8:.1f} 12 {gy - 5:.1f} L224 {gy - 5:.1f} Z" fill="#040207"/>
              <ellipse cx="92" cy="{gy + 8:.1f}" rx="134" ry="22" fill="#040207"/>
              <!-- Warm amber dappled light openings breaking through canopy shadow -->
              <ellipse cx="122" cy="{gy + 6:.1f}" rx="22" ry="4.5" fill="#9a3412" opacity="0.42"/>
              <ellipse cx="68" cy="{gy + 12:.1f}" rx="18" ry="3.8" fill="#b45309" opacity="0.34"/>
            </g>
            <!-- Ambient occlusion contact shadows under tree roots & traveler boots -->
            <ellipse cx="245" cy="{gy + 6:.1f}" rx="88" ry="13" fill="#030106" opacity="0.78"/>
            <path id="sh-b17-fig-shadow" d="M492 {gy + 2:.1f} L288 {gy + 15:.1f} Q280 {gy + 8:.1f} 296 {gy + 1:.1f} L478 {gy - 3:.1f} Z" fill="#040207" opacity="0.74"/>
            <ellipse cx="485" cy="{gy + 2:.1f}" rx="38" ry="7.5" fill="#030106" opacity="0.76"/>

            <!-- Warm canopy back-rim aura on sunward right edge -->
            <ellipse cx="325" cy="560" rx="145" ry="125" fill="url(#sh-ember-glow)" opacity="0.38" filter="url(#sh-canopy-blur)"/>

            <!-- Monumental Sculpted Ancient Autumn Tree (flared trunk, 4 surface roots, gnarled bark, sweeping boughs & 11 twigs) -->
            <g id="sh-b17-tree-trunk">
              <path d="M180 {gy + 6:.1f}
                       C205 {gy - 8:.1f} 218 {gy - 40:.1f} 224 {gy - 94:.1f}
                       C229 {gy - 165:.1f} 224 {gy - 235:.1f} 214 {gy - 304:.1f}
                       C196 {gy - 344:.1f} 168 {gy - 384:.1f} 138 {gy - 426:.1f}
                       L118 {gy - 458:.1f} L130 {gy - 466:.1f} L162 {gy - 418:.1f}
                       C188 {gy - 382:.1f} 206 {gy - 354:.1f} 220 {gy - 332:.1f}
                       C226 {gy - 368:.1f} 236 {gy - 410:.1f} 248 {gy - 458:.1f}
                       L242 {gy - 524:.1f} L256 {gy - 526:.1f} L264 {gy - 460:.1f}
                       C278 {gy - 422:.1f} 296 {gy - 392:.1f} 312 {gy - 372:.1f}
                       C334 {gy - 396:.1f} 364 {gy - 426:.1f} 396 {gy - 456:.1f}
                       L420 {gy - 480:.1f} L430 {gy - 468:.1f} L400 {gy - 436:.1f}
                       C364 {gy - 398:.1f} 322 {gy - 354:.1f} 290 {gy - 310:.1f}
                       C276 {gy - 260:.1f} 268 {gy - 188:.1f} 272 {gy - 112:.1f}
                       C276 {gy - 54:.1f} 292 {gy - 16:.1f} 320 {gy + 6:.1f}
                       Q286 {gy + 2:.1f} 262 {gy - 10:.1f}
                       Q248 {gy - 16:.1f} 230 {gy - 8:.1f}
                       Q204 {gy + 2:.1f} 180 {gy + 6:.1f} Z"
                    fill="#110a16" stroke="#7c2d12" stroke-width="1.6" stroke-linejoin="round"/>
              <!-- 4 exposed sinuous surface roots gripping the twilight soil -->
              <path d="M214 {gy - 10:.1f} Q178 {gy - 2:.1f} 142 {gy + 10:.1f}
                       M232 {gy - 6:.1f} Q218 {gy + 6:.1f} 200 {gy + 14:.1f}
                       M266 {gy - 8:.1f} Q288 {gy + 4:.1f} 314 {gy + 12:.1f}
                       M282 {gy - 12:.1f} Q326 {gy - 2:.1f} 366 {gy + 8:.1f}"
                    fill="none" stroke="#110a16" stroke-width="7.5" stroke-linecap="round"/>
              <path d="M282 {gy - 12:.1f} Q326 {gy - 2:.1f} 366 {gy + 8:.1f}
                       M266 {gy - 8:.1f} Q288 {gy + 4:.1f} 314 {gy + 12:.1f}"
                    fill="none" stroke="#fb923c" stroke-width="1.3" stroke-linecap="round" opacity="0.52"/>
              <!-- Gnarled bark fissures & knot hollow -->
              <path d="M234 {gy - 22:.1f} Q230 {gy - 110:.1f} 238 {gy - 204:.1f} Q234 {gy - 266:.1f} 226 {gy - 314:.1f}
                       M254 {gy - 28:.1f} Q248 {gy - 122:.1f} 256 {gy - 218:.1f} Q262 {gy - 278:.1f} 276 {gy - 322:.1f}"
                    fill="none" stroke="#572318" stroke-width="1.3" opacity="0.58"/>
              <ellipse cx="246" cy="{gy - 156:.1f}" rx="7.5" ry="12" fill="#07040a" stroke="#7c2d12" stroke-width="1.1"/>
              <!-- Sunward amber-peach rim-light catching the right side of the trunk -->
              <path d="M292 {gy - 14:.1f} C278 {gy - 66:.1f} 272 {gy - 134:.1f} 274 {gy - 212:.1f} C276 {gy - 268:.1f} 290 {gy - 316:.1f} 322 {gy - 356:.1f} C352 {gy - 392:.1f} 388 {gy - 426:.1f} 422 {gy - 462:.1f}"
                    fill="none" stroke="#fed7aa" stroke-width="2.0" stroke-linecap="round" opacity="0.62"/>
              <!-- 11 Tapering secondary & tertiary twigs with sunlit edge glints -->
              <path d="M162 {gy - 418:.1f} Q136 {gy - 442:.1f} 112 {gy - 462:.1f}
                       M188 {gy - 382:.1f} Q172 {gy - 444:.1f} 166 {gy - 506:.1f}
                       M220 {gy - 332:.1f} Q202 {gy - 412:.1f} 198 {gy - 472:.1f}
                       M248 {gy - 458:.1f} Q224 {gy - 518:.1f} 214 {gy - 564:.1f}
                       M264 {gy - 460:.1f} Q276 {gy - 524:.1f} 288 {gy - 574:.1f}
                       M294 {gy - 392:.1f} Q322 {gy - 466:.1f} 336 {gy - 532:.1f}
                       M312 {gy - 372:.1f} Q358 {gy - 420:.1f} 392 {gy - 468:.1f}
                       M348 {gy - 392:.1f} Q386 {gy - 416:.1f} 418 {gy - 446:.1f}
                       M272 {gy - 252:.1f} Q318 {gy - 294:.1f} 364 {gy - 334:.1f}
                       M214 {gy - 296:.1f} Q176 {gy - 330:.1f} 144 {gy - 360:.1f}
                       M364 {gy - 334:.1f} Q388 {gy - 368:.1f} 404 {gy - 398:.1f}"
                    fill="none" stroke="#180d1c" stroke-width="4.2" stroke-linecap="round"/>
              <path d="M294 {gy - 392:.1f} Q322 {gy - 466:.1f} 336 {gy - 532:.1f}
                       M312 {gy - 372:.1f} Q358 {gy - 420:.1f} 392 {gy - 468:.1f}
                       M272 {gy - 252:.1f} Q318 {gy - 294:.1f} 364 {gy - 334:.1f}"
                    fill="none" stroke="#fb923c" stroke-width="1.1" stroke-linecap="round" opacity="0.46"/>
            </g>

            <!-- Rich 26-Cluster Multi-Tiered Autumn Foliage Crown -->
            <g id="sh-b17-crown">
              {"".join(foliage_svg)}
            </g>

            <!-- Fallen autumn leaf carpet around roots and path -->
            {"".join(carpet_svg)}
            <!-- Multi-depth drifting botanical falling leaves -->
            {"".join(leaves_svg)}
            {motes_svg}
{build_articulated_figure("sh-b17", 485, gy - 6, pose="standing", show_arms=True, scale=1.46, rim_color="#fdba74")}
          </g>"""

    tweens = "\n".join([
        f'      tl.fromTo("#sh-b17-sun-halo", {{ scale: 0.90, opacity: 0.56, transformOrigin: "50% 50%" }}, {{ scale: 1.12, opacity: 0.86, transformOrigin: "50% 50%", duration: {s_step:.2f}, repeat: {s_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b17-crown", {{ skewX: -1.5, transformOrigin: "50% 100%" }}, {{ skewX: 1.6, transformOrigin: "50% 100%", duration: {sw_step:.2f}, repeat: {sw_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b17-tree-shadow", {{ skewX: -2.2, x: -3, transformOrigin: "100% 50%" }}, {{ skewX: 2.0, x: 3, transformOrigin: "100% 50%", duration: {sh_step:.2f}, repeat: {sh_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *foliage_tw,
        *leaves_tw,
        build_standing_gesture_tweens("sh-b17", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_18_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 18 (spring_meadow): Swaying wildflowers, golden wheat stalks, morning dew & kneeling traveler."""
    rng = random.Random(1818)
    gy = STAGE_GROUND_Y
    stalks_svg = []
    stalks_tw = []
    for i in range(22):
        sx = 45 + i * 48
        h = rng.randint(52, 108)
        is_flower = i % 3 == 0
        head = f'<circle cx="{sx}" cy="{gy - h}" r="5.5" fill="#fde68a" opacity="0.88"/>' if is_flower else f'<ellipse cx="{sx}" cy="{gy - h}" rx="3.2" ry="9" fill="#d4a24a" opacity="0.78"/>'
        stalks_svg.append(
            f'<g id="sh-b18-stalk-{i}"><path d="M{sx} {gy + 8} Q{sx + 6} {gy - h * 0.5} {sx} {gy - h}" fill="none" stroke="#133a33" stroke-width="2.4"/>{head}</g>'
        )
        step, reps = _capped_cycle(dur, 1.9 + (i % 4) * 0.25)
        stalks_tw.append(
            f'      tl.fromTo("#sh-b18-stalk-{i}", {{ rotation: -5.5, transformOrigin: shLocalOrigin("#sh-b18-stalk-{i}", {sx}, {gy}) }}, {{ rotation: 6.5, transformOrigin: shLocalOrigin("#sh-b18-stalk-{i}", {sx}, {gy}), duration: {step:.2f}, repeat: {reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 5) * 0.12:.2f});'
        )

    pollen_svg = [
        f'<circle id="sh-b18-pol-{i}" cx="{rng.randint(100, 980)}" cy="{rng.randint(680, gy - 30)}" r="{round(rng.uniform(2.0, 4.5), 1)}" fill="#fef3c7" opacity="0.65" filter="url(#sh-bokeh-blur)"/>'
        for i in range(18)
    ]
    markup = f"""
          <!-- Beat 18: Spring Meadow of Provision — golden wheat & wildflowers, morning dew mist & kneeling traveler -->
          <g id="sh-beat-18" opacity="0">
            <ellipse cx="540" cy="860" rx="450" ry="180" fill="url(#sh-gold-aura)" opacity="0.46"/>
            <path d="M0 1094 L0 940 Q270 890 540 930 Q810 890 1080 940 L1080 1094 Z" fill="#0d2624" opacity="0.90"/>
            {"".join(stalks_svg)}
            {"".join(pollen_svg)}
{build_articulated_figure("sh-b18", 540, gy, pose="kneeling", scale=1.50, rim_color="#fde68a")}
          </g>"""

    pol_tw = [
        f'      tl.fromTo("#sh-b18-pol-{i}", {{ y: 18, x: -12, opacity: 0.24 }}, {{ y: -58, x: 18, opacity: 0.90, duration: {dur:.2f}, ease: "sine.inOut", immediateRender: false }}, {t0 + (i % 4) * 0.14:.2f});'
        for i in range(18)
    ]
    return markup, "\n".join([*stalks_tw, *pol_tw])


def build_beat_19_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 19 (waterfall_sanctuary): Tiered wet cliff ledges, layered ribbon cascade, turquoise plunge pool, spray burst & ripples."""
    gy = STAGE_GROUND_Y
    pool_y = 1004
    rng = random.Random(1919)

    # 8 animated vertical specular flow lines spanning upper (364->654) and lower (656->1012) ribbon sheets
    upper_falls = [
        f'<line id="sh-b19-fall-{i}" x1="{462 + i * 32}" y1="364" x2="{459 + i * 32}" y2="656" '
        f'stroke="{("#e6fffa" if i % 2 == 0 else "#99f6e4")}" stroke-width="{5.5 - (i % 2) * 2.0:.1f}" '
        f'stroke-dasharray="32 18" opacity="0.68" stroke-linecap="round"/>'
        for i in range(4)
    ]
    lower_falls = [
        f'<line id="sh-b19-fall-{4 + i}" x1="{454 + i * 38}" y1="656" x2="{446 + i * 42}" y2="{pool_y + 10}" '
        f'stroke="{("#e6fffa" if i % 2 == 1 else "#99f6e4")}" stroke-width="{6.0 - (i % 2) * 2.2:.1f}" '
        f'stroke-dasharray="38 20" opacity="0.72" stroke-linecap="round"/>'
        for i in range(4)
    ]

    # 4 concentric turquoise plunge-pool ripple ellipses
    ripples = [
        f'<ellipse id="sh-b19-rip-{i}" cx="535" cy="{pool_y + 16}" rx="{80 + i * 46}" ry="{8 + i * 3.8:.1f}" '
        f'fill="none" stroke="#99f6e4" stroke-width="{1.8 - i * 0.2:.1f}" opacity="0.60"/>'
        for i in range(4)
    ]

    # 10 ballistic water spray droplets near plunge impact zone
    spray_svg = "".join(
        f'<circle id="sh-b19-spray-{i}" cx="{476 + i * 13}" cy="{pool_y + 6 + (i % 3) * 3}" '
        f'r="{round(rng.uniform(2.0, 3.8), 1)}" fill="{("#e6fffa" if i % 2 == 0 else "#99f6e4")}" opacity="0.78"/>'
        for i in range(10)
    )

    motes_svg, motes_tw = build_floating_motes(
        "sh-b19", t0, dur, seed=1921, count=14, x_min=260, x_max=820, y_min=420, y_max=985,
        palette=("#ccfbf1", "#99f6e4", "#fffbeb"), rise=52.0,
    )

    markup = f"""
          <!-- Beat 19: Waterfall Sanctuary — feathered teal shaft, tiered wet cliff ledges, layered ribbon cascade, emerald plunge pool & spray -->
          <g id="sh-beat-19" opacity="0">
            <!-- Canyon atmospheric depth glow & feathered #sh-ray-soft-teal shaft from y=0 -->
            <ellipse cx="535" cy="840" rx="360" ry="255" fill="url(#sh-dome-glow)" opacity="0.46"/>
            <polygon points="465,0 835,0 710,1094 255,1094" fill="url(#sh-ray-soft-teal)" opacity="0.16"/>
            <polygon id="sh-b19-ray-main" points="535,0 745,0 625,1094 375,1094" fill="url(#sh-ray-soft-teal)" opacity="0.28"/>
            <polygon points="605,0 680,0 568,1094 455,1094" fill="url(#sh-ray-soft-teal)" opacity="0.20"/>

            <!-- Distant recessed canyon back wall -->
            <path d="M160 1020 L160 398 L335 338 L745 336 L920 402 L920 1020 Z" fill="#061624" opacity="0.96"/>
            <path d="M335 338 L445 362 L625 362 L745 336" fill="none" stroke="#5eead4" stroke-width="1.3" opacity="0.28"/>

            <!-- Tiered sculpted left cliff wall (continuous rock massif reaching past x=0 and flush to pool base) -->
            <g id="sh-b19-cliff-l">
              <path d="M-20 1030 L-20 245 L188 302 L348 338 L448 362 L442 630 L452 652 L428 845 L438 1030 Z" fill="#081a2a"/>
              <!-- Lower continuous basalt face anchoring cliff tiers down into the plunge pool -->
              <path d="M-20 1030 L-20 385 L155 418 L345 452 L444 475 L442 630 L452 652 L428 845 L438 1030 Z" fill="#061422"/>
              <!-- Stepped wet strata shelf 1 (upper overhang reaching left edge) -->
              <path d="M-20 245 L188 302 L348 338 L448 362 L443 458 L315 446 L142 422 L-20 398 Z" fill="#0d2638"/>
              <!-- Stepped wet strata shelf 2 (mid cliff tier reaching left edge) -->
              <path d="M-20 500 L195 530 L385 552 L442 630 L440 704 L285 690 L118 672 L-20 658 Z" fill="#0a2030"/>
              <!-- Stepped wet strata shelf 3 (lower canyon buttress grounded in pool) -->
              <path d="M-20 742 L175 768 L368 790 L428 845 L438 1030 L-20 1030 Z" fill="#081c2b"/>
              <!-- Subtle vertical dark geological crack lines tying tiers together -->
              <path d="M188 302 L172 462 L195 530 L175 768 L188 940 M348 338 L328 486 L345 568 L326 785 L342 985" fill="none" stroke="#040d16" stroke-width="2.4" opacity="0.72" stroke-linecap="round"/>
              <!-- Continuous subtle ledge highlights -->
              <path d="M-20 245 L188 302 L348 338 L448 362 M-20 500 L195 530 L385 552 L442 630 M-20 742 L175 768 L368 790 L428 845" fill="none" stroke="#5eead4" stroke-width="1.3" opacity="0.28" stroke-linecap="round"/>
              <!-- Wet specular bevel lining waterfall edge -->
              <path d="M448 362 L442 630 M452 652 L428 845 L438 1030" fill="none" stroke="#2dd4bf" stroke-width="1.5" opacity="0.40" stroke-linecap="round"/>
              <!-- Hanging damp rock moss/vines tucked along upper left ledges -->
              <path d="M295 328 Q288 386 298 442 M342 338 Q335 410 348 474 M392 350 Q386 432 396 496" fill="none" stroke="#0d3d42" stroke-width="2.8" opacity="0.84" stroke-linecap="round"/>
            </g>

            <!-- Tiered sculpted right cliff wall (key-lit continuous massif reaching past x=1080 and flush to pool base) -->
            <g id="sh-b19-cliff-r">
              <path d="M1100 1030 L1100 232 L878 296 L712 336 L622 362 L628 632 L614 654 L644 845 L632 1030 Z" fill="#091f30"/>
              <!-- Lower continuous basalt face anchoring cliff tiers down into the plunge pool -->
              <path d="M1100 1030 L1100 378 L925 415 L735 450 L626 476 L628 632 L614 654 L644 845 L632 1030 Z" fill="#071928"/>
              <!-- Stepped wet strata shelf 1 (upper key-lit overhang reaching right edge) -->
              <path d="M1100 232 L878 296 L712 336 L622 362 L626 462 L758 446 L942 422 L1100 392 Z" fill="#143a4f"/>
              <!-- Stepped wet strata shelf 2 (mid key-lit cliff tier reaching right edge) -->
              <path d="M1100 492 L895 526 L695 552 L628 632 L630 706 L798 690 L962 670 L1100 652 Z" fill="#113245"/>
              <!-- Stepped wet strata shelf 3 (lower canyon buttress grounded in pool) -->
              <path d="M1100 734 L905 764 L702 788 L644 845 L632 1030 L1100 1030 Z" fill="#0e2a3c"/>
              <!-- Subtle key-lit rock plane facets & geological cracks -->
              <path d="M878 296 L892 460 L875 538 L898 766 L882 955 M712 336 L732 488 L715 566 L738 784 L722 985" fill="none" stroke="#05101a" stroke-width="2.4" opacity="0.68" stroke-linecap="round"/>
              <path d="M1100 232 L878 296 L712 336 L622 362 M1100 492 L895 526 L695 552 L628 632 M1100 734 L905 764 L702 788 L644 845" fill="none" stroke="#99f6e4" stroke-width="1.6" opacity="0.46" stroke-linecap="round"/>
              <!-- Wet specular bevel lining waterfall edge -->
              <path d="M622 362 L628 632 M614 654 L644 845 L632 1030" fill="none" stroke="#ccfbf1" stroke-width="1.6" opacity="0.46" stroke-linecap="round"/>
              <path d="M748 326 Q756 392 745 450 M698 340 Q704 418 694 482 M656 350 Q664 415 654 468" fill="none" stroke="#0d3d42" stroke-width="2.8" opacity="0.84" stroke-linecap="round"/>
            </g>

            <!-- Mid plunge wet rock ledge splitting cascade into two sculpted tiers -->
            <path d="M442 648 Q535 636 626 648 L620 676 Q535 664 448 676 Z" fill="#081a28" stroke="#5eead4" stroke-width="1.1" opacity="0.94"/>

            <!-- Cascading layered ribbon water sheets (continuous vertical columns, soft feathered edges) -->
            <g id="sh-b19-water-sheets">
              <!-- Deep translucent water curtain back layer -->
              <polygon points="448,362 622,362 616,650 454,650" fill="#0f766e" opacity="0.52"/>
              <polygon points="448,650 620,650 632,{pool_y + 12} 436,{pool_y + 12}" fill="#0d9488" opacity="0.48"/>
              <!-- Sculpted inner luminous water ribbons -->
              <polygon points="466,362 522,362 518,650 464,650" fill="#5eead4" opacity="0.30"/>
              <polygon points="534,362 604,362 600,650 530,650" fill="#99f6e4" opacity="0.36"/>
              <polygon points="458,650 520,650 514,{pool_y + 12} 446,{pool_y + 12}" fill="#5eead4" opacity="0.28"/>
              <polygon points="532,650 606,650 618,{pool_y + 12} 532,{pool_y + 12}" fill="#ccfbf1" opacity="0.34"/>
              <!-- Spillway crest foam arcs -->
              <path d="M446 362 Q535 352 624 362" fill="none" stroke="#e6fffa" stroke-width="3.4" opacity="0.68" stroke-linecap="round"/>
              <ellipse cx="535" cy="650" rx="88" ry="12" fill="#ccfbf1" opacity="0.38"/>
              {"".join(upper_falls)}
              {"".join(lower_falls)}
            </g>

            <!-- Turquoise plunge pool (#sh-sea-emerald depth + #sh-reflection-fade mirror sheen + concentric ripples) -->
            <g id="sh-b19-pool">
              <path d="M0 {pool_y - 4} Q270 {pool_y - 10} 535 {pool_y - 4} Q810 {pool_y - 10} 1080 {pool_y - 4} L1080 1094 L0 1094 Z" fill="url(#sh-sea-emerald)"/>
              <!-- Dark shoreline recessed water depth shadow under cliffs -->
              <ellipse cx="535" cy="{pool_y + 4}" rx="195" ry="16" fill="#030d16" opacity="0.46"/>
              <!-- Vertical #sh-reflection-fade sheen beneath the cascade -->
              <polygon points="445,{pool_y + 6} 625,{pool_y + 6} 675,1090 395,1090" fill="url(#sh-reflection-fade)" opacity="0.44"/>
              <!-- Specular surface shimmer bars -->
              <line x1="472" y1="{pool_y + 34}" x2="598" y2="{pool_y + 34}" stroke="#99f6e4" stroke-width="1.3" opacity="0.34" stroke-linecap="round"/>
              <line x1="436" y1="{pool_y + 52}" x2="628" y2="{pool_y + 52}" stroke="#ccfbf1" stroke-width="1.1" opacity="0.24" stroke-linecap="round"/>
              <line x1="495" y1="{pool_y + 70}" x2="588" y2="{pool_y + 70}" stroke="#ffe5a3" stroke-width="1.0" opacity="0.20" stroke-linecap="round"/>
              {"".join(ripples)}
            </g>

            <!-- Rising plunge mist cushion & arcing ballistic spray burst -->
            <ellipse id="sh-b19-spray" cx="535" cy="{pool_y}" rx="178" ry="38" fill="#ccfbf1" opacity="0.26" filter="url(#sh-soft-blur)"/>
            {spray_svg}

            <!-- Grounded right shoreline wet boulders -->
            <g id="sh-b19-rocks-r">
              <ellipse cx="875" cy="1054" rx="145" ry="16" fill="url(#sh-shadow-ao)" opacity="0.72"/>
              <path d="M735 1094 L778 1038 L868 1022 L978 1006 L1080 996 L1080 1094 Z" fill="#061320"/>
              <path d="M778 1038 L868 1022 L978 1006 L1080 996 L1080 1044 L855 1052 Z" fill="#123042" opacity="0.72"/>
              <path d="M778 1038 L868 1022 L978 1006 L1080 996" fill="none" stroke="#99f6e4" stroke-width="1.4" opacity="0.46" stroke-linecap="round"/>
            </g>

            <!-- Grounded left shoreline rocky terrace seating witness figure cleanly at y=gy (1064) -->
            <g id="sh-b19-shore-l">
              <path d="M0 1094 L0 1014 L125 1026 L210 1056 L388 1056 L422 1076 L430 1094 Z" fill="#06121f"/>
              <path d="M125 1026 L210 1056 L388 1056 L422 1076 L345 1084 L185 1078 Z" fill="#0f2b3c" opacity="0.76"/>
              <path d="M210 1056 L388 1056 L422 1076" fill="none" stroke="#99f6e4" stroke-width="1.4" opacity="0.42" stroke-linecap="round"/>
              <!-- Foreground wet boulder left of witness -->
              <ellipse cx="146" cy="1062" rx="48" ry="8" fill="url(#sh-shadow-ao)" opacity="0.80"/>
              <path d="M104 1062 L124 1030 L166 1026 L188 1062 Z" fill="#0a1e2e"/>
              <path d="M124 1030 L166 1026 L188 1062 L152 1062 Z" fill="#183d52" opacity="0.68"/>
              <path d="M124 1030 L166 1026 L188 1062" fill="none" stroke="#99f6e4" stroke-width="1.1" opacity="0.44"/>
            </g>

            <!-- Grounded #sh-shadow-ao contact shadow & subtle leftward cast shadow under witness -->
            <path id="sh-b19-cast-shadow" d="M277 {gy + 1} L168 {gy + 13} Q162 {gy + 7} 178 {gy + 1} L268 {gy - 2} Z" fill="#02060c" opacity="0.56"/>
            <ellipse cx="275" cy="{gy + 2}" rx="56" ry="8.5" fill="url(#sh-shadow-ao)" opacity="0.88"/>

            {motes_svg}
{build_articulated_figure("sh-b19", 275, gy, pose="standing", show_arms=True, scale=1.48, rim_color="#99f6e4", facing="right")}
          </g>"""

    r_ray_step, r_ray_reps = capped_cycle(dur, 2.40)
    f_step, f_reps = capped_cycle(dur, 0.72)
    s_step, s_reps = capped_cycle(dur, 2.15)
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b19-ray-main", {{ opacity: 0.20, scaleX: 0.94, transformOrigin: "50% 0%" }}, {{ opacity: 0.36, scaleX: 1.05, transformOrigin: "50% 0%", duration: {r_ray_step:.2f}, repeat: {r_ray_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        *[
            f'      tl.fromTo("#sh-b19-fall-{i}", {{ strokeDashoffset: 0, opacity: 0.46 }}, {{ strokeDashoffset: {-100 if i < 4 else -116}, opacity: 0.84, duration: {f_step:.2f}, repeat: {f_reps}, ease: "none", immediateRender: false }}, {t0 + (i % 4) * 0.08:.2f});'
            for i in range(8)
        ],
        f'      tl.fromTo("#sh-b19-spray", {{ scaleX: 0.92, scaleY: 0.88, opacity: 0.20, transformOrigin: "50% 100%" }}, {{ scaleX: 1.10, scaleY: 1.14, opacity: 0.34, transformOrigin: "50% 100%", duration: {s_step:.2f}, repeat: {s_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_spray_burst_tweens("sh-b19", t0, dur, count=10, lift_y=-44.0, spread_x=78.0, period_s=1.45),
        build_ripple_rings_tweens("sh-b19", t0, dur, count=4, ideal_step=1.85, max_scale=1.65),
        build_shadow_pulse_tweens("sh-b19-cast-shadow", t0, dur, period_s=2.50, shift_x=2.0, min_opacity=0.42, max_opacity=0.62, skew_deg=1.5),
        build_standing_gesture_tweens("sh-b19", t0, dur, gesture="gaze", facing="right"),
        motes_tw,
    ])
    return markup, tweens


def build_beat_20_markup_and_tweens(t0: float, dur: float, *, pace: str = "walk") -> tuple[str, str]:
    """Beat 20 (cedar_forest): Towering cathedral cedar trunks, 4 dappled golden sunbeams & walking traveler."""
    gy = STAGE_GROUND_Y
    rng = random.Random(2020)
    trunks = [
        f'<rect x="{tx}" y="0" width="{tw}" height="{gy + 30}" fill="{fill}" opacity="0.92"/>'
        for tx, tw, fill in ((60, 42, "#07101c"), (195, 28, "#0b1929"), (760, 34, "#0b1929"), (915, 48, "#07101c"))
    ]
    beams = [
        f'<polygon id="sh-b20-beam-{i}" points="{250 + i * 115},0 {335 + i * 115},0 {520 + i * 105},1094 {380 + i * 105},1094" fill="url(#sh-beam-grad)" opacity="0.28" filter="url(#sh-bokeh-blur)"/>'
        for i in range(4)
    ]
    motes_svg, motes_tw = build_floating_motes(
        "sh-b20", t0, dur, seed=2020, count=20, x_min=240, x_max=820, y_min=240, y_max=gy - 40
    )

    markup = f"""
          <!-- Beat 20: Cedar Forest Canopy — towering cedar trunks, 4 dappled sunbeams & biomechanical lantern traveler -->
          <g id="sh-beat-20" opacity="0" data-pace="{pace}">
            {"".join(beams)}
            {"".join(trunks)}
            <path d="M0 0 L1080 0 L1080 210 Q810 310 540 245 Q270 315 0 215 Z" fill="#050b14" opacity="0.90"/>
            {motes_svg}
            <g id="sh-b20-walker-wrap">
{build_articulated_figure("sh-b20", 340, gy, pose="walking", carry_lantern=True, scale=1.48, rim_color="#ffe5a3")}
            </g>
          </g>"""

    b_step, b_reps = _capped_cycle(dur, 2.40)
    tweens = "\n".join([
        *[
            f'      tl.fromTo("#sh-b20-beam-{i}", {{ opacity: 0.16 }}, {{ opacity: 0.40, duration: {b_step:.2f}, repeat: {b_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0 + i * 0.22:.2f});'
            for i in range(4)
        ],
        build_walking_kinematics_tweens("sh-b20", t0, dur, pace=pace, wrap_id="sh-b20-walker-wrap", start_x=-24, end_x=240, carry_lantern=True),
        motes_tw,
    ])
    return markup, tweens


def build_beat_21_markup_and_tweens(t0: float, dur: float) -> tuple[str, str]:
    """Beat 21 (rainbow_horizon): Soft post-rain sky arc, clearing golden shafts, misty valley, glowing puddles & doves."""
    gy = STAGE_GROUND_Y
    horizon_y = 968
    dove_specs = [
        (255 + i * 116, 308 + (i % 3) * 38, 1.00 + (i % 2) * 0.14, 65, -28, 0.32 + i * 0.02)
        for i in range(5)
    ]
    doves_svg, doves_tw = build_flapping_birds_svg_and_tweens(
        "sh-b21", t0, dur, specs=dove_specs, wing_color="#fffbeb", opacity=0.90
    )
    motes_svg, motes_tw = build_floating_motes(
        "sh-b21", t0, dur, seed=2121, count=16, x_min=140, x_max=940, y_min=360, y_max=960,
        palette=("#fffbeb", "#ffe5a3", "#99f6e4", "#bae6fd"), rise=46.0,
    )

    # 7 delicate concentric spectral bands blended inside a single soft-blur pass (zero harsh opaque stripes)
    arc_specs = (
        (458, "#fda4af", 22, 0.10),
        (438, "#fcd34d", 22, 0.14),
        (418, "#fef08a", 20, 0.13),
        (399, "#6ee7b7", 20, 0.13),
        (380, "#5eead4", 20, 0.15),
        (361, "#93c5fd", 20, 0.13),
        (343, "#c4b5fd", 18, 0.10),
    )
    arcs_svg = "".join(
        f'<path d="M{540 - r} {horizon_y} A{r} {r} 0 0 1 {540 + r} {horizon_y}" '
        f'fill="none" stroke="{col}" stroke-width="{sw}" opacity="{op:.2f}"/>'
        for r, col, sw, op in arc_specs
    )

    markup = f"""
          <!-- Beat 21: Rainbow Covenant Horizon — delicate atmospheric sky arc, clearing golden rays, misty hills, wet puddles & doves -->
          <g id="sh-beat-21" opacity="0">
            <!-- Soft clearing post-rain sky glow & upper-right break aura -->
            <ellipse cx="540" cy="870" rx="520" ry="260" fill="url(#sh-dome-glow)" opacity="0.34"/>
            <ellipse cx="745" cy="270" rx="390" ry="225" fill="url(#sh-gold-aura)" opacity="0.36"/>

            <!-- Layered atmospheric rainbow arc (single shared soft blur pass for silky gradient blending) -->
            <g id="sh-b21-arc-group" filter="url(#sh-soft-blur)">
              <!-- Faint secondary outer halo bow -->
              <path d="M{540 - 494} {horizon_y} A494 494 0 0 1 {540 + 494} {horizon_y}" fill="none" stroke="#fef3c7" stroke-width="12" opacity="0.06"/>
              {arcs_svg}
            </g>
            <!-- Delicate crisp inner shimmer filaments -->
            <path d="M{540 - 436} {horizon_y} A436 436 0 0 1 {540 + 436} {horizon_y}" fill="none" stroke="#ffe5a3" stroke-width="2.5" opacity="0.14"/>
            <path d="M{540 - 380} {horizon_y} A380 380 0 0 1 {540 + 380} {horizon_y}" fill="none" stroke="#99f6e4" stroke-width="2.5" opacity="0.13"/>

            <!-- Clearing #sh-ray-soft-gold rays descending from y=0 (upper-right key light) -->
            <polygon points="560,0 955,0 765,1094 170,1094" fill="url(#sh-ray-soft-gold)" opacity="0.14"/>
            <polygon id="sh-b21-ray-main" points="645,0 845,0 645,1094 385,1094" fill="url(#sh-ray-soft-gold)" opacity="0.24"/>
            <polygon points="730,0 785,0 565,1094 495,1094" fill="url(#sh-ray-soft-gold)" opacity="0.16"/>

            <!-- Parting post-rain cloud banks (cool slate bases + warm sunlit golden rims) -->
            <g id="sh-b21-clouds-l">
              <path d="M-40 288 C18 232 98 228 158 258 C210 218 286 226 328 268 C258 286 105 292 -40 288 Z" fill="#11223a" opacity="0.86"/>
              <path d="M158 258 C210 218 286 226 328 268" fill="none" stroke="#ffe5a3" stroke-width="1.8" opacity="0.46" stroke-linecap="round"/>
            </g>
            <g id="sh-b21-clouds-r">
              <path d="M742 262 C798 216 882 214 942 248 C992 222 1058 230 1120 272 L1120 296 C985 292 848 288 742 262 Z" fill="#132540" opacity="0.86"/>
              <path d="M742 262 C798 216 882 214 942 248 C992 222 1058 230 1120 272" fill="none" stroke="#fef3c7" stroke-width="2.0" opacity="0.54" stroke-linecap="round"/>
            </g>

            <!-- Distant misty rolling hills & valley strata -->
            <path d="M0 985 L0 902 Q195 838 395 896 Q610 832 820 894 Q965 852 1080 888 L1080 985 Z" fill="#0d2238" opacity="0.64"/>
            <path d="M395 896 Q610 832 820 894 Q965 852 1080 888" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.22"/>
            <!-- Atmospheric mist band softening rainbow base into the valley -->
            <ellipse id="sh-b21-mist" cx="540" cy="935" rx="540" ry="44" fill="#ccfbf1" opacity="0.16" filter="url(#sh-canopy-blur)"/>
            <path d="M0 {horizon_y + 18} L0 946 Q255 906 540 948 Q825 904 1080 942 L1080 {horizon_y + 18} Z" fill="#0a1a2e" opacity="0.90"/>
            <path d="M0 946 Q255 906 540 948 Q825 904 1080 942" fill="none" stroke="#5eead4" stroke-width="1.1" opacity="0.22"/>

            <!-- Wet glistening ground plane & reflective rain puddles (#sh-reflection-fade) -->
            <path d="M0 1094 L0 {horizon_y} L1080 {horizon_y} L1080 1094 Z" fill="#071222" opacity="0.96"/>
            <g id="sh-b21-puddles">
              <!-- Central wide puddle catching the rainbow arc glow -->
              <ellipse cx="540" cy="1018" rx="232" ry="26" fill="url(#sh-reflection-fade)" opacity="0.52"/>
              <ellipse cx="540" cy="1018" rx="190" ry="16" fill="#0e3a48" opacity="0.34"/>
              <ellipse cx="540" cy="1016" rx="145" ry="9" fill="#5eead4" opacity="0.12"/>
              <ellipse cx="540" cy="1014" rx="108" ry="5.5" fill="#fcd34d" opacity="0.14"/>
              <line x1="410" y1="1018" x2="668" y2="1018" stroke="#fef3c7" stroke-width="1.1" opacity="0.24" stroke-linecap="round"/>
              <line x1="452" y1="1028" x2="616" y2="1028" stroke="#99f6e4" stroke-width="1.0" opacity="0.20" stroke-linecap="round"/>
              <!-- Left secondary puddle -->
              <ellipse cx="222" cy="1036" rx="92" ry="12" fill="url(#sh-reflection-fade)" opacity="0.38"/>
              <line x1="168" y1="1036" x2="274" y2="1036" stroke="#93c5fd" stroke-width="0.9" opacity="0.22" stroke-linecap="round"/>
              <!-- Right secondary puddle -->
              <ellipse cx="868" cy="1034" rx="104" ry="13" fill="url(#sh-reflection-fade)" opacity="0.44"/>
              <line x1="808" y1="1034" x2="928" y2="1034" stroke="#ffe5a3" stroke-width="1.0" opacity="0.28" stroke-linecap="round"/>
            </g>

            <!-- Grounded foreground wet shoreline rocks with #sh-shadow-ao -->
            <g id="sh-b21-rocks">
              <ellipse cx="142" cy="1068" rx="68" ry="10" fill="url(#sh-shadow-ao)" opacity="0.82"/>
              <path d="M84 1068 L114 1040 L166 1036 L196 1068 Z" fill="#0b1a2d"/>
              <path d="M114 1040 L166 1036 L196 1068 L152 1068 Z" fill="#173250" opacity="0.70"/>
              <path d="M114 1040 L166 1036 L196 1068" fill="none" stroke="#99f6e4" stroke-width="1.1" opacity="0.36"/>

              <ellipse cx="932" cy="1066" rx="76" ry="11" fill="url(#sh-shadow-ao)" opacity="0.84"/>
              <path d="M864 1066 L898 1034 L962 1028 L998 1066 Z" fill="#0c1c30"/>
              <path d="M898 1034 L962 1028 L998 1066 L944 1066 Z" fill="#214063" opacity="0.74"/>
              <path d="M898 1034 L962 1028 L998 1066" fill="none" stroke="#ffe5a3" stroke-width="1.2" opacity="0.46"/>
            </g>

            <!-- Grounded #sh-shadow-ao contact shadow & subtle leftward cast shadow under witness -->
            <path id="sh-b21-cast-shadow" d="M542 {gy + 1} L428 {gy + 14} Q420 {gy + 8} 436 {gy + 2} L532 {gy - 2} Z" fill="#02050c" opacity="0.54"/>
            <ellipse cx="540" cy="{gy + 2}" rx="58" ry="9" fill="url(#sh-shadow-ao)" opacity="0.88"/>

            {doves_svg}
            {motes_svg}
{build_articulated_figure("sh-b21", 540, gy, pose="standing", show_arms=True, scale=1.52, rim_color="#ffe5a3", facing="right")}
          </g>"""

    arc_step, arc_reps = capped_cycle(dur, 2.50)
    r_step, r_reps = capped_cycle(dur, 2.35)
    m_step, m_reps = capped_cycle(dur, 3.00)
    tweens = "\n".join([
        f'      tl.fromTo("#sh-b21-arc-group", {{ opacity: 0.78 }}, {{ opacity: 1.0, duration: {arc_step:.2f}, repeat: {arc_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b21-ray-main", {{ opacity: 0.16, scaleX: 0.94, transformOrigin: "50% 0%" }}, {{ opacity: 0.30, scaleX: 1.06, transformOrigin: "50% 0%", duration: {r_step:.2f}, repeat: {r_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b21-clouds-l", {{ x: 18 }}, {{ x: -28, duration: {dur:.2f}, ease: "power1.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b21-clouds-r", {{ x: -18 }}, {{ x: 28, duration: {dur:.2f}, ease: "power1.out", immediateRender: false }}, {t0:.2f});',
        f'      tl.fromTo("#sh-b21-mist", {{ scaleX: 0.92, opacity: 0.12, transformOrigin: "50% 50%" }}, {{ scaleX: 1.08, opacity: 0.22, transformOrigin: "50% 50%", duration: {m_step:.2f}, repeat: {m_reps}, yoyo: true, ease: "sine.inOut", immediateRender: false }}, {t0:.2f});',
        build_shadow_pulse_tweens("sh-b21-cast-shadow", t0, dur, period_s=2.60, shift_x=2.0, min_opacity=0.40, max_opacity=0.60, skew_deg=1.5),
        build_standing_gesture_tweens("sh-b21", t0, dur, gesture="dua", facing="right"),
        doves_tw,
        motes_tw,
    ])
    return markup, tweens
