"""HTML/CSS/GSAP template renderers for the 9:16 HyperFrames reel."""

from __future__ import annotations

import html
import json
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class SceneTiming:
    """Timing window in seconds for a single composition or audio clip."""

    start: float
    duration: float

    @property
    def end(self) -> float:
        return round(self.start + self.duration, 3)


@dataclass(frozen=True)
class ReelRenderContext:
    """All resolved data needed to render index.html and sub-compositions."""

    width: int
    height: int
    fps: int
    total_duration: float
    hook: SceneTiming
    story: SceneTiming
    outro: SceneTiming
    voiceover: SceneTiming | None
    bgm_rel_src: str | None
    content_type: str
    badge_label: str
    hook_ar_html: str
    hook_en_html: str
    story_ar_html: str
    story_en_html: str
    hook_ar_plain: str
    hook_en_plain: str
    story_ar_plain: str
    story_en_plain: str
    reference_ar: str
    reference_en: str
    narrator_en: str
    creator_handle: str
    outro_cta: str
    accent_color: str = "#f4c465"
    bg_indigo: str = "#0b1026"
    bg_amber: str = "#2b1a12"
    bg_dawn: str = "#3d2c4a"
    figurative_svg: str = ""
    figurative_tweens: str = ""
    gsap_src: str = "https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"


_SHARED_FONT_FACES = """
@font-face {
  font-family: 'Amiri';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('assets/fonts/amiri-arabic-400.woff2') format('woff2');
}
@font-face {
  font-family: 'Amiri';
  font-style: normal;
  font-weight: 700;
  font-display: swap;
  src: url('assets/fonts/amiri-arabic-700.woff2') format('woff2');
}
@font-face {
  font-family: 'Inter';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('assets/fonts/inter-latin-400.woff2') format('woff2');
}
@font-face {
  font-family: 'Inter';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('assets/fonts/inter-latin-500.woff2') format('woff2');
}
@font-face {
  font-family: 'Inter';
  font-style: normal;
  font-weight: 600;
  font-display: swap;
  src: url('assets/fonts/inter-latin-600.woff2') format('woff2');
}
@font-face {
  font-family: 'Inter';
  font-style: normal;
  font-weight: 700;
  font-display: swap;
  src: url('assets/fonts/inter-latin-700.woff2') format('woff2');
}
""".strip()

_SHARED_SCENE_CSS = """
#root {
  position: absolute;
  inset: 0;
  overflow: hidden;
  font-family: 'Inter', sans-serif;
  color: #ffffff;
}
.upper-caption-band {
  position: absolute;
  top: 16.5%;
  left: 96px;
  right: 96px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 20px;
}
.arabic-caption {
  direction: rtl;
  font-family: 'Amiri', serif;
  font-weight: 700;
  font-size: 56px;
  line-height: 1.55;
  color: #ffffff;
  text-shadow: 0 4px 24px rgba(0, 0, 0, 0.72), 0 2px 6px rgba(0, 0, 0, 0.85);
  margin: 0;
}
.english-caption {
  font-family: 'Inter', sans-serif;
  font-weight: 500;
  font-size: 32px;
  line-height: 1.42;
  color: rgba(248, 250, 252, 0.92);
  text-shadow: 0 3px 16px rgba(0, 0, 0, 0.7);
  margin: 0;
  max-width: 860px;
}
.gold-hl {
  color: var(--accent_color, #f4c465);
  text-shadow: 0 0 24px rgba(244, 196, 101, 0.45), 0 3px 12px rgba(0, 0, 0, 0.8);
}
.citation-block {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}
.citation-ar {
  direction: rtl;
  font-family: 'Amiri', serif;
  font-size: 28px;
  font-weight: 700;
  color: var(--accent_color, #f4c465);
  opacity: 0.95;
}
.citation-en {
  font-family: 'Inter', sans-serif;
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: rgba(244, 196, 101, 0.82);
}
.creator-badge-wrap {
  position: absolute;
  top: 82%;
  left: 0;
  right: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}
.creator-emblem {
  width: 58px;
  height: 58px;
  border-radius: 50%;
  border: 2px solid rgba(244, 196, 101, 0.72);
  background: radial-gradient(circle at 35% 35%, rgba(244, 196, 101, 0.25), rgba(11, 16, 38, 0.85));
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 24px rgba(244, 196, 101, 0.25);
}
.creator-diamond {
  width: 18px;
  height: 18px;
  border: 2px solid var(--accent_color, #f4c465);
  transform: rotate(45deg);
}
.creator-handle {
  font-family: 'Inter', sans-serif;
  font-size: 20px;
  font-weight: 500;
  letter-spacing: 0.08em;
  color: rgba(255, 255, 255, 0.78);
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.75);
}
""".strip()


