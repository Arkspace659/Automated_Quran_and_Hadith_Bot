"""Project builder that assembles a complete HyperFrames 9:16 reel directory."""

from __future__ import annotations

import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path

from src.hyperframes_reel.director import ScenePlan, direct_reel_scenes
from src.hyperframes_reel.figurative_scenes import (
    render_figurative_scene,
    select_figurative_scene,
)
from src.hyperframes_reel.highlights import (
    highlight_keywords_ar,
    highlight_keywords_en,
)
from src.hyperframes_reel.sfx import build_sfx_schedule, ensure_sfx_library
from src.hyperframes_reel.split_horizon import (
    compute_voiceover_start,
    render_split_horizon_index_html,
)
from src.hyperframes_reel.templates import (
    ReelRenderContext,
    SceneTiming,
    render_hook_html,
    render_index_html,
    render_outro_html,
    render_story_html,
)
from src.models import PostContent
from src.sources.audio_mastering import (
    detect_speech_bounds,
    extract_audio_envelope,
    extract_word_timestamps,
)

DEFAULT_FONTS_DIR = Path(__file__).resolve().parent.parent / "templates" / "fonts"
DEFAULT_GSAP_PATH = Path(__file__).resolve().parent.parent.parent / "assets" / "vendor" / "gsap.min.js"
LOCAL_GSAP_REL_SRC = "assets/vendor/gsap.min.js"
CDN_GSAP_SRC = "https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"
DEFAULT_WIDTH = 1080
DEFAULT_HEIGHT = 1920
DEFAULT_FPS = 30
DEFAULT_HOOK_DURATION = 3.0
DEFAULT_OUTRO_DURATION = 3.0
DEFAULT_STORY_DURATION = 8.0

# Uniform per-content-type metadata table (no duplicated if/elif branches).
CONTENT_STYLE_MAP: dict[str, dict[str, str]] = {
    "quran": {
        "badge": "QURAN • القرآن الكريم",
        "outro_cta": "تَدَبَّرْ وَشَارِكْ • Reflect & Share",
        "accent": "#f4c465",
    },
    "hadith": {
        "badge": "SAHIH HADITH • حديث شريف",
        "outro_cta": "اتَّبِعِ السُّنَّةَ • Live the Sunnah",
        "accent": "#f4c465",
    },
    "rabbana_dua": {
        "badge": "RABBANA DUA • دعاء قرآني",
        "outro_cta": "آمِين يَا رَبَّ الْعَالَمِينَ • Ameen",
        "accent": "#f7cf7d",
    },
    "seerah": {
        "badge": "SEERAH • السيرة النبوية",
        "outro_cta": "سِيرَةُ النَّبِيِّ ﷺ • Lessons from Seerah",
        "accent": "#eab85c",
    },
    "misconception": {
        "badge": "CLARIFYING • تصحيح المفاهيم",
        "outro_cta": "الْحَقُّ وَاضِحٌ • Clarity in Faith",
        "accent": "#f4c465",
    },
    "dua": {
        "badge": "SUPPLICATION • دعاء مأثور",
        "outro_cta": "آمِين • Share this Dua",
        "accent": "#f4c465",
    },
    "calendar": {
        "badge": "ISLAMIC REMINDER • تذكير",
        "outro_cta": "بَارَكَ اللَّهُ فِيكُمْ • Blessed Days",
        "accent": "#f4c465",
    },
}


@dataclass(frozen=True)
class ReelSpec:
    """Resolved timing and asset paths for a built HyperFrames reel project."""

    project_dir: Path
    total_duration: float
    hook: SceneTiming
    story: SceneTiming
    outro: SceneTiming
    voiceover_path: Path | None
    bgm_path: Path | None
    figurative_scene: str = "traveler_dawn"
    style: str = "default"
    width: int = DEFAULT_WIDTH
    height: int = DEFAULT_HEIGHT
    fps: int = DEFAULT_FPS


