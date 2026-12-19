"""Anatomically sculpted, articulated silhouette character rig for Split-Horizon reels.

Every joint (shoulder, elbow, wrist, hip, knee, ankle, lantern ring) is centered
explicitly at local ``(0, 0)`` with a matching circular joint cap so GSAP rotations
with ``transformOrigin: "0px 0px"`` stay 100% seamlessly connected at any angle.
"""

from __future__ import annotations


def _head_svg(prefix: str, rim_color: str = "#f4c465", facing: str = "right") -> str:
    """Sculpted 3/4 human head + subtle kufi/hood contour + directional rim highlight."""
    if facing == "left":
        contour = (
            "M4 -2 C9 -4 13 -10 13 -18 C13 -28 6 -34 -3 -34 "
            "C-11 -34 -16 -27 -15 -18 L-17 -13 L-14 -11 C-14 -6 -10 -2 -4 -1 Z"
        )
        rim = "M-3 -33 C-10 -33 -15 -26 -14 -18 L-16 -13 L-13 -10"
    else:
        contour = (
            "M-4 -2 C-10 -4 -14 -10 -14 -18 C-14 -28 -7 -34 2 -34 "
            "C10 -34 15 -27 14 -18 L17 -13 L14 -11 C13 -6 9 -2 3 -1 Z"
        )
        rim = "M2 -33 C10 -33 14 -26 14 -18 L16 -13 L13 -10"
    return f"""
                        <g id="{prefix}-head">
                          <path d="{contour}" fill="#05070c" stroke="none"/>
                          <path d="M-9 -27 Q0 -34 9 -26 Q3 -29 -9 -27 Z" fill="#0b101d" opacity="0.55"/>
                          <path id="{prefix}-head-rim" d="{rim}" fill="none" stroke="{rim_color}" stroke-width="2.3" stroke-linecap="round" opacity="0.92"/>
                        </g>"""


def _handheld_lantern_svg(prefix: str) -> str:
    """Ornate hanging Moroccan brass lantern pivoted cleanly at local (0, 0) in the hand."""
    return f"""
                          <g transform="translate(0, 26)">
                            <g id="{prefix}-lantern-wrap">
                              <circle cx="0" cy="0" r="2.2" fill="none" stroke="#f4c465" stroke-width="1.3"/>
                              <line x1="0" y1="2" x2="0" y2="12" stroke="#f4c465" stroke-width="1.6" opacity="0.88"/>
                              <circle id="{prefix}-lantern-halo" cx="0" cy="26" r="46" fill="url(#sh-gold-aura)" opacity="0.76"/>
                              <path d="M-6 12 Q0 7 6 12 Z" fill="#1b140c" stroke="#f4c465" stroke-width="1.2"/>
                              <path d="M-7 12 L7 12 L9 27 L6 35 L-6 35 L-9 27 Z" fill="#140f0a" stroke="#f4c465" stroke-width="1.4"/>
                              <polygon id="{prefix}-lantern-core" points="-4.5,15 4.5,15 5.5,26 0,31.5 -5.5,26" fill="#fffbeb" opacity="0.96"/>
                              <circle id="{prefix}-lantern-spark" cx="0" cy="23" r="10" fill="#f4c465" opacity="0.58" filter="url(#sh-bokeh-blur)"/>
                              <line x1="0" y1="12" x2="0" y2="34" stroke="#2a1d10" stroke-width="1.1" opacity="0.75"/>
                              <path d="M-4.5 35 L4.5 35 L0 40 Z" fill="#f4c465" opacity="0.86"/>
                            </g>
                          </g>"""