def _build_variables_json(ctx: ReelRenderContext) -> str:
    variables = [
        {"id": "badge_label", "type": "string", "label": "Content Badge", "default": ctx.badge_label},
        {"id": "hook_ar", "type": "string", "label": "Hook Arabic", "default": ctx.hook_ar_plain},
        {"id": "hook_en", "type": "string", "label": "Hook English", "default": ctx.hook_en_plain},
        {"id": "story_ar", "type": "string", "label": "Story Arabic", "default": ctx.story_ar_plain},
        {"id": "story_en", "type": "string", "label": "Story English", "default": ctx.story_en_plain},
        {"id": "reference_ar", "type": "string", "label": "Reference Arabic", "default": ctx.reference_ar},
        {"id": "reference_en", "type": "string", "label": "Reference English", "default": ctx.reference_en},
        {"id": "creator_handle", "type": "string", "label": "Creator Badge", "default": ctx.creator_handle},
        {"id": "outro_cta", "type": "string", "label": "Outro CTA", "default": ctx.outro_cta},
        {"id": "accent_color", "type": "color", "label": "Accent Gold", "default": ctx.accent_color},
        {"id": "bg_indigo", "type": "color", "label": "Midnight Indigo", "default": ctx.bg_indigo},
        {"id": "bg_amber", "type": "color", "label": "Warm Amber", "default": ctx.bg_amber},
        {"id": "bg_dawn", "type": "color", "label": "Pastel Dawn", "default": ctx.bg_dawn},
    ]
    return html.escape(json.dumps(variables, ensure_ascii=False), quote=True)


def _generate_particles(count: int = 18, seed: int = 42) -> tuple[str, str]:
    """Generate deterministic particle DOM elements and GSAP fromTo tweens."""
    rng = random.Random(seed)
    dom_parts: list[str] = []
    tween_parts: list[str] = []
    for idx in range(count):
        left_px = rng.randint(80, 1000)
        start_y = rng.randint(1200, 1880)
        size_px = rng.randint(4, 11)
        rise_dist = rng.randint(420, 900)
        start_t = round(rng.uniform(0.0, 4.0), 2)
        dur_t = round(rng.uniform(5.0, 9.5), 2)
        max_op = round(rng.uniform(0.35, 0.85), 2)
        dom_parts.append(
            f'        <div id="particle-{idx}" class="particle" '
            f'style="left:{left_px}px;top:{start_y}px;width:{size_px}px;height:{size_px}px;"></div>'
        )
        tween_parts.append(
            f'      tl.fromTo("#particle-{idx}", '
            f'{{ y: 0, opacity: 0 }}, '
            f'{{ y: -{rise_dist}, opacity: {max_op}, duration: {dur_t}, ease: "sine.inOut" }}, '
            f'{start_t});'
        )
    return "\n".join(dom_parts), "\n".join(tween_parts)


