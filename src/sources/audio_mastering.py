"""Audio mastering and Quran recitation download/cache utilities."""

from __future__ import annotations

import difflib
import hashlib
import json
import logging
import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import wave
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

DEFAULT_SAMPLE_RATE = 24000
DEFAULT_RECITATION_CACHE_DIR = Path("state/tts_cache")
DEFAULT_PAD_TARGET_LUFS = -22.0
MASTERING_FILTER_CHAIN = (
    "highpass=f=80,"
    "lowshelf=f=180:g=3,"
    "aecho=0.8:0.88:45:0.18,"
    "loudnorm=I=-16:TP=-1.5:LRA=11"
)
DEEP_HADITH_MASTERING_CHAIN = (
    "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-42dB,"
    "highpass=f=55,"
    "lowshelf=f=135:g=5.0,"
    "equalizer=f=240:width_type=o:width=1.2:g=2.5,"
    "equalizer=f=3200:width_type=o:width=1.4:g=-1.5,"
    "aecho=0.8:0.88:55:0.20,"
    "loudnorm=I=-16:TP=-1.5:LRA=10"
)
AMBIENT_PAD_FILTER_CHAIN = (
    "highpass=f=45,"
    "equalizer=f=280:width_type=o:width=1.5:g=3,"
    "lowpass=f=780,"
    "aecho=0.8:0.88:55|85:0.28|0.20"
)


def master_voiceover_tune(
    input_audio: str | Path,
    output_wav: str | Path,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    deep_voice: bool = False,
    timeout: int = 60,
) -> Path:
    """Apply warm, resonant FFmpeg voiceover mastering chain and write a WAV file."""
    src = Path(input_audio)
    if not src.is_file():
        raise FileNotFoundError(f"Input audio file not found: {src}")

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg executable not found on PATH")

    dest = Path(output_wav)
    dest.parent.mkdir(parents=True, exist_ok=True)
    filter_chain = DEEP_HADITH_MASTERING_CHAIN if deep_voice else MASTERING_FILTER_CHAIN

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(src),
        "-af",
        filter_chain,
        "-ar",
        str(sample_rate),
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(dest),
    ]
    res = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"ffmpeg mastering failed (exit {res.returncode}): {err[-500:]}")
    if not dest.is_file() or dest.stat().st_size == 0:
        raise RuntimeError(f"ffmpeg mastering produced an empty file at {dest}")
    return dest


def _recitation_cache_path(audio_url: str, cache_dir: Path) -> Path:
    """Compute a deterministic cache file path for a recitation audio URL."""
    url_hash = hashlib.sha256(audio_url.strip().encode("utf-8")).hexdigest()[:24]
    suffix = Path(audio_url.split("?", 1)[0]).suffix.lower()
    if suffix not in {".mp3", ".wav", ".m4a", ".ogg"}:
        suffix = ".mp3"
    return cache_dir / f"recitation_{url_hash}{suffix}"


def download_recitation_audio(
    audio_url: str,
    dest_path: str | Path | None = None,
    *,
    cache_dir: str | Path = DEFAULT_RECITATION_CACHE_DIR,
    timeout: int = 30,
) -> Path:
    """Download a Quran recitation audio file and cache it under state/tts_cache/."""
    if not audio_url or not audio_url.strip():
        raise ValueError("audio_url must be a non-empty URL")

    cache_root = Path(cache_dir)
    cache_file = _recitation_cache_path(audio_url, cache_root)
    target = Path(dest_path) if dest_path is not None else cache_file

    if cache_file.is_file() and cache_file.stat().st_size > 0:
        if target.resolve() != cache_file.resolve():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(cache_file, target)
        return target

    response = requests.get(audio_url, timeout=timeout)
    response.raise_for_status()
    if not response.content:
        raise RuntimeError(f"Downloaded recitation audio is empty: {audio_url}")

    cache_root.mkdir(parents=True, exist_ok=True)
    tmp_cache = cache_file.with_suffix(f"{cache_file.suffix}.tmp")
    tmp_cache.write_bytes(response.content)
    tmp_cache.replace(cache_file)

    if target.resolve() != cache_file.resolve():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cache_file, target)
    return target


def _quantize_periodic(freq_hz: float, period_seconds: float) -> float:
    """Snap frequency to complete exact integer cycles over period_seconds."""
    cycles = max(1, round(freq_hz * period_seconds))
    return cycles / period_seconds


