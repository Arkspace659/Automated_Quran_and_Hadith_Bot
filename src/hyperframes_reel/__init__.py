"""HyperFrames 9:16 vertical reel project builder."""

from src.hyperframes_reel.builder import (
    CONTENT_STYLE_MAP,
    ReelSpec,
    SceneTiming,
    build_reel_project,
    compute_scene_timings,
    probe_wav_duration,
)
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.highlights import (
    elongate_andalusi_word,
    highlight_keywords_ar,
    highlight_keywords_en,
)
from src.hyperframes_reel.sfx import (
    SfxCue,
    build_sfx_schedule,
    ensure_sfx_library,
)
from src.hyperframes_reel.split_horizon import chunk_bilingual_captions

__all__ = [
    "CONTENT_STYLE_MAP",
    "ReelSpec",
    "SceneTiming",
    "SfxCue",
    "build_articulated_figure",
    "build_reel_project",
    "build_sfx_schedule",
    "chunk_bilingual_captions",
    "compute_scene_timings",
    "elongate_andalusi_word",
    "ensure_sfx_library",
    "highlight_keywords_ar",
    "highlight_keywords_en",
    "probe_wav_duration",
]