def render_index_html(ctx: ReelRenderContext) -> str:
    """Render the root index.html composition."""
    vars_attr = _build_variables_json(ctx)
    particles_dom, particles_js = _generate_particles()

    voiceover_tag = ""
    if ctx.voiceover is not None:
        voiceover_tag = (
            f'\n      <audio\n'
            f'        id="voiceover"\n'
            f'        class="clip"\n'
            f'        src="assets/audio/voiceover.wav"\n'
            f'        data-start="{ctx.voiceover.start:.2f}"\n'
            f'        data-duration="{ctx.voiceover.duration:.2f}"\n'
            f'        data-track-index="4"\n'
            f'        data-volume="1"\n'
            f'      ></audio>'
        )

    bgm_tag = ""
    if ctx.bgm_rel_src:
        bgm_tag = (
            f'\n      <audio\n'
            f'        id="bgm"\n'
            f'        class="clip"\n'
            f'        src="{html.escape(ctx.bgm_rel_src, quote=True)}"\n'
            f'        data-start="0"\n'
            f'        data-duration="{ctx.total_duration:.2f}"\n'
            f'        data-track-index="5"\n'
            f'        data-volume="0.14"\n'
            f'        data-fade-in="1.0"\n'
            f'        data-fade-out="1.5"\n'
            f'      ></audio>'
        )

    amber_start = max(0.5, round(ctx.story.start * 0.85, 2))
    amber_dur = max(2.0, round(ctx.story.duration * 0.55, 2))
    dawn_start = max(amber_start + 1.0, round(ctx.outro.start - 2.0, 2))
    dawn_dur = max(1.5, round(ctx.total_duration - dawn_start, 2))

    return f"""<!DOCTYPE html>
<html lang="en" data-composition-variables="{vars_attr}">
  <head>
    <meta charset="utf-8" />
    <title>{html.escape(ctx.badge_label)}</title>
    <script src="{html.escape(ctx.gsap_src, quote=True)}"></script>
    <style>
      html, body {{
        margin: 0;
        padding: 0;
        width: 100%;
        height: 100%;
        background: #0b1026;
        overflow: hidden;
      }}
      #mood-stage {{
        position: absolute;
        inset: 0;
        z-index: 0;
        overflow: hidden;
      }}
      .mood-layer {{
        position: absolute;
        inset: 0;
      }}
      #bg-indigo {{
        background: radial-gradient(circle at 50% 20%, #1c2856 0%, var(--bg_indigo, #0b1026) 68%, #050713 100%);
      }}
      #bg-amber {{
        opacity: 0;
        background: radial-gradient(circle at 50% 72%, rgba(200, 138, 50, 0.45) 0%, var(--bg_amber, #2b1a12) 55%, #0b1026 100%);
      }}
      #bg-dawn {{
        opacity: 0;
        background: linear-gradient(180deg, #1b2244 0%, var(--bg_dawn, #3d2c4a) 52%, #d99b66 100%);
      }}
      #light-ray {{
        position: absolute;
        top: -120px;
        left: 50%;
        width: 720px;
        height: 1200px;
        margin-left: -360px;
        background: radial-gradient(ellipse at top, rgba(244, 196, 101, 0.22) 0%, rgba(244, 196, 101, 0) 70%);
        pointer-events: none;
      }}
      .particle {{
        position: absolute;
        border-radius: 50%;
        background: radial-gradient(circle, #ffe5a3 0%, rgba(244, 196, 101, 0.15) 75%, transparent 100%);
        box-shadow: 0 0 12px rgba(244, 196, 101, 0.6);
        opacity: 0;
      }}
      #hook, #story, #outro {{
        z-index: 2;
      }}
      #figurative-stage {{
        position: absolute;
        top: 36%;
        height: 41%;
        left: 0;
        right: 0;
        z-index: 1;
        pointer-events: none;
        overflow: hidden;
      }}
      #figurative-stage svg {{
        width: 100%;
        height: 100%;
        display: block;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{ctx.total_duration:.2f}"
      data-width="{ctx.width}"
      data-height="{ctx.height}"
      data-fps="{ctx.fps}"
    >
      <div id="mood-stage" data-layout-ignore="true">
        <div id="bg-indigo" class="mood-layer"></div>
        <div id="bg-amber" class="mood-layer"></div>
        <div id="bg-dawn" class="mood-layer"></div>
        <div id="light-ray"></div>
{particles_dom}
      </div>
{ctx.figurative_svg}

      <div
        id="hook"
        data-composition-id="hook"
        data-composition-src="compositions/hook.html"
        data-start="{ctx.hook.start:.2f}"
        data-duration="{ctx.hook.duration:.2f}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="{ctx.width}"
        data-height="{ctx.height}"
      ></div>

      <div
        id="story"
        data-composition-id="story"
        data-composition-src="compositions/story.html"
        data-start="{ctx.story.start:.2f}"
        data-duration="{ctx.story.duration:.2f}"
        data-track-index="2"
        data-track-kind="graphics"
        data-width="{ctx.width}"
        data-height="{ctx.height}"
      ></div>

      <div
        id="outro"
        data-composition-id="outro"
        data-composition-src="compositions/outro.html"
        data-start="{ctx.outro.start:.2f}"
        data-duration="{ctx.outro.duration:.2f}"
        data-track-index="3"
        data-track-kind="graphics"
        data-width="{ctx.width}"
        data-height="{ctx.height}"
      ></div>{voiceover_tag}{bgm_tag}
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#bg-amber", {{ opacity: 0 }}, {{ opacity: 0.92, duration: {amber_dur:.2f}, ease: "power1.inOut" }}, {amber_start:.2f});
      tl.fromTo("#bg-dawn", {{ opacity: 0 }}, {{ opacity: 0.88, duration: {dawn_dur:.2f}, ease: "power1.inOut" }}, {dawn_start:.2f});
      tl.fromTo("#light-ray", {{ opacity: 0.35, scale: 0.94 }}, {{ opacity: 0.85, scale: 1.08, duration: {ctx.total_duration:.2f}, ease: "sine.inOut" }}, 0);
{particles_js}
{ctx.figurative_tweens}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def render_hook_html(ctx: ReelRenderContext) -> str:
    """Render compositions/hook.html (opening hook scene, visible from frame 0)."""
    dur = ctx.hook.duration
    fade_out_at = max(0.5, round(dur - 0.35, 2))
    return f"""<template>
  <style>
    {_SHARED_FONT_FACES}
    {_SHARED_SCENE_CSS}
    #hook-arabic {{
      font-size: 58px;
    }}
  </style>
  <div id="root" data-composition-id="hook" data-width="{ctx.width}" data-height="{ctx.height}">
    <div id="hook-badge" class="clip" data-start="0" data-duration="{dur:.2f}">
      <div class="upper-caption-band">
        <p id="hook-arabic" class="arabic-caption">{ctx.hook_ar_html}</p>
        <p id="hook-english" class="english-caption">{ctx.hook_en_html}</p>
      </div>
    </div>

    <div id="hook-creator" class="clip" data-start="0" data-duration="{dur:.2f}">
      <div class="creator-badge-wrap">
        <div class="creator-emblem"><div class="creator-diamond"></div></div>
        <span class="creator-handle" data-var-text="creator_handle">{html.escape(ctx.creator_handle)}</span>
      </div>
    </div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#hook-badge .upper-caption-band", {{ opacity: 0.88, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0);
    tl.fromTo("#hook-badge .upper-caption-band", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.3, ease: "power2.in", immediateRender: false }}, {fade_out_at:.2f});
    window.__timelines["hook"] = tl;
  </script>