def probe_wav_duration(audio_path: str | Path, fallback: float = DEFAULT_STORY_DURATION) -> float:
    """Return audio duration in seconds using wave header or ffprobe fallback."""
    target = Path(audio_path)
    if not target.is_file():
        return fallback

    if target.suffix.lower() == ".wav":
        try:
            with wave.open(str(target), "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                if rate > 0 and frames > 0:
                    return round(frames / float(rate), 3)
        except (wave.Error, EOFError, OSError):
            pass

    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        try:
            res = subprocess.run(
                [
                    ffprobe,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    str(target),
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if res.returncode == 0 and res.stdout.strip():
                val = float(res.stdout.strip())
                if val > 0:
                    return round(val, 3)
        except (OSError, ValueError, subprocess.SubprocessError):
            pass

    return fallback


def compute_scene_timings(
    audio_duration: float | None,
    hook_duration: float = DEFAULT_HOOK_DURATION,
    outro_duration: float = DEFAULT_OUTRO_DURATION,
) -> tuple[SceneTiming, SceneTiming, SceneTiming, SceneTiming | None, float]:
    """Compute non-overlapping hook, story, outro, and voiceover timings."""
    story_base = audio_duration if (audio_duration and audio_duration > 0) else DEFAULT_STORY_DURATION
    story_dur = round(max(6.0, story_base + 0.8), 2)

    hook = SceneTiming(start=0.0, duration=round(hook_duration, 2))
    story = SceneTiming(start=hook.end, duration=story_dur)
    outro = SceneTiming(start=story.end, duration=round(outro_duration, 2))
    total = round(outro.end, 2)

    voiceover = None
    if audio_duration and audio_duration > 0:
        voiceover = SceneTiming(start=round(story.start + 0.2, 2), duration=round(audio_duration, 2))

    return hook, story, outro, voiceover, total


def _copy_fonts(project_dir: Path, fonts_dir: Path = DEFAULT_FONTS_DIR) -> None:
    """Copy bundled Arabic/Latin woff2 & ttf fonts into <project_dir>/assets/fonts/."""
    dest_dir = project_dir / "assets" / "fonts"
    dest_dir.mkdir(parents=True, exist_ok=True)
    if not fonts_dir.is_dir():
        return
    for pattern in ("*.woff2", "*.ttf"):
        for font_file in fonts_dir.glob(pattern):
            shutil.copy2(font_file, dest_dir / font_file.name)


def _copy_gsap(project_dir: Path, gsap_path: Path = DEFAULT_GSAP_PATH) -> str:
    """Copy bundled gsap.min.js into <project_dir>/assets/vendor/ and return script src."""
    if not gsap_path.is_file():
        return CDN_GSAP_SRC
    dest_dir = project_dir / "assets" / "vendor"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file = dest_dir / "gsap.min.js"
    if gsap_path.resolve() != dest_file.resolve():
        shutil.copy2(gsap_path, dest_file)
    return LOCAL_GSAP_REL_SRC


def _first_clause(text: str, max_chars: int) -> str:
    cleaned = " ".join((text or "").split())
    if len(cleaned) <= max_chars:
        return cleaned
    clipped = cleaned[:max_chars].rsplit(" ", 1)[0].strip()
    return f"{clipped}…" if clipped else cleaned[:max_chars]


def _resolve_hook_texts(post: PostContent) -> tuple[str, str]:
    """Extract concise opening hook Arabic/English text for the given PostContent."""
    hook_ar = (getattr(post, "hook_ar", "") or "").strip()
    hook_en = (getattr(post, "hook_en", "") or "").strip()
    if hook_ar or hook_en:
        return (
            hook_ar or _first_clause(post.arabic_text, 72),
            hook_en or _first_clause(post.english_text, 90),
        )

    if post.content_type == "misconception" and (post.question_ar or post.question_en):
        ar = post.question_ar.strip() or _first_clause(post.arabic_text, 70)
        en = post.question_en.strip() or _first_clause(post.english_text, 90)
        return ar, en

    if post.series_label or post.occasion_tag:
        tag = post.series_label or post.occasion_tag
        ar = _first_clause(post.arabic_text, 72)
        en = f"{tag} — {_first_clause(post.english_text, 75)}"
        return ar, en

    return _first_clause(post.arabic_text, 72), _first_clause(post.english_text, 90)


def build_reel_project(
    post: PostContent,
    project_dir: str | Path,
    voiceover_path: str | Path | None = None,
    bgm_path: str | Path | None = None,
    branding: str = "Daily Guidance • هداية يومية",
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    fps: int = DEFAULT_FPS,
    fonts_dir: Path = DEFAULT_FONTS_DIR,
    style: str = "default",
    min_duration: float = 40.0,
    max_duration: float = 60.0,
    pace: str = "auto",
    enable_sfx: bool = True,
) -> ReelSpec:
    """Assemble a complete HyperFrames 9:16 reel project on disk."""
    root = Path(project_dir)
    comp_dir = root / "compositions"
    audio_dir = root / "assets" / "audio"
    comp_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)

    _copy_fonts(root, fonts_dir=fonts_dir)
    gsap_src = _copy_gsap(root)

    copied_vo: Path | None = None
    audio_dur: float | None = None
    if voiceover_path is not None and Path(voiceover_path).is_file():
        copied_vo = audio_dir / "voiceover.wav"
        if Path(voiceover_path).resolve() != copied_vo.resolve():
            shutil.copy2(voiceover_path, copied_vo)
        audio_dur = probe_wav_duration(copied_vo)

    copied_bgm: Path | None = None
    bgm_rel_src: str | None = None
    if bgm_path is not None and Path(bgm_path).is_file():
        src_bgm = Path(bgm_path)
        bgm_dest_dir = audio_dir / "bgm"
        bgm_dest_dir.mkdir(parents=True, exist_ok=True)
        copied_bgm = bgm_dest_dir / src_bgm.name
        if src_bgm.resolve() != copied_bgm.resolve():
            shutil.copy2(src_bgm, copied_bgm)
        bgm_rel_src = f"assets/audio/bgm/{src_bgm.name}"

    if style == "split_horizon":
        cap_max = max(1.0, float(max_duration))
        cap_min = min(cap_max, max(0.0, float(min_duration)))
        pad = 0.8 if cap_min >= 30.0 else 0.5
        raw_total = round(audio_dur + pad, 2) if (audio_dur and audio_dur > 0) else max(12.0, cap_min)
        total_dur = round(min(cap_max, max(cap_min, raw_total)), 2)
        _split_horizon_outros = {
            "quran": "صدق الله العظيم",
            "hadith": "صلّوا على النبي ﷺ",
            "seerah": "صلّوا على النبي ﷺ",
            "dua": "اللهم آمين",
            "rabbana_dua": "اللهم آمين",
        }
        outro_cta = (getattr(post, "outro_cta", "") or "").strip() or _split_horizon_outros.get(
            post.content_type, "اللهم آمين"
        )
        scene_plan: ScenePlan = direct_reel_scenes(
            post.arabic_text,
            post.english_text,
            content_type=post.content_type,
            topic_tag=getattr(post, "topic_tag", "") or "",
            total_duration=total_dur,
            pace_override=pace,
        )
        resolved_pace = scene_plan.pace
        speech_bounds: list[tuple[float, float]] | None = None
        word_timestamps: list[tuple[str, float, float]] | None = None
        audio_envelope: list[float] | None = None
        if copied_vo is not None:
            try:
                speech_bounds = detect_speech_bounds(copied_vo)
            except (OSError, RuntimeError, ValueError):
                speech_bounds = None
            ar_words = post.arabic_text.strip().split()
            if ar_words:
                try:
                    word_timestamps = extract_word_timestamps(copied_vo, expected_words=ar_words)
                except (OSError, RuntimeError, ValueError):
                    word_timestamps = None
            try:
                audio_envelope = extract_audio_envelope(copied_vo, fps=fps)
            except (OSError, RuntimeError, ValueError):
                audio_envelope = None
        vo_start = compute_voiceover_start(total_dur, audio_dur) if copied_vo is not None else 0.0
        sfx_cues = None
        if enable_sfx:
            ensure_sfx_library(audio_dir / "sfx")
            sfx_cues = build_sfx_schedule(total_dur, pace=resolved_pace, scene_ids=scene_plan.scene_ids)
        (root / "index.html").write_text(
            render_split_horizon_index_html(
                width=width,
                height=height,
                fps=fps,
                total_duration=total_dur,
                arabic_text=post.arabic_text.strip(),
                english_text=post.english_text.strip(),
                reference_ar=f"• {post.reference_ar.strip()} •",
                reference_en=post.reference_en.strip().upper(),
                creator_handle=branding,
                outro_cta=outro_cta,
                has_voiceover=copied_vo is not None,
                voiceover_duration=audio_dur,
                voiceover_start=vo_start,
                speech_bounds=speech_bounds,
                word_timestamps=word_timestamps,
                bgm_rel_src=bgm_rel_src,
                pace=resolved_pace,
                content_type=post.content_type,
                audio_envelope=audio_envelope,
                sfx_cues=sfx_cues,
                scene_plan=scene_plan,
                gsap_src=gsap_src,
            ),
            encoding="utf-8",
        )
        full_slot = SceneTiming(start=0.0, duration=total_dur)
        return ReelSpec(
            project_dir=root,
            total_duration=total_dur,
            hook=full_slot,
            story=full_slot,
            outro=full_slot,
            voiceover_path=copied_vo,
            bgm_path=copied_bgm,
            figurative_scene="split_horizon",
            style="split_horizon",
            width=width,
            height=height,
            fps=fps,
        )

    hook_t, story_t, outro_t, vo_t, total_dur = compute_scene_timings(audio_dur)
    style = CONTENT_STYLE_MAP.get(post.content_type, CONTENT_STYLE_MAP["quran"])
    hook_ar_plain, hook_en_plain = _resolve_hook_texts(post)
    figurative_scene = select_figurative_scene(post.content_type, post.topic_tag)
    figurative_svg, figurative_tweens = render_figurative_scene(
        figurative_scene,
        hook_end=hook_t.end,
        story_end=story_t.end,
        total_duration=total_dur,
    )

    ctx = ReelRenderContext(
        width=width,
        height=height,
        fps=fps,
        total_duration=total_dur,
        hook=hook_t,
        story=story_t,
        outro=outro_t,
        voiceover=vo_t,
        bgm_rel_src=bgm_rel_src,
        content_type=post.content_type,
        badge_label=style["badge"],
        hook_ar_html=highlight_keywords_ar(hook_ar_plain, max_highlights=2),
        hook_en_html=highlight_keywords_en(hook_en_plain, max_highlights=2),
        story_ar_html=highlight_keywords_ar(post.arabic_text, max_highlights=3),
        story_en_html=highlight_keywords_en(post.english_text, max_highlights=3),
        hook_ar_plain=hook_ar_plain,
        hook_en_plain=hook_en_plain,
        story_ar_plain=post.arabic_text.strip(),
        story_en_plain=post.english_text.strip(),
        reference_ar=f"• {post.reference_ar.strip()} •",
        reference_en=post.reference_en.strip().upper(),
        narrator_en=post.narrator_en.strip(),
        creator_handle=branding,
        outro_cta=style["outro_cta"],
        accent_color=style["accent"],
        figurative_svg=figurative_svg,
        figurative_tweens=figurative_tweens,
        gsap_src=gsap_src,
    )

    (root / "index.html").write_text(render_index_html(ctx), encoding="utf-8")
    (comp_dir / "hook.html").write_text(render_hook_html(ctx), encoding="utf-8")
    (comp_dir / "story.html").write_text(render_story_html(ctx), encoding="utf-8")
    (comp_dir / "outro.html").write_text(render_outro_html(ctx), encoding="utf-8")

    return ReelSpec(
        project_dir=root,
        total_duration=total_dur,
        hook=hook_t,
        story=story_t,
        outro=outro_t,
        voiceover_path=copied_vo,
        bgm_path=copied_bgm,
        figurative_scene=figurative_scene,
        width=width,
        height=height,
        fps=fps,
    )