def _build_vocal_hum_aevalsrc(duration_seconds: float) -> str:
    """Build a stereo FFmpeg aevalsrc expression for a warm choral vocal hum."""
    q = lambda f: _quantize_periodic(f, duration_seconds)
    lfo1 = max(1, round(duration_seconds / 12.0)) / duration_seconds
    lfo2 = max(1, round(duration_seconds / 15.0)) / duration_seconds
    lfo3 = max(1, round(duration_seconds / 20.0)) / duration_seconds

    f_d2, f_d2_l, f_d2_r = q(73.42), q(73.42 * 0.998), q(73.42 * 1.002)
    f_a2, f_a2_l, f_a2_r = q(110.0), q(110.0 * 1.0018), q(110.0 * 0.9982)
    f_d3_l, f_d3_r = q(146.83 * 0.9985), q(146.83 * 1.0015)
    f_a3_l, f_a3_r = q(220.0 * 1.0015), q(220.0 * 0.9985)

    def _channel_expr(d2_s: float, a2_s: float, d3_s: float, a3_s: float) -> str:
        return (
            "0.15*(("
            f"(0.80+0.20*sin(2*PI*{lfo1:.8f}*t))*("
            f"0.30*sin(2*PI*{f_d2:.8f}*t)+0.16*sin(2*PI*{2 * f_d2:.8f}*t)+0.08*sin(2*PI*{3 * f_d2:.8f}*t)+"
            f"0.22*sin(2*PI*{d2_s:.8f}*t)+0.12*sin(2*PI*{2 * d2_s:.8f}*t)+0.06*sin(2*PI*{3 * d2_s:.8f}*t)+0.03*sin(2*PI*{4 * d2_s:.8f}*t))"
            f"+(0.78+0.22*sin(2*PI*{lfo2:.8f}*t+2.094))*("
            f"0.18*sin(2*PI*{f_a2:.8f}*t)+0.10*sin(2*PI*{2 * f_a2:.8f}*t)+0.05*sin(2*PI*{3 * f_a2:.8f}*t)+"
            f"0.14*sin(2*PI*{a2_s:.8f}*t)+0.08*sin(2*PI*{2 * a2_s:.8f}*t)+"
            f"0.12*sin(2*PI*{d3_s:.8f}*t)+0.05*sin(2*PI*{2 * d3_s:.8f}*t))"
            f"+(0.65+0.35*sin(2*PI*{lfo3:.8f}*t+4.188))*("
            f"0.07*sin(2*PI*{a3_s:.8f}*t)+0.03*sin(2*PI*{2 * a3_s:.8f}*t))"
            "))"
        )

    left = _channel_expr(f_d2_l, f_a2_l, f_d3_l, f_a3_l)
    right = _channel_expr(f_d2_r, f_a2_r, f_d3_r, f_a3_r)
    return f"{left}|{right}"


def _run_ffmpeg_checked(cmd: list[str], *, timeout: int, action: str) -> subprocess.CompletedProcess[str]:
    """Execute an FFmpeg command and raise a clear RuntimeError on failure."""
    res = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"ffmpeg {action} failed (exit {res.returncode}): {err[-500:]}")
    return res


def _parse_loudnorm_json(stderr_text: str) -> dict[str, str] | None:
    """Extract FFmpeg loudnorm JSON metrics from stderr if finite."""
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    try:
        float(data["input_i"])
        float(data["input_tp"])
        float(data["input_lra"])
        float(data["input_thresh"])
        float(data["target_offset"])
    except (KeyError, TypeError, ValueError):
        return None
    if any(str(data[k]).lower().endswith("inf") for k in ("input_i", "input_tp", "input_thresh")):
        return None
    return {k: str(v) for k, v in data.items()}


