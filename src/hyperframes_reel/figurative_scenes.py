"""Layered SVG + GSAP figurative storytelling scenes for 9:16 HyperFrames reels."""

from __future__ import annotations

FIGURATIVE_SCENES: tuple[str, ...] = (
    "traveler_dawn",
    "mushaf_light",
    "desert_caravan",
    "mosque_prayer",
)

_TOPIC_SCENE_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("patience", "traveler_dawn"),
    ("hardship", "traveler_dawn"),
    ("burden", "traveler_dawn"),
    ("trial", "traveler_dawn"),
    ("steadfast", "traveler_dawn"),
    ("hope", "traveler_dawn"),
    ("quran", "mushaf_light"),
    ("revelation", "mushaf_light"),
    ("guidance", "mushaf_light"),
    ("knowledge", "mushaf_light"),
    ("wisdom", "mushaf_light"),
    ("hijrah", "desert_caravan"),
    ("journey", "desert_caravan"),
    ("desert", "desert_caravan"),
    ("caravan", "desert_caravan"),
    ("migration", "desert_caravan"),
    ("prayer", "mosque_prayer"),
    ("dua", "mosque_prayer"),
    ("mercy", "mosque_prayer"),
    ("forgive", "mosque_prayer"),
    ("worship", "mosque_prayer"),
    ("ramadan", "mosque_prayer"),
    ("jumuah", "mosque_prayer"),
)

_CONTENT_TYPE_DEFAULT_SCENE: dict[str, str] = {
    "quran": "mushaf_light",
    "seerah": "desert_caravan",
    "misconception": "traveler_dawn",
    "hadith": "mosque_prayer",
    "rabbana_dua": "mosque_prayer",
    "dua": "mosque_prayer",
    "calendar": "mosque_prayer",
}


def select_figurative_scene(content_type: str, topic_tag: str = "") -> str:
    """Map content_type and topic_tag uniformly to one of the 4 figurative scenes."""
    tag = (topic_tag or "").strip().lower()
    if tag:
        for keyword, scene in _TOPIC_SCENE_KEYWORDS:
            if keyword in tag:
                return scene
    return _CONTENT_TYPE_DEFAULT_SCENE.get(content_type, "traveler_dawn")


def _traveler_dawn_scene(hook_end: float, story_end: float, total_duration: float) -> tuple[str, str]:
    story_dur = max(1.0, round(story_end - hook_end, 2))
    outro_dur = max(0.8, round(total_duration - story_end, 2))
    svg = """
      <div id="figurative-stage" data-layout-ignore="true">
        <svg viewBox="0 0 1080 780" width="1080" height="780" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="td-dawn-glow" cx="50%" cy="68%" r="48%">
              <stop offset="0%" stop-color="#f7cf7d" stop-opacity="0.85"/>
              <stop offset="55%" stop-color="#d99b66" stop-opacity="0.3"/>
              <stop offset="100%" stop-color="#0b1026" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle id="td-horizon-sun" cx="540" cy="520" r="240" fill="url(#td-dawn-glow)"/>
          <path d="M0 640 Q240 530 480 610 T1080 580 L1080 780 L0 780 Z" fill="#101733" opacity="0.85"/>
          <path d="M0 690 Q340 610 680 675 T1080 650 L1080 780 L0 780 Z" fill="#070a18"/>
          <g id="td-doorway" opacity="0.2">
            <path d="M470 670 L470 470 Q540 390 610 470 L610 670 Z" fill="#f4c465" opacity="0.28"/>
            <path d="M490 670 L490 485 Q540 420 590 485 L590 670 Z" fill="#ffe5a3" opacity="0.42"/>
          </g>
          <g id="td-traveler">
            <circle cx="310" cy="560" r="18" fill="#050713"/>
            <path d="M292 582 Q310 578 326 592 L334 662 L292 662 Z" fill="#050713"/>
            <path d="M276 588 L302 572 L296 635" stroke="#f4c465" stroke-width="3" fill="none" opacity="0.55"/>
          </g>
        </svg>
      </div>"""
    tweens = f"""      tl.fromTo("#td-horizon-sun", {{ opacity: 0.25, scale: 0.85 }}, {{ opacity: 0.95, scale: 1.15, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0);
      tl.fromTo("#td-traveler", {{ x: 0, y: 14, opacity: 0.85 }}, {{ x: 215, y: 0, opacity: 1, duration: {story_dur:.2f}, ease: "power1.inOut" }}, {hook_end:.2f});
      tl.fromTo("#td-doorway", {{ opacity: 0.15 }}, {{ opacity: 0.95, duration: {outro_dur:.2f}, ease: "power2.out" }}, {story_end - 0.8:.2f});"""
    return svg, tweens


