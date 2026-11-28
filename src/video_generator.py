"""FFmpeg-based content video generator combining progressive highlight frames with audio."""

from __future__ import annotations

import inspect
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import requests

import src.image_generator as image_generator
from src.models import PostContent
from src.sources.tts_client import (
    DEFAULT_GEMINI_TTS_MODEL,
    DEFAULT_GEMINI_TTS_VOICE,
    DEFAULT_TTS_STYLE,
    synthesize_arabic_audio,
)

DEFAULT_FFMPEG_FALLBACK = Path(r"C:\ffmpeg\bin\ffmpeg.exe")
DEFAULT_DURATION_FALLBACK = 10.0
_DURATION_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
_SILENCE_START_RE = re.compile(r"silence_start:\s*([-+]?\d+(?:\.\d+)?)")
_SILENCE_END_RE = re.compile(r"silence_end:\s*([-+]?\d+(?:\.\d+)?)")
_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
_MAJOR_PUNCT = frozenset(".؟?!؛;\n")
_MINOR_PUNCT = frozenset("،,:—-")
_CLAUSE_PUNCT = frozenset("؟،.:!;؛")


def find_ffmpeg() -> str:
    """Locate the ffmpeg executable on PATH or at C:\\ffmpeg\\bin\\ffmpeg.exe."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    if DEFAULT_FFMPEG_FALLBACK.is_file():
        return str(DEFAULT_FFMPEG_FALLBACK)
    raise RuntimeError(
        "FFmpeg executable not found on PATH or at C:\\ffmpeg\\bin\\ffmpeg.exe"
    )


def _find_ffprobe(ffmpeg_bin: str) -> str | None:
    """Locate ffprobe as a sibling of ffmpeg_bin or on PATH."""
    ffmpeg_path = Path(ffmpeg_bin)
    for name in ("ffprobe.exe", "ffprobe"):
        candidate = ffmpeg_path.with_name(name)
        if candidate.is_file():
            return str(candidate)
    return shutil.which("ffprobe")


def download_audio(
    audio_url: str,
    dest_path: str | Path,
    timeout: int = 30,
) -> Path:
    """Download an audio file from audio_url into dest_path."""
    if not audio_url or not audio_url.strip():
        raise ValueError("audio_url must not be empty")

    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    response = requests.get(audio_url, timeout=timeout)
    response.raise_for_status()
    dest.write_bytes(response.content)
    return dest


def probe_audio_duration(
    audio_path: str | Path,
    ffmpeg_bin: str | None = None,
) -> float:
    """Return audio duration in seconds via ffprobe/ffmpeg, or 10.0s fallback."""
    resolved_ffmpeg = ffmpeg_bin or find_ffmpeg()
    target = str(audio_path)

    ffprobe_bin = _find_ffprobe(resolved_ffmpeg)
    if ffprobe_bin:
        try:
            probe = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    target,
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if probe.returncode == 0 and probe.stdout.strip():
                value = float(probe.stdout.strip())
                if value > 0:
                    return value
        except (OSError, ValueError, subprocess.SubprocessError):
            pass

    try:
        info = subprocess.run(
            [resolved_ffmpeg, "-i", target],
            capture_output=True,
            text=True,
            timeout=15,
        )
        match = _DURATION_RE.search(info.stderr or "")
        if match:
            hours, minutes, seconds = match.groups()
            total = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
            if total > 0:
                return total
    except (OSError, ValueError, subprocess.SubprocessError):
        pass

    return DEFAULT_DURATION_FALLBACK


def build_filter_complex(
    duration: float,
    width: int = 1080,
    height: int = 1350,
    fps: int = 60,
) -> str:
    """Build the FFmpeg filter_complex graph for a clean bottom progress bar only."""
    safe_duration = max(0.5, float(duration))
    return (
        f"[0:v]fps={fps},format=yuv420p[bg];"
        f"color=c=#e5c158@0.95:s={width}x6:r={fps},format=rgba[bar];"
        f"[bg][bar]overlay=x='min(0,-W+(t/{safe_duration:.3f})*W)':"
        f"y=H-6:shortest=1[vout]"
    )


def _detect_speech_bounds(
    audio_path: str | Path,
    duration: float,
    ffmpeg_bin: str | None = None,
) -> dict[str, Any]:
    """Detect leading/trailing silence and internal pauses via FFmpeg silencedetect."""
    safe_duration = max(0.05, float(duration))
    fallback: dict[str, Any] = {
        "t_start": 0.0,
        "t_end": safe_duration,
        "pauses": [],
    }

    try:
        resolved_ffmpeg = ffmpeg_bin or find_ffmpeg()
        proc = subprocess.run(
            [
                resolved_ffmpeg,
                "-i",
                str(audio_path),
                "-af",
                "silencedetect=noise=-30dB:d=0.12",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, RuntimeError, subprocess.SubprocessError):
        return fallback

    if proc.returncode != 0:
        return fallback

    stderr = proc.stderr or ""
    intervals: list[tuple[float, float]] = []
    current_start: float | None = None

    for line in stderr.splitlines():
        start_match = _SILENCE_START_RE.search(line)
        if start_match:
            current_start = max(0.0, min(float(start_match.group(1)), safe_duration))
            continue
        end_match = _SILENCE_END_RE.search(line)
        if end_match:
            end_val = max(0.0, min(float(end_match.group(1)), safe_duration))
            start_val = 0.0 if current_start is None else current_start
            if end_val > start_val:
                intervals.append((start_val, end_val))
            current_start = None

    if current_start is not None and safe_duration > current_start:
        intervals.append((current_start, safe_duration))

    if not intervals:
        return fallback

    t_start = 0.0
    t_end = safe_duration
    pauses: list[tuple[float, float]] = []

    for start_val, end_val in intervals:
        if start_val <= 0.05 and t_start == 0.0:
            t_start = end_val
        elif end_val >= safe_duration - 0.05 and start_val > t_start:
            t_end = min(t_end, start_val)
        else:
            pauses.append((start_val, end_val))

    if t_end - t_start < 0.2:
        return fallback

    internal_pauses = [
        (s, e) for s, e in pauses if s > t_start and e < t_end and (e - s) > 0.0
    ]
    return {
        "t_start": t_start,
        "t_end": t_end,
        "pauses": internal_pauses,
    }


def _word_spoken_weight(word: str) -> float:
    """Estimate relative spoken duration weight for a word including punctuation pauses."""
    base = _ARABIC_DIACRITICS_RE.sub("", word)
    core = "".join(
        ch for ch in base if ch not in _MAJOR_PUNCT and ch not in _MINOR_PUNCT
    )
    weight = float(max(1, len(core)))
    if any(ch in _MAJOR_PUNCT for ch in word):
        weight += 4.0
    elif any(ch in _MINOR_PUNCT for ch in word):
        weight += 2.0
    return weight


def _distribute_weights_across_frames(
    word_weights: list[float],
    num_frames: int,
) -> list[float]:
    """Integrate per-word weights across uniform frame slices in word space."""
    if num_frames <= 0:
        return []
    total_words = len(word_weights)
    if total_words == 0:
        return [1.0] * num_frames

    frame_weights: list[float] = []
    for i in range(num_frames):
        a = i * total_words / num_frames
        b = (i + 1) * total_words / num_frames
        j_start = int(a)
        j_end = min(total_words - 1, int(b))
        acc = 0.0
        for j in range(j_start, j_end + 1):
            overlap = min(b, j + 1.0) - max(a, float(j))
            if overlap > 0.0:
                acc += overlap * word_weights[j]
        frame_weights.append(max(acc, 1e-6))
    return frame_weights


def _split_words_into_clauses(spoken_text: str) -> list[list[str]]:
    """Split spoken text into word lists per clause on punctuation or newlines."""
    clauses: list[list[str]] = []
    for line in spoken_text.splitlines():
        line_words = line.split()
        if not line_words:
            continue
        current: list[str] = []
        for word in line_words:
            current.append(word)
            if any(ch in _CLAUSE_PUNCT for ch in word):
                clauses.append(current)
                current = []
        if current:
            clauses.append(current)
    return clauses


def _match_clause_boundaries_to_pauses(
    clauses: list[list[str]],
    num_frames: int,
    frame_weights: list[float],
    t_start: float,
    t_end: float,
    pauses: list[tuple[float, float]],
) -> list[tuple[int, float, float]]:
    """Monotonically match clause boundaries to internal speech pauses in [t_start, t_end]."""
    total_words = sum(len(c) for c in clauses)
    if len(clauses) < 2 or total_words == 0 or num_frames < 2:
        return []

    active_speech = t_end - t_start
    total_weight = sum(frame_weights) or 1.0
    valid_pauses = sorted(
        (ps, pe) for ps, pe in pauses if t_start < ps < pe < t_end
    )
    if not valid_pauses:
        return []

    boundaries: list[tuple[int, float]] = []
    cum_words = 0
    for clause in clauses[:-1]:
        cum_words += len(clause)
        k_b = max(1, min(num_frames - 1, round((cum_words / total_words) * num_frames)))
        expected_t = t_start + active_speech * (sum(frame_weights[:k_b]) / total_weight)
        boundaries.append((k_b, expected_t))

    tolerance = max(1.5, 0.20 * active_speech)
    candidates: list[tuple[float, int, int, int, float, float]] = []
    for b_idx, (k_b, expected_t) in enumerate(boundaries):
        for p_idx, (ps, pe) in enumerate(valid_pauses):
            dist = abs(((ps + pe) / 2.0) - expected_t)
            if dist <= tolerance:
                candidates.append((dist, b_idx, p_idx, k_b, ps, pe))

    candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    chosen: list[tuple[int, int, int, float, float]] = []
    for _, b_idx, p_idx, k_b, ps, pe in candidates:
        if any(
            cb == b_idx
            or cp == p_idx
            or (cb < b_idx and (cp >= p_idx or ck >= k_b or cpe > ps))
            or (cb > b_idx and (cp <= p_idx or ck <= k_b or cps < pe))
            for cb, cp, ck, cps, cpe in chosen
        ):
            continue
        chosen.append((b_idx, p_idx, k_b, ps, pe))

    chosen.sort(key=lambda item: item[0])
    return [(k_b, ps, pe) for _, _, k_b, ps, pe in chosen]


def _compute_frame_durations(
    post: PostContent,
    num_frames: int,
    duration: float,
    speech_bounds: dict[str, Any] | None = None,
) -> list[float]:
    """Compute per-frame durations aligned to speech bounds, word weights, and clause pauses."""
    if num_frames <= 0:
        raise ValueError("num_frames must be positive")
    safe_duration = max(0.05, float(duration))
    if num_frames == 1:
        return [safe_duration]

    bounds = speech_bounds or {}
    t_start = max(0.0, min(float(bounds.get("t_start", 0.0)), safe_duration))
    t_end = max(t_start, min(float(bounds.get("t_end", safe_duration)), safe_duration))
    pauses: list[tuple[float, float]] = list(bounds.get("pauses") or [])

    leading_silence = t_start
    trailing_silence = max(0.0, safe_duration - t_end)
    active_speech = t_end - t_start

    if active_speech <= 0.05:
        return [safe_duration / num_frames] * num_frames

    is_misconception = post.content_type == "misconception" and bool(post.question_ar)
    spoken_text = (
        f"{post.question_ar}\n{post.arabic_text}"
        if is_misconception
        else post.arabic_text
    )
    clauses = _split_words_into_clauses(spoken_text)
    words = [w for clause in clauses for w in clause]

    word_weights = [_word_spoken_weight(w) for w in words]
    frame_weights = _distribute_weights_across_frames(word_weights, num_frames)
    total_weight = sum(frame_weights) or 1.0

    matched_anchors = (
        _match_clause_boundaries_to_pauses(
            clauses=clauses,
            num_frames=num_frames,
            frame_weights=frame_weights,
            t_start=t_start,
            t_end=t_end,
            pauses=pauses,
        )
        if len(clauses) >= 2 and pauses
        else []
    )

    if matched_anchors:
        durations = []
        prev_k = 0
        prev_t = t_start
        for k_b, p_start, p_end in matched_anchors:
            seg_w = frame_weights[prev_k:k_b]
            seg_total = sum(seg_w) or 1.0
            seg_speech_time = max(0.05 * len(seg_w), p_start - prev_t)
            seg_durs = [seg_speech_time * (w / seg_total) for w in seg_w]
            seg_durs[-1] += max(0.0, p_end - p_start)
            durations.extend(seg_durs)
            prev_k = k_b
            prev_t = p_end

        tail_w = frame_weights[prev_k:]
        tail_total = sum(tail_w) or 1.0
        tail_speech_time = max(0.05 * len(tail_w), t_end - prev_t)
        durations.extend(tail_speech_time * (w / tail_total) for w in tail_w)
    else:
        durations = [active_speech * (w / total_weight) for w in frame_weights]

    durations[0] += leading_silence
    durations[-1] += trailing_silence

    min_dur = 0.05
    if safe_duration > min_dur * num_frames:
        excess = [max(0.0, d - min_dur) for d in durations]
        total_excess = sum(excess)
        if total_excess > 0:
            scale = (safe_duration - min_dur * num_frames) / total_excess
            durations = [min_dur + e * scale for e in excess]
    else:
        durations = [max(min_dur, d) for d in durations]

    return durations


def _write_concat_file(
    frames: list[Path],
    duration: float,
    concat_path: Path,
    frame_durations: list[float] | None = None,
) -> Path:
    """Write an FFmpeg concat demuxer file distributing duration across frames."""
    if not frames:
        raise ValueError("frames must not be empty")

    if frame_durations is not None:
        if len(frame_durations) != len(frames):
            raise ValueError(
                f"frame_durations length ({len(frame_durations)}) must match frames ({len(frames)})"
            )
        resolved_durations = [max(0.05, float(d)) for d in frame_durations]
    else:
        uniform = max(0.05, float(duration) / len(frames))
        resolved_durations = [uniform] * len(frames)

    lines: list[str] = []
    for frame, frame_duration in zip(frames, resolved_durations):
        posix_path = Path(frame).resolve().as_posix().replace("'", "'\\''")
        lines.append(f"file '{posix_path}'")
        lines.append(f"duration {frame_duration:.6f}")

    # Repeat the last frame once without duration for FFmpeg concat demuxer safety.
    last_posix = Path(frames[-1]).resolve().as_posix().replace("'", "'\\''")
    lines.append(f"file '{last_posix}'")

    concat_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return concat_path


def generate_content_video(
    post: PostContent,
    output_path: str | Path,
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1350,
    fps: int = 60,
    image_path: str | Path | None = None,
    max_steps: int = 64,
    theme: str | None = None,
    tts_voice: str = DEFAULT_GEMINI_TTS_VOICE,
    tts_model: str = DEFAULT_GEMINI_TTS_MODEL,
    tts_style: str = DEFAULT_TTS_STYLE,
) -> Path:
    """Render an MP4 video from progressive word-highlight frames and recitation or TTS audio."""
    ffmpeg_bin = find_ffmpeg()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="content_video_") as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)

        if post.audio_url and post.audio_url.strip():
            tmp_audio = tmp_dir / "audio.mp3"
            download_audio(post.audio_url, tmp_audio)
        else:
            tmp_audio = tmp_dir / "audio.wav"
            spoken_text = (
                f"{post.question_ar}\n{post.arabic_text}"
                if post.content_type == "misconception" and post.question_ar
                else post.arabic_text
            )
            synthesize_arabic_audio(
                spoken_text,
                tmp_audio,
                voice=tts_voice,
                model=tts_model,
                style=tts_style,
            )
        duration = probe_audio_duration(tmp_audio, ffmpeg_bin=ffmpeg_bin)

        frame_kwargs: dict[str, object] = {
            "branding": branding,
            "width": width,
            "height": height,
        }
        target_fn = getattr(
            image_generator.generate_video_highlight_frames,
            "side_effect",
            None,
        )
        if not callable(target_fn):
            target_fn = image_generator.generate_video_highlight_frames
        frame_params = inspect.signature(target_fn).parameters
        has_varkw = any(
            p.kind == inspect.Parameter.VAR_KEYWORD for p in frame_params.values()
        )
        if "max_steps" in frame_params or has_varkw:
            frame_kwargs["max_steps"] = max_steps
        if theme is not None and ("mood" in frame_params or has_varkw):
            frame_kwargs["mood"] = theme
        if "image_format" in frame_params or has_varkw:
            frame_kwargs["image_format"] = "jpeg"

        frames = image_generator.generate_video_highlight_frames(
            post,
            tmp_dir,
            **frame_kwargs,
        )
        if not frames and image_path is not None and Path(image_path).is_file():
            frames = [Path(image_path)]
        if not frames:
            raise RuntimeError("No video highlight frames were generated")

        speech_bounds = _detect_speech_bounds(
            tmp_audio,
            duration=duration,
            ffmpeg_bin=ffmpeg_bin,
        )
        frame_durations = _compute_frame_durations(
            post=post,
            num_frames=len(frames),
            duration=duration,
            speech_bounds=speech_bounds,
        )
        concat_file = _write_concat_file(
            frames=frames,
            duration=duration,
            concat_path=tmp_dir / "concat.txt",
            frame_durations=frame_durations,
        )
        filter_complex = build_filter_complex(
            duration=duration,
            width=width,
            height=height,
            fps=fps,
        )

        cmd = [
            ffmpeg_bin,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-i",
            str(tmp_audio),
            "-filter_complex",
            filter_complex,
            "-map",
            "[vout]",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "23",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-r",
            str(fps),
            "-shortest",
            "-movflags",
            "+faststart",
            str(out),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(
                f"FFmpeg video render failed (exit {result.returncode}): "
                f"{(result.stderr or '')[-500:]}"
            )
        return out


def generate_quran_video(
    post: PostContent,
    output_path: str | Path,
    branding: str = "Daily Guidance • هداية يومية",
    width: int = 1080,
    height: int = 1350,
    fps: int = 60,
    image_path: str | Path | None = None,
) -> Path:
    """Backward-compatible wrapper around generate_content_video."""
    return generate_content_video(
        post=post,
        output_path=output_path,
        branding=branding,
        width=width,
        height=height,
        fps=fps,
        image_path=image_path,
    )