def _full_thobe_body_svg(
    prefix: str,
    *,
    head_markup: str,
    rim_color: str,
    arms_opacity: str,
    lantern_markup: str,
    legs_opacity: str,
) -> str:
    """Build the full-length floor-sweeping thobe silhouette shared by standing and walking poses."""
    return f"""
              <ellipse id="{prefix}-shadow" cx="0" cy="2" rx="38" ry="7" fill="#020409" opacity="0.68"/>
              <g id="{prefix}-pelvis">
                <g opacity="{legs_opacity}">
                  <g id="{prefix}-thigh-l"><path d="M-12 -52 L-2 -52 L-4 -18 L-13 -18 Z" fill="#05070c"/></g>
                  <g id="{prefix}-thigh-r"><path d="M2 -52 L12 -52 L13 -18 L4 -18 Z" fill="#05070c"/></g>
                  <g id="{prefix}-shin-l"><path d="M-12 -20 L-4 -20 L-5 -2 L-13 -2 Z" fill="#05070c"/></g>
                  <g id="{prefix}-shin-r"><path d="M4 -20 L12 -20 L13 -2 L5 -2 Z" fill="#05070c"/></g>
                  <g id="{prefix}-foot-l"><path d="M-15 -2 L-3 -2 L-1 1 L-16 1 Z" fill="#05070c"/></g>
                  <g id="{prefix}-foot-r"><path d="M4 -2 L16 -2 L19 1 L3 1 Z" fill="#05070c"/></g>
                </g>
                <g id="{prefix}-breath">
                  <g id="{prefix}-torso">
                    <!-- Sweeping outer cloak animated independently behind shoulders -->
                    <g transform="translate(-12, -116)">
                      <g id="{prefix}-cloak">
                        <path d="M4 0 C-12 22 -24 68 -28 116 C-12 120 0 116 10 110 C12 72 12 34 12 0 Z"
                              fill="#05070c" stroke="none"/>
                        <path d="M-26 114 C-20 68 -10 26 2 2" fill="none" stroke="{rim_color}" stroke-width="1.4" opacity="0.38"/>
                      </g>
                    </g>
                    <!-- Far left arm pivoted cleanly inside shoulder -->
                    <g transform="translate(-6, -108)"{arms_opacity}>
                      <g id="{prefix}-arm-l">
                        <circle cx="0" cy="0" r="5.2" fill="#05070c"/>
                        <path d="M-5 0 L5 0 L4.6 29 L-4.6 29 Z" fill="#05070c" stroke="none"/>
                        <g transform="translate(0, 29)">
                          <g id="{prefix}-forearm-l">
                            <circle cx="0" cy="0" r="4.4" fill="#05070c"/>
                            <path d="M-4.2 0 L4.2 0 L3.6 26 L-3.6 26 Z" fill="#05070c" stroke="none"/>
                            <g transform="translate(0, 26)">
                              <g id="{prefix}-hand-l">
                                <path d="M-4 0 C-5 5 -2 10 3 11 C6 11 7 6 4.5 1 Z" fill="#05070c" stroke="none"/>
                              </g>
                            </g>
                          </g>
                        </g>
                      </g>
                    </g>
                    <!-- Full sculpted thobe torso, waist contour, shoulders & neck -->
                    <path id="{prefix}-robe-skirt"
                          d="M-24 0 C-25 -34 -22 -74 -17 -116 C-12 -124 -6 -127 -5 -134 L6 -134 C7 -127 12 -124 17 -116 C22 -74 25 -34 24 0 C10 3 -10 3 -24 0 Z"
                          fill="#05070c" stroke="none"/>
                    <path id="{prefix}-robe-hem"
                          d="M-26 -4 Q-12 2 0 -3 Q12 2 26 -4 L28 2 Q12 5 0 2 Q-12 5 -28 2 Z"
                          fill="#05070c" stroke="none"/>
                    <path id="{prefix}-shoulder-rim" d="M6 -130 C13 -124 18 -112 20 -82"
                          fill="none" stroke="{rim_color}" stroke-width="1.9" stroke-linecap="round" opacity="0.68"/>
                    <g transform="translate(1, -134)">{head_markup}
                    </g>
                    <!-- Near right arm pivoted cleanly inside shoulder -->
                    <g transform="translate(8, -108)"{arms_opacity}>
                      <g id="{prefix}-arm-r">
                        <circle cx="0" cy="0" r="5.6" fill="#05070c"/>
                        <path d="M-5.4 0 L5.4 0 L5.0 29 L-5.0 29 Z" fill="#05070c" stroke="none"/>
                        <path d="M4.8 1 L4.6 27" fill="none" stroke="{rim_color}" stroke-width="1.4" stroke-linecap="round" opacity="0.52"/>
                        <g transform="translate(0, 29)">
                          <g id="{prefix}-forearm-r">
                            <circle cx="0" cy="0" r="4.6" fill="#05070c"/>
                            <path d="M-4.4 0 L4.4 0 L3.8 26 L-3.8 26 Z" fill="#05070c" stroke="none"/>
                            <path d="M3.8 1 L3.4 25" fill="none" stroke="{rim_color}" stroke-width="1.5" stroke-linecap="round" opacity="0.62"/>
                            <g transform="translate(0, 26)">
                              <g id="{prefix}-hand-r">
                                <path d="M-4.2 0 C-5 6 -2 11 3.8 12 C7 12 7.5 7 5 1.5 Z" fill="#05070c" stroke="none"/>
                                <path d="M4.6 2 C6.5 6 6 9.5 3.6 11" fill="none" stroke="{rim_color}" stroke-width="1.2" opacity="0.58"/>
                              </g>
                            </g>{lantern_markup}
                          </g>
                        </g>
                      </g>
                    </g>
                  </g>
                </g>
              </g>"""