def _mushaf_light_scene(hook_end: float, story_end: float, total_duration: float) -> tuple[str, str]:
    story_dur = max(1.0, round(story_end - hook_end, 2))
    svg = """
      <div id="figurative-stage" data-layout-ignore="true">
        <svg viewBox="0 0 1080 780" width="1080" height="780" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="ml-nur" cx="50%" cy="60%" r="50%">
              <stop offset="0%" stop-color="#ffe5a3" stop-opacity="0.75"/>
              <stop offset="60%" stop-color="#f4c465" stop-opacity="0.18"/>
              <stop offset="100%" stop-color="#0b1026" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle id="ml-aura" cx="540" cy="460" r="270" fill="url(#ml-nur)"/>
          <g id="ml-rays" opacity="0.35">
            <polygon points="540,470 360,90 450,90" fill="#f4c465" opacity="0.18"/>
            <polygon points="540,470 500,70 580,70" fill="#ffe5a3" opacity="0.24"/>
            <polygon points="540,470 630,90 720,90" fill="#f4c465" opacity="0.18"/>
          </g>
          <g id="ml-mushaf">
            <path d="M330 480 Q435 450 540 495 Q645 450 750 480 L735 585 Q640 555 540 595 Q440 555 345 585 Z" fill="#131b3a" stroke="#f4c465" stroke-width="3"/>
            <line x1="540" y1="495" x2="540" y2="595" stroke="#f4c465" stroke-width="2.5" opacity="0.8"/>
            <path d="M440 605 L640 605 L610 665 L470 665 Z" fill="#090d20" stroke="#f4c465" stroke-width="2" opacity="0.9"/>
          </g>
          <circle id="ml-star-left" cx="290" cy="310" r="6" fill="#ffe5a3"/>
          <circle id="ml-star-right" cx="790" cy="290" r="7" fill="#f4c465"/>
        </svg>
      </div>"""
    tweens = f"""      tl.fromTo("#ml-aura", {{ opacity: 0.3, scale: 0.88 }}, {{ opacity: 0.95, scale: 1.12, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0);
      tl.fromTo("#ml-rays", {{ opacity: 0.18, y: 20 }}, {{ opacity: 0.72, y: -12, duration: {story_dur:.2f}, ease: "power2.out" }}, {hook_end:.2f});
      tl.fromTo("#ml-mushaf", {{ y: 18, opacity: 0.78 }}, {{ y: 0, opacity: 1, duration: 0.9, ease: "power3.out" }}, 0.15);
      tl.fromTo("#ml-star-left", {{ opacity: 0.2, y: 12 }}, {{ opacity: 0.9, y: -18, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0);
      tl.fromTo("#ml-star-right", {{ opacity: 0.25, y: 10 }}, {{ opacity: 0.95, y: -22, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0.2);"""
    return svg, tweens


