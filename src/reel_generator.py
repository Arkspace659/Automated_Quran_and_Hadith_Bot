"""HyperFrames 9:16 vertical reel generator with graceful Node/CLI availability checks."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

from src.hyperframes_reel.builder import DEFAULT_FPS, DEFAULT_HEIGHT, DEFAULT_WIDTH, build_reel_project
from src.models import PostContent
from src.sources.audio_mastering import download_recitation_audio, master_voiceover_tune
from src.sources.quran_client import fetch_specific_ayah
from src.sources.tts_client import (
    DEFAULT_GEMINI_TTS_MODEL,
    DEFAULT_GEMINI_TTS_VOICE,
    DEFAULT_TTS_STYLE,
    synthesize_arabic_audio,
)

MIN_NODE_VERSION: tuple[int, int, int] = (22, 19, 0)
DEFAULT_BGM_DIR = Path("assets/audio/bgm")
DEFAULT_REEL_OUTPUT = Path("output/latest_reel.mp4")
_NODE_VERSION_RE = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")
_QURAN_ID_RE = re.compile(r"^quran:(\d+):(\d+)$")
_BGM_EXTENSIONS = frozenset({".mp3", ".wav"})
_SYSTEM_BROWSER_CANDIDATES: tuple[str, ...] = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "msedge",
)
_LINUX_BROWSER_FALLBACK_PATHS: tuple[str, ...] = (
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
)


def _parse_semver(raw: str) -> tuple[int, int, int] | None:
    match = _NODE_VERSION_RE.search(raw or "")
    if not match:
        return None
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def _resolve_hyperframes_cmd() -> list[str] | None:
    """Return base command list for HyperFrames CLI, or None if not installed."""
    hf_bin = shutil.which("hyperframes")
    if hf_bin:
        return [hf_bin]
    npx_bin = shutil.which("npx")
    if npx_bin:
        return [npx_bin, "--no-install", "hyperframes"]
    return None


def get_hyperframes_status() -> tuple[bool, str]:
    """Check Node >= 22.19.0 and HyperFrames CLI health, returning (ok, detail)."""
    node_bin = shutil.which("node")
    if not node_bin:
        return False, "Node.js executable not found on PATH"

    try:
        node_res = subprocess.run(
            [node_bin, "-v"],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"Failed to run node -v: {exc}"

    raw_node = (node_res.stdout or node_res.stderr or "").strip()
    parsed = _parse_semver(raw_node)
    if parsed is None:
        return False, f"Unable to parse Node.js version from {raw_node!r}"
    if parsed < MIN_NODE_VERSION:
        req = ".".join(str(x) for x in MIN_NODE_VERSION)
        return False, f"Node.js >= {req} required (found {raw_node})"

    cmd = _resolve_hyperframes_cmd()
    if cmd is None:
        return False, "hyperframes CLI not found on PATH"

    try:
        hf_res = subprocess.run(
            [*cmd, "--version"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=35,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"Failed to run hyperframes --version: {exc}"

    if hf_res.returncode != 0:
        detail = (hf_res.stderr or hf_res.stdout or "").strip()
        return False, f"hyperframes --version failed (exit {hf_res.returncode}): {detail}"

    version_str = (hf_res.stdout or "").strip() or "ok"
    return True, f"hyperframes {version_str} (node {raw_node})"


def is_hyperframes_available() -> bool:
    """Return True if Node >= 22.19.0 and HyperFrames CLI are ready to render."""
    ok, _ = get_hyperframes_status()
    return ok


def _has_hardware_gpu() -> bool:
    """Return True when a hardware GPU is likely available for headless Chromium capture."""
    if sys.platform != "linux":
        return True
    dri_dir = Path("/dev/dri")
    if dri_dir.is_dir() and any(dri_dir.glob("renderD*")):
        return True
    if Path("/dev/nvidia0").exists() or shutil.which("nvidia-smi"):
        return True
    return False


def _read_total_ram_gib() -> float | None:
    """Return total system RAM in GiB from /proc/meminfo on Linux, or None if unavailable."""
    meminfo = Path("/proc/meminfo")
    try:
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                parts = line.split()
                if len(parts) >= 2:
                    return int(parts[1]) / (1024.0 * 1024.0)
    except (OSError, ValueError):
        return None
    return None


def _resolve_render_workers() -> int | None:
    """Resolve HyperFrames render worker count, honoring HYPERFRAMES_WORKERS override."""
    env_raw = (os.getenv("HYPERFRAMES_WORKERS") or "").strip()
    if env_raw:
        try:
            parsed = int(env_raw)
            if parsed > 0:
                return parsed
        except ValueError:
            pass
    if not _has_hardware_gpu():
        ram_gib = _read_total_ram_gib()
        if ram_gib is not None and ram_gib < 6.0:
            return 1
        cpu_count = os.cpu_count() or 2
        return min(4, max(2, cpu_count))
    return None


def _has_cached_headless_shell(cache_dir: Path | None = None) -> bool:
    """Return True if HyperFrames' cached chrome-headless-shell binary exists locally."""
    target_dir = cache_dir if cache_dir is not None else Path.home() / ".cache" / "puppeteer" / "chrome-headless-shell"
    if not target_dir.is_dir():
        return False
    return any(
        p.is_file() and p.name in ("chrome-headless-shell", "chrome-headless-shell.exe")
        for p in target_dir.rglob("chrome-headless-shell*")
    )