def generate_halal_ambient_pad(
    output_wav: str | Path,
    duration_seconds: float = 65.0,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    target_lufs: float = DEFAULT_PAD_TARGET_LUFS,
    timeout: int = 120,
) -> Path:
    """Synthesize a seamless, loopable choral vocal-hum ambient pad WAV via FFmpeg.

    Produces warm low harmonic vocal-hum synthesis with slow breathing LFOs,
    gentle lowpass filtering, and subtle hall reverb (no percussion, no instruments,
    no abrupt silence gaps), normalized around ``target_lufs`` (default -22 LUFS).
    """
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be positive")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive")

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg executable not found on PATH")

    dest = Path(output_wav)
    dest.parent.mkdir(parents=True, exist_ok=True)

    warmup_sec = 2.0
    total_synth_sec = duration_seconds + warmup_sec
    expr = _build_vocal_hum_aevalsrc(duration_seconds)
    synth_filter = (
        f"{AMBIENT_PAD_FILTER_CHAIN},"
        f"atrim=start={warmup_sec}:duration={duration_seconds},"
        "asetpts=PTS-STARTPTS"
    )

    with tempfile.TemporaryDirectory(prefix="halal_pad_") as tmp_dir:
        raw_float_wav = Path(tmp_dir) / "pad_raw_f32.wav"
        _run_ffmpeg_checked(
            [
                ffmpeg_bin,
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"aevalsrc={expr}:s={sample_rate}:d={total_synth_sec}",
                "-af",
                synth_filter,
                "-c:a",
                "pcm_f32le",
                str(raw_float_wav),
            ],
            timeout=timeout,
            action="ambient pad synthesis",
        )

        measure_res = _run_ffmpeg_checked(
            [
                ffmpeg_bin,
                "-hide_banner",
                "-i",
                str(raw_float_wav),
                "-af",
                f"loudnorm=I={target_lufs}:TP=-3.0:LRA=7:print_format=json",
                "-f",
                "null",
                "-",
            ],
            timeout=timeout,
            action="ambient pad loudness analysis",
        )
        stats = _parse_loudnorm_json(measure_res.stderr or "")
        if stats is not None:
            loudnorm_filter = (
                f"loudnorm=I={target_lufs}:TP=-3.0:LRA=7:"
                f"measured_I={stats['input_i']}:"
                f"measured_TP={stats['input_tp']}:"
                f"measured_LRA={stats['input_lra']}:"
                f"measured_thresh={stats['input_thresh']}:"
                f"offset={stats['target_offset']}:"
                "linear=true"
            )
        else:
            loudnorm_filter = f"loudnorm=I={target_lufs}:TP=-3.0:LRA=7"

        _run_ffmpeg_checked(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(raw_float_wav),
                "-af",
                loudnorm_filter,
                "-ar",
                str(sample_rate),
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                str(dest),
            ],
            timeout=timeout,
            action="ambient pad normalization",
        )

    if not dest.is_file() or dest.stat().st_size == 0:
        raise RuntimeError(f"ffmpeg ambient pad generation produced an empty file at {dest}")
    return dest


_SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9]+(?:\.[0-9]+)?)")
_SILENCE_END_RE = re.compile(r"silence_end:\s*([0-9]+(?:\.[0-9]+)?)")
_DURATION_LINE_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
_ARABIC_MARKS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\W]+")
_HONORIFIC_LIGATURES: dict[str, str] = {
    "ﷺ": "صلى الله عليه وسلم",
    "ﷻ": "جل جلاله",
    "ؑ": "عليه السلام",
    "ؓ": "رضي الله عنه",
    "ؒ": "رحمه الله",
}


def _expand_honorific_ligatures(text: str) -> str:
    """Expand Unicode Islamic honorific ligatures into their spoken Arabic words."""
    out = text
    for glyph, spoken in _HONORIFIC_LIGATURES.items():
        if glyph in out:
            out = out.replace(glyph, f" {spoken} ")
    return " ".join(out.split())