def build_articulated_figure(
    prefix: str,
    cx: float,
    anchor_y: float,
    *,
    pose: str = "standing",
    show_arms: bool = True,
    scale: float = 1.55,
    rim_color: str = "#f4c465",
    carry_lantern: bool = False,
    facing: str = "right",
) -> str:
    """Build a detailed articulated human silhouette rig with seamless (0, 0) joint caps."""
    head_markup = _head_svg(prefix, rim_color=rim_color, facing=facing)

    if pose == "kneeling":
        # Ground contact at local y=0. Kneeling height ~118 local units (~183px at 1.55x).
        body_svg = f"""
              <ellipse id="{prefix}-shadow" cx="0" cy="2" rx="46" ry="7" fill="#020409" opacity="0.68"/>
              <g id="{prefix}-pelvis">
                <path id="{prefix}-robe-skirt"
                      d="M-34 1 C-36 -11 -26 -21 -14 -24 L14 -22 C28 -18 35 -9 31 1 C14 4 -14 4 -34 1 Z"
                      fill="#05070c" stroke="none"/>
                <path id="{prefix}-robe-hem"
                      d="M-36 1 Q-22 -5 -6 0 Q12 -4 31 1 Q10 5 -16 4 Z"
                      fill="#05070c" stroke="none"/>
                <g transform="translate(0, -14)">
                  <g id="{prefix}-breath">
                    <g id="{prefix}-torso">
                      <!-- Flowing back cloak draped down over kneeling heels -->
                      <g transform="translate(-12, -62)">
                        <g id="{prefix}-cloak">
                          <path d="M2 0 C-14 14 -24 44 -26 76 C-14 78 -4 74 4 70 C6 46 6 20 8 0 Z"
                                fill="#05070c" stroke="none"/>
                          <path d="M-24 74 C-22 44 -12 18 0 2" fill="none" stroke="{rim_color}" stroke-width="1.2" opacity="0.32"/>
                        </g>
                      </g>
                      <!-- Far left arm (pivoted cleanly inside shoulder at local (0,0)) -->
                      <g transform="translate(4, -56)">
                        <g id="{prefix}-arm-l">
                          <circle cx="0" cy="0" r="5.5" fill="#05070c"/>
                          <path d="M-5.5 0 L5.5 0 L5 24 L-5 24 Z" fill="#05070c" stroke="none"/>
                          <g transform="translate(0, 24)">
                            <g id="{prefix}-forearm-l">
                              <circle cx="0" cy="0" r="4.6" fill="#05070c"/>
                              <path d="M-4.6 0 L4.6 0 L3.8 22 L-3.8 22 Z" fill="#05070c" stroke="none"/>
                              <g transform="translate(0, 22)">
                                <g id="{prefix}-hand-l">
                                  <path d="M-4 0 C-5 5 -2 10 3 11 C6 11 7 7 5 1 Z" fill="#05070c" stroke="none"/>
                                </g>
                              </g>
                            </g>
                          </g>
                        </g>
                      </g>
                      <!-- Sculpted torso, draped collar & neck -->
                      <path d="M-19 6 C-21 -22 -20 -48 -15 -66 C-9 -73 -5 -74 -4 -80 L6 -80 C7 -74 11 -72 16 -65 C20 -46 19 -18 17 6 Z"
                            fill="#05070c" stroke="none"/>
                      <path id="{prefix}-shoulder-rim" d="M6 -76 C12 -71 17 -62 18 -46"
                            fill="none" stroke="{rim_color}" stroke-width="1.7" stroke-linecap="round" opacity="0.62"/>
                      <g transform="translate(1, -80)">{head_markup}
                      </g>
                      <!-- Near right arm (pivoted cleanly inside shoulder at local (0,0) with seamless joint caps) -->
                      <g transform="translate(8, -54)">
                        <g id="{prefix}-arm-r">
                          <circle cx="0" cy="0" r="6.2" fill="#05070c"/>
                          <path d="M-6 0 L6 0 L5.5 25 L-5.5 25 Z" fill="#05070c" stroke="none"/>
                          <path d="M5.4 2 L5.0 23" fill="none" stroke="{rim_color}" stroke-width="1.3" stroke-linecap="round" opacity="0.48"/>
                          <g transform="translate(0, 25)">
                            <g id="{prefix}-forearm-r">
                              <circle cx="0" cy="0" r="5.0" fill="#05070c"/>
                              <path d="M-5 0 L5 0 L4.2 23 L-4.2 23 Z" fill="#05070c" stroke="none"/>
                              <path d="M4.5 1 L3.8 22" fill="none" stroke="{rim_color}" stroke-width="1.4" stroke-linecap="round" opacity="0.58"/>
                              <g transform="translate(0, 23)">
                                <g id="{prefix}-hand-r">
                                  <path d="M-4.5 0 C-5.5 6 -2 11 4 12 C7.5 12 8 7.5 5.5 1.5 Z" fill="#05070c" stroke="none"/>
                                  <path d="M5 2 C7 6 6.5 10 4 11.5" fill="none" stroke="{rim_color}" stroke-width="1.2" stroke-linecap="round" opacity="0.55"/>
                                </g>
                              </g>
                            </g>
                          </g>
                        </g>
                      </g>
                    </g>
                  </g>
                </g>
                <g opacity="0">
                  <g id="{prefix}-thigh-l"><rect x="-3" y="0" width="6" height="16" fill="#05070c"/></g>
                  <g id="{prefix}-thigh-r"><rect x="-3" y="0" width="6" height="16" fill="#05070c"/></g>
                  <g id="{prefix}-shin-l"><rect x="-3" y="0" width="6" height="16" fill="#05070c"/></g>
                  <g id="{prefix}-shin-r"><rect x="-3" y="0" width="6" height="16" fill="#05070c"/></g>
                  <g id="{prefix}-foot-l"><rect x="-3" y="0" width="6" height="4" fill="#05070c"/></g>
                  <g id="{prefix}-foot-r"><rect x="-3" y="0" width="6" height="4" fill="#05070c"/></g>
                </g>
              </g>"""
    elif pose == "walking":
        arms_opacity = "" if show_arms else ' opacity="0"'
        lantern_markup = _handheld_lantern_svg(prefix) if (carry_lantern and show_arms) else ""
        # Canonical right-facing full-length thobe rig grounded at local y=0 (matching standing height 134);
        # facing == "left" mirrors cleanly around {prefix}-fig via <g transform="scale(-1, 1)">.
        head_walk = _head_svg(prefix, rim_color=rim_color, facing="right")
        body_svg = _full_thobe_body_svg(
            prefix,
            head_markup=head_walk,
            rim_color=rim_color,
            arms_opacity=arms_opacity,
            lantern_markup=lantern_markup,
            legs_opacity="0",
        )
    else:
        arms_opacity = "" if show_arms else ' opacity="0"'
        lantern_markup = _handheld_lantern_svg(prefix) if (carry_lantern and show_arms) else ""
        body_svg = _full_thobe_body_svg(
            prefix,
            head_markup=head_markup,
            rim_color=rim_color,
            arms_opacity=arms_opacity,
            lantern_markup=lantern_markup,
            legs_opacity="0.95",
        )

    if pose == "walking" and facing == "left":
        return f"""
          <g id="{prefix}-anchor" transform="translate({cx}, {anchor_y}) scale({scale})">
            <g transform="scale(-1, 1)">
              <g id="{prefix}-fig">{body_svg}
              </g>
            </g>
          </g>"""
    return f"""
          <g id="{prefix}-anchor" transform="translate({cx}, {anchor_y}) scale({scale})">
            <g id="{prefix}-fig">{body_svg}
            </g>
          </g>"""