def _resolve_system_browser_path() -> str | None:
    """Locate an installed system Chrome/Chromium binary, or return None."""
    for name in _SYSTEM_BROWSER_CANDIDATES:
        found = shutil.which(name)
        if found:
            return found
    if sys.platform == "linux":
        for path_str in _LINUX_BROWSER_FALLBACK_PATHS:
            if Path(path_str).is_file():
                return path_str
    return None


def _build_hyperframes_env() -> dict[str, str]:
    """Build subprocess env for HyperFrames, auto-setting HYPERFRAMES_BROWSER_PATH if needed."""
    env = os.environ.copy()
    if (env.get("HYPERFRAMES_BROWSER_PATH") or "").strip():
        return env
    if _has_cached_headless_shell():
        return env
    browser_path = _resolve_system_browser_path()
    if browser_path:
        env["HYPERFRAMES_BROWSER_PATH"] = browser_path
    return env


def find_bgm_track(bgm_dir: str | Path = DEFAULT_BGM_DIR) -> Path | None:
    """Return the first halal nasheed/ambient audio file in bgm_dir, if any."""
    directory = Path(bgm_dir)
    if not directory.is_dir() and Path(bgm_dir) == DEFAULT_BGM_DIR:
        fallback_dir = Path(__file__).resolve().parent.parent / "assets" / "audio" / "bgm"
        if fallback_dir.is_dir():
            directory = fallback_dir
    if not directory.is_dir():
        return None
    candidates = sorted(
        p for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in _BGM_EXTENSIONS
    )
    return candidates[0] if candidates else None


def run_hyperframes_check(project_dir: str | Path) -> dict[str, Any]:
    """Run `hyperframes check --json` in project_dir and return parsed payload."""
    ok, detail = get_hyperframes_status()
    if not ok:
        raise RuntimeError(f"HyperFrames unavailable: {detail}")

    cmd = _resolve_hyperframes_cmd()
    assert cmd is not None
    res = subprocess.run(
        [*cmd, "check", "--json"],
        cwd=str(Path(project_dir).resolve()),
        env=_build_hyperframes_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=360,
    )
    stdout = (res.stdout or "").strip()
    payload: dict[str, Any] = {}
    if stdout:
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError:
            payload = {"raw_stdout": stdout}

    if res.returncode != 0:
        err_parts = [p for p in (stdout, (res.stderr or "").strip()) if p]
        err = "\n".join(err_parts)
        raise RuntimeError(f"hyperframes check failed (exit {res.returncode}): {err[-1500:]}")
    return payload


def snapshot_hyperframes_reel(
    project_dir: str | Path,
    output_dir: str | Path,
    times: tuple[float, ...] | list[float] = (0.8, 4.0),
) -> list[Path]:
    """Capture fast PNG snapshots of a HyperFrames project using `hyperframes snapshot --at`."""
    ok, detail = get_hyperframes_status()
    if not ok:
        raise RuntimeError(f"HyperFrames unavailable: {detail}")

    if not times:
        raise ValueError("times must contain at least one timestamp")

    cmd = _resolve_hyperframes_cmd()
    assert cmd is not None
    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    at_arg = ",".join(f"{float(t):g}" for t in times)

    res = subprocess.run(
        [*cmd, "snapshot", "--at", at_arg, "--output", str(out_dir)],
        cwd=str(Path(project_dir).resolve()),
        env=_build_hyperframes_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=180,
    )
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"hyperframes snapshot failed (exit {res.returncode}): {err[-500:]}")
    return sorted(out_dir.glob("*.png"))