def _probe_audio_duration(audio_path: Path, ffmpeg_stderr: str) -> float:
    """Determine audio duration in seconds from WAV header or FFmpeg stderr."""
    if audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                rate = wf.getframerate()
                if rate > 0:
                    return wf.getnframes() / rate
        except (wave.Error, OSError):
            pass

    ffprobe_bin = shutil.which("ffprobe")
    if ffprobe_bin:
        res = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(audio_path),
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=15,
        )
        if res.returncode == 0 and res.stdout.strip():
            try:
                return max(0.0, float(res.stdout.strip()))
            except ValueError:
                pass

    match = _DURATION_LINE_RE.search(ffmpeg_stderr)
    if match:
        h, m, s = match.groups()
        return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def detect_speech_bounds(
    wav_path: str | Path,
    *,
    noise_db: float = -38.0,
    min_silence_duration: float = 0.25,
    timeout: int = 30,
) -> list[tuple[float, float]]:
    """Return active non-silent speech intervals ``[(start_sec, end_sec), ...]`` via FFmpeg."""
    src = Path(wav_path)
    if not src.is_file():
        raise FileNotFoundError(f"Audio file not found: {src}")

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg executable not found on PATH")

    res = _run_ffmpeg_checked(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-i",
            str(src),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_silence_duration}",
            "-f",
            "null",
            "-",
        ],
        timeout=timeout,
        action="speech bounds detection",
    )
    stderr = res.stderr or ""
    total_dur = _probe_audio_duration(src, stderr)
    if total_dur <= 0.0:
        return []

    silent_intervals: list[tuple[float, float]] = []
    current_start: float | None = None
    for line in stderr.splitlines():
        m_start = _SILENCE_START_RE.search(line)
        if m_start:
            current_start = max(0.0, float(m_start.group(1)))
            continue
        m_end = _SILENCE_END_RE.search(line)
        if m_end and current_start is not None:
            end_val = min(total_dur, float(m_end.group(1)))
            silent_intervals.append((current_start, max(current_start, end_val)))
            current_start = None
    if current_start is not None:
        silent_intervals.append((current_start, total_dur))

    speech: list[tuple[float, float]] = []
    cursor = 0.0
    for s_start, s_end in sorted(silent_intervals):
        if s_start - cursor > 0.02:
            speech.append((round(cursor, 4), round(s_start, 4)))
        cursor = max(cursor, s_end)
    if total_dur - cursor > 0.02:
        speech.append((round(cursor, 4), round(total_dur, 4)))
    return speech


def compute_word_sync_timings(
    words: Sequence[str],
    speech_bounds: Sequence[tuple[float, float]] | None = None,
    *,
    total_duration: float | None = None,
) -> list[tuple[str, float, float]]:
    """Map words proportionally by stripped character weight across active speech intervals."""
    clean_words = [w for w in words if w and w.strip()]
    if not clean_words:
        return []

    bounds = [(float(s), float(e)) for s, e in (speech_bounds or []) if e > s]
    if not bounds:
        if total_duration is None or total_duration <= 0:
            raise ValueError("total_duration must be positive when speech_bounds is empty")
        bounds = [(0.0, float(total_duration))]

    weights = [
        max(1, len(_ARABIC_MARKS_RE.sub("", _expand_honorific_ligatures(w))))
        for w in clean_words
    ]
    total_weight = sum(weights)
    active_dur = sum(e - s for s, e in bounds)

    # Flatten cumulative active-speech cursor onto actual wall-clock intervals
    def _active_to_wall(pos: float) -> float:
        remaining = max(0.0, min(active_dur, pos))
        for seg_start, seg_end in bounds:
            seg_len = seg_end - seg_start
            if remaining <= seg_len + 1e-9:
                return seg_start + remaining
            remaining -= seg_len
        return bounds[-1][1]

    timings: list[tuple[str, float, float]] = []
    cum_weight = 0
    for idx, (word, weight) in enumerate(zip(clean_words, weights)):
        start_pos = active_dur * (cum_weight / total_weight)
        cum_weight += weight
        end_pos = active_dur if idx == len(clean_words) - 1 else active_dur * (cum_weight / total_weight)
        t_start = round(_active_to_wall(start_pos), 4)
        t_end = round(max(t_start + 0.01, _active_to_wall(end_pos)), 4)
        timings.append((word, t_start, t_end))
    return timings


_ARABIC_ALEF_RE = re.compile(r"[أإآٱ]")


def _normalize_arabic_token(token: str) -> str:
    """Strip diacritics/punctuation and normalize Arabic letter variants for matching."""
    stripped = _ARABIC_MARKS_RE.sub("", token).strip()
    stripped = _ARABIC_ALEF_RE.sub("ا", stripped)
    return stripped.replace("ى", "ي").replace("ة", "ه")


@lru_cache(maxsize=2)
def _load_whisper_model(model_size: str):
    """Load and cache a CPU int8 faster-whisper model."""
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    from faster_whisper import WhisperModel

    return WhisperModel(model_size, device="cpu", compute_type="int8")


