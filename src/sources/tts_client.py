"""Arabic text-to-speech client backed by Google Gemini TTS."""

from __future__ import annotations

import hashlib
import os
import shutil
import wave
from pathlib import Path

from google import genai
from google.genai import types

DEFAULT_GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
DEFAULT_GEMINI_TTS_VOICE = "Enceladus"
DEFAULT_ARABIC_VOICE = DEFAULT_GEMINI_TTS_VOICE
DEFAULT_SAMPLE_RATE = 24000
DEFAULT_TTS_LANGUAGE_CODE = "ar"
DEFAULT_TTS_CACHE_DIR = Path("state/tts_cache")
MAX_TTS_CACHE_FILES = 200
DEFAULT_TTS_STYLE = (
    "Very deep, velvety bass-baritone male senior Islamic scholar voice "
    "narrating Sahih Hadith in majestic Classical Arabic (Fusha). Rich low "
    "chest resonance, solemn Haramain spiritual gravitas, unhurried "
    "dignified cadence, crystal-clear makharij, complete tashkeel and "
    "i'rab endings, soft natural breaths at punctuation, and calm "
    "heartfelt authority."
)


def _write_audio_file(dest: Path, audio_bytes: bytes, mime_type: str | None) -> Path:
    """Write audio bytes to dest, wrapping raw PCM in a WAV header when needed."""
    if audio_bytes.startswith(b"RIFF") or (mime_type and "wav" in mime_type.lower()):
        dest.write_bytes(audio_bytes)
        return dest

    sample_rate = DEFAULT_SAMPLE_RATE
    if mime_type and "rate=" in mime_type:
        try:
            rate_part = mime_type.split("rate=", 1)[1].split(";", 1)[0].strip()
            parsed = int(rate_part)
            if parsed > 0:
                sample_rate = parsed
        except ValueError:
            pass

    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_bytes)
    return dest


def _collect_gemini_api_keys() -> list[str]:
    """Return ordered unique Gemini API keys from primary and backup env vars."""
    candidates: list[str] = []
    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = (os.getenv(env_name) or "").strip()
        if val and val not in candidates:
            candidates.append(val)
    backups_raw = os.getenv("GEMINI_BACKUP_API_KEYS") or ""
    for item in backups_raw.split(","):
        key = item.strip()
        if key and key not in candidates:
            candidates.append(key)
    return candidates


def _resolve_cache_dir(cache_dir: str | Path | None) -> Path | None:
    """Resolve the TTS cache directory, or None if caching is disabled."""
    if cache_dir is not None:
        return Path(cache_dir)
    env_dir = (os.getenv("TTS_CACHE_DIR") or "").strip()
    if env_dir.lower() in {"0", "false", "none", "off"}:
        return None
    return Path(env_dir) if env_dir else DEFAULT_TTS_CACHE_DIR


def _tts_cache_key(
    text: str,
    model: str,
    voice: str,
    style: str | None,
    language_code: str,
) -> str:
    payload = f"{text.strip()}|{model}|{voice}|{style or ''}|{language_code}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def _prune_tts_cache(cache_path: Path, max_files: int = MAX_TTS_CACHE_FILES) -> None:
    """Evict oldest cached WAV files if cache exceeds max_files."""
    if max_files <= 0 or not cache_path.is_dir():
        return
    wavs = sorted(
        cache_path.glob("*.wav"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for stale in wavs[max_files:]:
        try:
            stale.unlink(missing_ok=True)
        except OSError:
            pass


def synthesize_arabic_audio(
    text: str,
    output_path: str | Path,
    voice: str = DEFAULT_GEMINI_TTS_VOICE,
    model: str = DEFAULT_GEMINI_TTS_MODEL,
    style: str | None = DEFAULT_TTS_STYLE,
    language_code: str = DEFAULT_TTS_LANGUAGE_CODE,
    cache_dir: str | Path | None = None,
) -> Path:
    """Synthesize Arabic speech from text into a WAV file using Gemini TTS."""
    if not text or not text.strip():
        raise ValueError("text must not be empty")

    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    resolved_cache_dir = _resolve_cache_dir(cache_dir)
    cache_file: Path | None = None
    if resolved_cache_dir is not None:
        cache_key = _tts_cache_key(text, model, voice, style, language_code)
        cache_file = resolved_cache_dir / f"{cache_key}.wav"
        if cache_file.is_file() and cache_file.stat().st_size > 44:
            shutil.copy2(cache_file, dest)
            return dest

    api_keys = _collect_gemini_api_keys()
    if not api_keys:
        raise RuntimeError(
            "GEMINI_API_KEY (or GOOGLE_API_KEY) is not set in environment or .env"
        )

    speech_metadata = types.SpeechMetadata(style=style) if style else None
    content = types.Content(
        role="user",
        parts=[
            types.Part(
                text=text.strip(),
                speech_metadata=speech_metadata,
            )
        ],
    )
    gen_config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            language_code=language_code,
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name=voice,
                )
            ),
        ),
    )

    last_exc: Exception | None = None
    for idx, api_key in enumerate(api_keys):
        try:
            # google-genai defaults to v1, which rejects speechConfig; v1beta is required for TTS.
            client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
            response = client.models.generate_content(
                model=model,
                contents=content,
                config=gen_config,
            )
            candidates = getattr(response, "candidates", None) or []
            for candidate in candidates:
                cand_content = getattr(candidate, "content", None)
                parts = getattr(cand_content, "parts", None) or []
                for part in parts:
                    inline_data = getattr(part, "inline_data", None)
                    data = getattr(inline_data, "data", None) if inline_data else None
                    if data:
                        mime_type = getattr(inline_data, "mime_type", None)
                        written = _write_audio_file(dest, data, mime_type)
                        if cache_file is not None:
                            try:
                                cache_file.parent.mkdir(parents=True, exist_ok=True)
                                shutil.copy2(written, cache_file)
                                _prune_tts_cache(cache_file.parent)
                            except OSError:
                                pass
                        return written
            raise RuntimeError("Gemini TTS response did not contain audio data")
        except Exception as exc:
            last_exc = exc
            if idx + 1 < len(api_keys):
                print(
                    f"[WARN] Gemini TTS key #{idx + 1} failed ({type(exc).__name__}); "
                    f"trying backup key #{idx + 2}."
                )

    assert last_exc is not None
    raise last_exc