def render_hyperframes_reel(
    project_dir: str | Path,
    output_path: str | Path = DEFAULT_REEL_OUTPUT,
    quality: str = "high",
    timeout: int = 900,
    _skip_status_check: bool = False,
) -> Path:
    """Run `hyperframes render` in project_dir to produce the output MP4."""
    if not _skip_status_check:
        ok, detail = get_hyperframes_status()
        if not ok:
            raise RuntimeError(f"HyperFrames unavailable: {detail}")

    cmd = _resolve_hyperframes_cmd()
    assert cmd is not None
    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    render_cmd = [*cmd, "render", "--quality", quality]
    if not _has_hardware_gpu():
        render_cmd.append("--no-browser-gpu")
    workers = _resolve_render_workers()
    if workers is not None:
        render_cmd.extend(["--workers", str(workers)])
    render_cmd.extend(["--output", str(out)])

    env = _build_hyperframes_env()
    started = time.monotonic()
    res = subprocess.run(
        render_cmd,
        cwd=str(Path(project_dir).resolve()),
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0 and not (env.get("HYPERFRAMES_BROWSER_PATH") or "").strip():
        combined_out = f"{res.stderr or ''}\n{res.stdout or ''}"
        if "HYPERFRAMES_BROWSER_PATH" in combined_out:
            fallback_browser = _resolve_system_browser_path()
            if fallback_browser:
                retry_env = {**env, "HYPERFRAMES_BROWSER_PATH": fallback_browser}
                res = subprocess.run(
                    render_cmd,
                    cwd=str(Path(project_dir).resolve()),
                    env=retry_env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
    elapsed = time.monotonic() - started
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"hyperframes render failed (exit {res.returncode}): {err[-500:]}")
    if not out.is_file() or out.stat().st_size == 0:
        raise RuntimeError(f"hyperframes render did not produce a non-empty file at {out}")
    print(f"[INFO] HyperFrames reel rendered in {elapsed:.1f}s ({out.stat().st_size // 1024} KB, quality={quality}).")
    return out


def generate_hyperframes_reel(
    post: PostContent,
    output_path: str | Path = DEFAULT_REEL_OUTPUT,
    branding: str = "Daily Guidance • هداية يومية",
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    fps: int = DEFAULT_FPS,
    project_dir: str | Path | None = None,
    voiceover_path: str | Path | None = None,
    bgm_path: str | Path | None = None,
    bgm_dir: str | Path = DEFAULT_BGM_DIR,
    tts_model: str = DEFAULT_GEMINI_TTS_MODEL,
    tts_voice: str = DEFAULT_GEMINI_TTS_VOICE,
    tts_style: str | None = DEFAULT_TTS_STYLE,
    tts_fn: Callable[..., Path] | None = None,
    run_check: bool = False,
    quality: str = "high",
    style: str = "default",
    min_duration: float = 40.0,
    max_duration: float = 60.0,
    pace: str = "auto",
) -> Path:
    """Build a HyperFrames 9:16 reel project, verify with check, and render MP4."""
    ok, detail = get_hyperframes_status()
    if not ok:
        raise RuntimeError(f"HyperFrames unavailable: {detail}")

    out = Path(output_path)
    resolved_bgm = Path(bgm_path) if bgm_path is not None else find_bgm_track(bgm_dir)
    synthesizer = tts_fn or synthesize_arabic_audio

    def _resolve_quran_minshawi_url(current_post: PostContent) -> str:
        url = (current_post.audio_url or "").strip()
        if url:
            return url
        match = _QURAN_ID_RE.match((current_post.id or "").strip())
        if match:
            fetched = fetch_specific_ayah(
                int(match.group(1)),
                int(match.group(2)),
                reciter="ar.minshawi",
                include_tafsir=False,
            )
            if fetched is not None and (fetched.audio_url or "").strip():
                return fetched.audio_url.strip()
        return ""

    def _build_check_render(work_dir: Path) -> Path:
        raw_vo: Path | None = Path(voiceover_path) if voiceover_path is not None else None
        is_quran = (post.content_type or "").strip().lower() == "quran"
        resolved_audio_url = (post.audio_url or "").strip()

        if raw_vo is None:
            if is_quran:
                resolved_audio_url = _resolve_quran_minshawi_url(post)
                if not resolved_audio_url:
                    raise RuntimeError(
                        "Quran reels require authentic reciter audio (ar.minshawi); TTS is disabled for Quran verses."
                    )
                raw_vo = download_recitation_audio(
                    resolved_audio_url,
                    work_dir / "_recitation_raw.mp3",
                )
            elif resolved_audio_url:
                raw_vo = download_recitation_audio(
                    resolved_audio_url,
                    work_dir / "_recitation_raw.mp3",
                )
            else:
                vo_dest = work_dir / "_tts_voiceover.wav"
                raw_vo = synthesizer(
                    text=post.arabic_text,
                    output_path=vo_dest,
                    voice=tts_voice,
                    model=tts_model,
                    style=tts_style,
                )

        try:
            vo_file = master_voiceover_tune(
                raw_vo,
                work_dir / "_voiceover_mastered.wav",
                deep_voice=(not is_quran and not bool(resolved_audio_url)),
            )
        except TypeError:
            vo_file = master_voiceover_tune(raw_vo, work_dir / "_voiceover_mastered.wav")

        build_reel_project(
            post=post,
            project_dir=work_dir,
            voiceover_path=vo_file,
            bgm_path=resolved_bgm,
            branding=branding,
            width=width,
            height=height,
            fps=fps,
            style=style,
            min_duration=min_duration,
            max_duration=max_duration,
            pace=pace,
        )
        if run_check:
            run_hyperframes_check(work_dir)
        return render_hyperframes_reel(
            work_dir,
            output_path=out,
            quality=quality,
            _skip_status_check=True,
        )

    if project_dir is not None:
        target_dir = Path(project_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        return _build_check_render(target_dir)

    with tempfile.TemporaryDirectory(prefix="hf_reel_", ignore_cleanup_errors=True) as tmp:
        return _build_check_render(Path(tmp))