def _align_recognized_to_expected(
    expected_words: Sequence[str],
    recognized: Sequence[tuple[str, float, float]],
    total_duration: float,
) -> list[tuple[str, float, float]]:
    """Align recognized Whisper word timestamps monotonically onto expected_words.

    Expands Unicode honorific ligatures (e.g. ``ﷺ`` -> ``صلى الله عليه وسلم``) during
    alignment so a single glyph spans all of its spoken Whisper tokens, while returning
    timings strictly 1:1 with ``expected_words``.
    """
    flat_words_raw: list[str] = []
    norm_exp: list[str] = []
    exp_spans: list[tuple[int, int]] = []
    for word in expected_words:
        expanded_parts = _expand_honorific_ligatures(word).split()
        raw_parts = [p for p in expanded_parts if _normalize_arabic_token(p)]
        if not raw_parts:
            raw_parts = [word]
        start_flat = len(norm_exp)
        for p in raw_parts:
            flat_words_raw.append(p)
            norm_exp.append(_normalize_arabic_token(p))
        exp_spans.append((start_flat, len(norm_exp)))

    norm_rec = [_normalize_arabic_token(w) for w, _, _ in recognized]

    matcher = difflib.SequenceMatcher(None, norm_exp, norm_rec, autojunk=False)
    assigned: list[tuple[float, float] | None] = [None] * len(norm_exp)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for offset in range(i2 - i1):
                _, st, en = recognized[j1 + offset]
                assigned[i1 + offset] = (st, max(st + 0.01, en))
        elif tag == "replace" and i2 > i1 and j2 > j1:
            span_start = recognized[j1][1]
            span_end = max(span_start + 0.02, recognized[j2 - 1][2])
            chunk = flat_words_raw[i1:i2]
            sub_timings = compute_word_sync_timings(chunk, [(span_start, span_end)])
            for offset, (_, st, en) in enumerate(sub_timings):
                assigned[i1 + offset] = (st, en)

    # Interpolate any unmatched flat tokens between neighboring anchored timestamps
    min_start = 0.0 if (not recognized or recognized[0][1] > 1.0) else recognized[0][1]
    max_end = max(total_duration, recognized[-1][2] if recognized else 0.0)
    idx = 0
    while idx < len(assigned):
        if assigned[idx] is not None:
            idx += 1
            continue
        gap_start_idx = idx
        while idx < len(assigned) and assigned[idx] is None:
            idx += 1
        gap_end_idx = idx
        left_t = assigned[gap_start_idx - 1][1] if gap_start_idx > 0 and assigned[gap_start_idx - 1] else min_start
        right_t = assigned[gap_end_idx][0] if gap_end_idx < len(assigned) and assigned[gap_end_idx] else max_end
        if right_t <= left_t:
            right_t = left_t + 0.05 * (gap_end_idx - gap_start_idx)
        sub_timings = compute_word_sync_timings(
            flat_words_raw[gap_start_idx:gap_end_idx],
            [(left_t, right_t)],
        )
        for offset, (_, st, en) in enumerate(sub_timings):
            assigned[gap_start_idx + offset] = (st, en)

    # Collapse expanded flat token spans back to original expected_words with strict monotonicity
    result: list[tuple[str, float, float]] = []
    prev_end = 0.0
    for word, (sf, ef) in zip(expected_words, exp_spans):
        first_span = assigned[sf]
        last_span = assigned[ef - 1]
        assert first_span is not None and last_span is not None
        st = round(max(prev_end, first_span[0]), 4)
        en = round(max(st + 0.01, last_span[1]), 4)
        result.append((word, st, en))
        prev_end = en
    return result


def _decode_audio_16k_mono_float32(audio_path: Path):
    """Decode audio_path to a 16kHz mono float32 numpy array via FFmpeg."""
    import numpy as np

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg executable not found on PATH")
    res = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(audio_path),
            "-f",
            "f32le",
            "-ac",
            "1",
            "-ar",
            "16000",
            "pipe:1",
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=30,
    )
    if res.returncode != 0 or not res.stdout:
        err = (res.stderr or b"").decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"ffmpeg 16k decode failed: {err[-300:]}")
    return np.frombuffer(res.stdout, dtype=np.float32).copy()


