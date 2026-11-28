"""FFmpeg-based content video generator combining progressive highlight frames with audio."""

from __future__ import annotations

import inspect
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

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
    fps: int = 24,
) -> str:
    """Build the FFmpeg filter_complex graph for a clean bottom progress bar only."""
    safe_duration = max(0.5, float(duration))
    return (
        f"[0:v]fps={fps},format=yuv420p[bg];"
        f"color=c=#e5c158@0.95:s={width}x6:r={fps},format=rgba[bar];"
        f"[bg][bar]overlay=x='min(0,-W+(t/{safe_duration:.3f})*W)':"
        f"y=H-6:shortest=1[vout]"
    )


def _write_concat_file(
    frames: list[Path],
    duration: float,
    concat_path: Path,
) -> Path:
    """Write an FFmpeg concat demuxer file distributing duration across frames."""
    if not frames:
        raise ValueError("frames must not be empty")

    frame_duration = max(0.05, float(duration) / len(frames))
    lines: list[str] = []
    for frame in frames:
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
    fps: int = 24,
    image_path: str | Path | None = None,
    max_steps: int = 24,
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
            synthesize_arabic_audio(
                post.arabic_text,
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

        frames = image_generator.generate_video_highlight_frames(
            post,
            tmp_dir,
            **frame_kwargs,
        )
        if not frames and image_path is not None and Path(image_path).is_file():
            frames = [Path(image_path)]
        if not frames:
            raise RuntimeError("No video highlight frames were generated")

        concat_file = _write_concat_file(
            frames=frames,
            duration=duration,
            concat_path=tmp_dir / "concat.txt",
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
    fps: int = 24,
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