</template>
"""


def render_story_html(ctx: ReelRenderContext) -> str:
    """Render compositions/story.html (core verse/hadith/dua/seerah/misconception scene)."""
    dur = ctx.story.duration
    fade_out_at = max(1.0, round(dur - 0.45, 2))
    narrator_block = ""
    if ctx.narrator_en:
        narrator_block = f'\n        <span class="citation-en">{html.escape(ctx.narrator_en)}</span>'

    return f"""<template>
  <style>
    {_SHARED_FONT_FACES}
    {_SHARED_SCENE_CSS}
    #story-arabic {{
      font-size: 52px;
      line-height: 1.62;
    }}
    #story-english {{
      font-size: 30px;
      line-height: 1.45;
    }}
  </style>
  <div id="root" data-composition-id="story" data-width="{ctx.width}" data-height="{ctx.height}">
    <div id="story-caption" class="clip" data-start="0" data-duration="{dur:.2f}">
      <div class="upper-caption-band">
        <p id="story-arabic" class="arabic-caption">{ctx.story_ar_html}</p>
        <p id="story-english" class="english-caption">{ctx.story_en_html}</p>
        <div class="citation-block">
          <span class="citation-ar" data-var-text="reference_ar">{html.escape(ctx.reference_ar)}</span>
          <span class="citation-en" data-var-text="reference_en">{html.escape(ctx.reference_en)}</span>{narrator_block}
        </div>
      </div>
    </div>

    <div id="story-creator" class="clip" data-start="0" data-duration="{dur:.2f}">
      <div class="creator-badge-wrap">
        <div class="creator-emblem"><div class="creator-diamond"></div></div>
        <span class="creator-handle" data-var-text="creator_handle">{html.escape(ctx.creator_handle)}</span>
      </div>
    </div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#story-arabic", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.65, ease: "power3.out" }}, 0.1);
    tl.fromTo("#story-english", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.65, ease: "power3.out" }}, 0.35);
    tl.fromTo("#story-caption .citation-block", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.out" }}, 0.7);
    tl.fromTo("#story-caption .upper-caption-band", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.35, ease: "power2.in", immediateRender: false }}, {fade_out_at:.2f});
    window.__timelines["story"] = tl;
  </script>