def extract_word_timestamps(
    wav_path: str | Path,
    expected_words: Sequence[str] | None = None,
    *,
    model_size: str = "base",
    language: str = "ar",
) -> list[tuple[str, float, float]]:
    """Extract spoken ``(word, start_sec, end_sec)`` timestamps via faster-whisper.

    Falls back to ``detect_speech_bounds`` + ``compute_word_sync_timings`` if
    ``faster_whisper`` is unavailable or produces no recognized words.
    """
    src = Path(wav_path)
    if not src.is_file():
        raise FileNotFoundError(f"Audio file not found: {src}")

    clean_expected = [w for w in (expected_words or []) if w and w.strip()]
    recognized: list[tuple[str, float, float]] = []

    try:
        model = _load_whisper_model(model_size)
        audio_input = _decode_audio_16k_mono_float32(src)
        transcribe_kwargs: dict[str, object] = {
            "language": language,
            "word_timestamps": True,
            "vad_filter": False,
            "condition_on_previous_text": False,
            "no_speech_threshold": 0.95,
            "log_prob_threshold": -2.0,
            "compression_ratio_threshold": 3.5,
        }
        segments, _info = model.transcribe(audio_input, **transcribe_kwargs)
        for segment in segments:
            for word_obj in getattr(segment, "words", None) or []:
                token = str(getattr(word_obj, "word", "") or "").strip()
                if not token:
                    continue
                st = max(0.0, float(getattr(word_obj, "start", 0.0)))
                en = max(st + 0.01, float(getattr(word_obj, "end", st + 0.01)))
                recognized.append((token, round(st, 4), round(en, 4)))
    except Exception as exc:
        logger.warning("faster-whisper word timestamp extraction failed for %s: %s", src, exc)
        recognized = []

    if not recognized:
        if not clean_expected:
            return []
        logger.warning(
            "faster-whisper returned no recognized words for %s; falling back to silence-based interpolation",
            src,
        )
        bounds = detect_speech_bounds(src)
        total_dur = _probe_audio_duration(src, "")
        return compute_word_sync_timings(clean_expected, bounds, total_duration=total_dur or 1.0)

    if not clean_expected:
        return recognized

    total_dur = _probe_audio_duration(src, "") or recognized[-1][2]
    return _align_recognized_to_expected(clean_expected, recognized, total_dur)


def extract_audio_envelope(
    wav_path: str | Path,
    *,
    fps: int = 30,
    attack: float = 0.45,
    release: float = 0.18,
    max_frames: int = 2400,
) -> list[float]:
    """Extract a smoothed per-frame normalized RMS energy envelope ``[0.0..1.0]``.

    Used by HyperFrames templates to drive subtle, organic audio-reactive glow
    and atmosphere luminance locked to the voiceover/recitation cadence.
    """
    src = Path(wav_path)
    if not src.is_file():
        raise FileNotFoundError(f"Audio file not found: {src}")
    if fps <= 0:
        raise ValueError("fps must be positive")

    samples: list[float] = []
    sample_rate = 0
    if src.suffix.lower() == ".wav":
        try:
            with wave.open(str(src), "rb") as wf:
                n_channels = wf.getnchannels()
                sampwidth = wf.getsampwidth()
                sample_rate = wf.getframerate()
                n_frames = wf.getnframes()
                if sampwidth == 2 and sample_rate > 0 and n_frames > 0:
                    raw = wf.readframes(n_frames)
                    total_shorts = len(raw) // 2
                    unpacked = struct.unpack(f"<{total_shorts}h", raw[: total_shorts * 2])
                    if n_channels == 1:
                        samples = [v / 32768.0 for v in unpacked]
                    else:
                        step = max(1, n_channels)
                        samples = [
                            sum(unpacked[i : i + step]) / (step * 32768.0)
                            for i in range(0, len(unpacked) - step + 1, step)
                        ]
        except (wave.Error, OSError, struct.error):
            samples = []

    if not samples:
        try:
            arr = _decode_audio_16k_mono_float32(src)
            sample_rate = 16000
            samples = arr.tolist()
        except Exception:
            return []

    if sample_rate <= 0 or not samples:
        return []

    samples_per_frame = max(1, int(round(sample_rate / float(fps))))
    raw_rms: list[float] = []
    for idx in range(0, len(samples), samples_per_frame):
        if len(raw_rms) >= max_frames:
            break
        window = samples[idx : idx + samples_per_frame]
        if not window:
            break
        mean_sq = sum(v * v for v in window) / len(window)
        raw_rms.append(math.sqrt(mean_sq))

    if not raw_rms:
        return []

    # Normalize against 95th percentile so loud peaks don't crush normal speech dynamics.
    sorted_rms = sorted(raw_rms)
    p95 = sorted_rms[min(len(sorted_rms) - 1, int(len(sorted_rms) * 0.95))]
    if p95 <= 1e-6:
        return [0.0] * len(raw_rms)

    smoothed: list[float] = []
    cur = 0.0
    for val in raw_rms:
        norm = min(1.0, max(0.0, val / p95))
        coeff = attack if norm > cur else release
        cur = cur + coeff * (norm - cur)
        smoothed.append(round(min(1.0, max(0.0, cur)), 2))
    return smoothed