def _desert_caravan_scene(hook_end: float, story_end: float, total_duration: float) -> tuple[str, str]:
    story_dur = max(1.0, round(story_end - hook_end, 2))
    svg = """
      <div id="figurative-stage" data-layout-ignore="true">
        <svg viewBox="0 0 1080 780" width="1080" height="780" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="dc-horizon" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#f4c465" stop-opacity="0.32"/>
              <stop offset="100%" stop-color="#0b1026" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <rect x="0" y="340" width="1080" height="320" fill="url(#dc-horizon)" opacity="0.7"/>
          <g id="dc-crescent">
            <path d="M775 205 A55 55 0 1 0 835 280 A44 44 0 1 1 775 205 Z" fill="#f7cf7d"/>
          </g>
          <path d="M0 570 Q280 480 560 560 T1080 540 L1080 780 L0 780 Z" fill="#141a35"/>
          <g id="dc-caravan">
            <path d="M220 555 Q232 528 248 548 L266 530 Q276 528 282 545 L292 552 L292 572 L222 572 Z" fill="#060814"/>
            <path d="M335 560 Q346 536 360 554 L375 538 Q384 536 389 552 L398 558 L398 576 L337 576 Z" fill="#060814"/>
          </g>
          <path d="M0 645 Q380 575 760 640 T1080 620 L1080 780 L0 780 Z" fill="#060814"/>
        </svg>
      </div>"""
    tweens = f"""      tl.fromTo("#dc-crescent", {{ opacity: 0.55, y: 12 }}, {{ opacity: 1, y: -8, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0);
      tl.fromTo("#dc-caravan", {{ x: -40, opacity: 0.8 }}, {{ x: 340, opacity: 1, duration: {story_dur + 1.5:.2f}, ease: "none" }}, {max(0.0, hook_end - 0.5):.2f});"""
    return svg, tweens


def _mosque_prayer_scene(hook_end: float, story_end: float, total_duration: float) -> tuple[str, str]:
    story_dur = max(1.0, round(story_end - hook_end, 2))
    svg = """
      <div id="figurative-stage" data-layout-ignore="true">
        <svg viewBox="0 0 1080 780" width="1080" height="780" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="mp-lantern-glow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#ffe5a3" stop-opacity="0.9"/>
              <stop offset="55%" stop-color="#f4c465" stop-opacity="0.25"/>
              <stop offset="100%" stop-color="#0b1026" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle id="mp-arch-glow" cx="540" cy="490" r="240" fill="url(#mp-lantern-glow)"/>
          <g id="mp-silhouette">
            <rect x="210" y="340" width="32" height="320" fill="#070a18"/>
            <polygon points="204,340 226,285 248,340" fill="#070a18"/>
            <rect x="838" y="340" width="32" height="320" fill="#070a18"/>
            <polygon points="832,340 854,285 876,340" fill="#070a18"/>
            <path d="M320 660 L320 500 Q540 330 760 500 L760 660 Z" fill="#070a18"/>
            <path d="M455 660 L455 535 Q540 460 625 535 L625 660 Z" fill="#f4c465" opacity="0.26"/>
            <rect x="0" y="655" width="1080" height="125" fill="#050713"/>
          </g>
          <g id="mp-lantern">
            <line x1="540" y1="80" x2="540" y2="255" stroke="#f4c465" stroke-width="2.5" opacity="0.75"/>
            <polygon points="520,255 560,255 572,295 540,335 508,295" fill="#f7cf7d" opacity="0.9"/>
          </g>
        </svg>
      </div>"""
    tweens = f"""      tl.fromTo("#mp-arch-glow", {{ opacity: 0.35, scale: 0.88 }}, {{ opacity: 0.95, scale: 1.1, duration: {total_duration:.2f}, ease: "sine.inOut" }}, 0);
      tl.fromTo("#mp-lantern", {{ y: -10, opacity: 0.75 }}, {{ y: 8, opacity: 1, duration: {story_dur:.2f}, ease: "sine.inOut" }}, {hook_end:.2f});
      tl.fromTo("#mp-silhouette", {{ opacity: 0.85 }}, {{ opacity: 1, duration: 1.0, ease: "power2.out" }}, 0);"""
    return svg, tweens


_SCENE_RENDERERS = {
    "traveler_dawn": _traveler_dawn_scene,
    "mushaf_light": _mushaf_light_scene,
    "desert_caravan": _desert_caravan_scene,
    "mosque_prayer": _mosque_prayer_scene,
}


def render_figurative_scene(
    scene_name: str,
    hook_end: float,
    story_end: float,
    total_duration: float,
) -> tuple[str, str]:
    """Return (svg_html, gsap_tweens_js) for the requested figurative scene."""
    renderer = _SCENE_RENDERERS.get(scene_name, _traveler_dawn_scene)
    return renderer(hook_end=hook_end, story_end=story_end, total_duration=total_duration)