</template>
"""


def render_outro_html(ctx: ReelRenderContext) -> str:
    """Render compositions/outro.html (dawn reflection & creator emblem)."""
    dur = ctx.outro.duration
    return f"""<template>
  <style>
    {_SHARED_FONT_FACES}
    {_SHARED_SCENE_CSS}
    #outro-cta {{
      font-family: 'Amiri', serif;
      font-size: 48px;
      font-weight: 700;
      color: #ffffff;
      text-shadow: 0 4px 24px rgba(0, 0, 0, 0.65);
      margin: 0;
    }}
  </style>
  <div id="root" data-composition-id="outro" data-width="{ctx.width}" data-height="{ctx.height}">
    <div id="outro-card" class="clip" data-start="0" data-duration="{dur:.2f}">
      <div class="upper-caption-band">
        <p id="outro-cta" data-var-text="outro_cta">{html.escape(ctx.outro_cta)}</p>
        <div class="citation-block">
          <span class="citation-ar" data-var-text="reference_ar">{html.escape(ctx.reference_ar)}</span>
          <span class="citation-en" data-var-text="reference_en">{html.escape(ctx.reference_en)}</span>
        </div>
      </div>
    </div>

    <div id="outro-creator" class="clip" data-start="0" data-duration="{dur:.2f}">
      <div class="creator-badge-wrap">
        <div class="creator-emblem"><div class="creator-diamond"></div></div>
        <span class="creator-handle" data-var-text="creator_handle">{html.escape(ctx.creator_handle)}</span>
      </div>
    </div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#outro-card .upper-caption-band", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 0.1);
    tl.fromTo("#outro-creator .creator-emblem", {{ scale: 0.92 }}, {{ scale: 1.06, duration: {max(0.8, dur - 0.2):.2f}, ease: "sine.inOut" }}, 0.1);
    window.__timelines["outro"] = tl;
  </script>
</template>
"""
