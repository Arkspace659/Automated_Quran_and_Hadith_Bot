"""Arabic text-to-speech client backed by Google Gemini TTS."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import wave
from datetime import datetime, timedelta, timezone
from pathlib import Path

from google import genai
from google.genai import types

DEFAULT_GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
DEFAULT_GEMINI_TTS_VOICE = "Enceladus"
DEFAULT_ARABIC_VOICE = DEFAULT_GEMINI_TTS_VOICE
DEFAULT_SAMPLE_RATE = 24000
DEFAULT_TTS_LANGUAGE_CODE = "ar"
DEFAULT_TTS_CACHE_DIR = Path("state/tts_cache")
DEFAULT_TTS_KEY_HEALTH_PATH = Path("state/tts_key_health.json")
MAX_TTS_CACHE_FILES = 200
COOLDOWN_AUTH_SECONDS = 24 * 60 * 60
COOLDOWN_DAILY_QUOTA_FALLBACK_SECONDS = 6 * 60 * 60
COOLDOWN_RATE_LIMIT_SECONDS = 90
COOLDOWN_TRANSIENT_SECONDS = 30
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


def _api_key_id(api_key: str) -> str:
    """Return a short non-reversible SHA-256 identifier for an API key."""
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:16]


def _resolve_health_path(health_path: str | Path | None = None) -> Path | None:
    """Resolve the TTS key health JSON path, or None if persistence is disabled."""
    if health_path is not None:
        return Path(health_path)
    env_path = (os.getenv("TTS_KEY_HEALTH_PATH") or "").strip()
    if env_path.lower() in {"0", "false", "none", "off"}:
        return None
    return Path(env_path) if env_path else DEFAULT_TTS_KEY_HEALTH_PATH


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_iso_utc(raw: object) -> datetime | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        dt = datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _next_utc_midnight(now: datetime) -> datetime:
    utc = now.astimezone(timezone.utc)
    return utc.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)


def _load_key_health(path: Path | None) -> dict[str, dict[str, str | None]]:
    """Load persisted per-key health metadata; return an empty dict if missing or corrupt."""
    if path is None or not path.is_file():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return {}
    if not isinstance(raw, dict):
        return {}
    cleaned: dict[str, dict[str, str | None]] = {}
    for key_id, entry in raw.items():
        if not isinstance(key_id, str) or not isinstance(entry, dict):
            continue
        cleaned[key_id] = {
            "last_used_at": entry.get("last_used_at") if isinstance(entry.get("last_used_at"), str) else None,
            "cooldown_until": entry.get("cooldown_until") if isinstance(entry.get("cooldown_until"), str) else None,
            "last_error_type": entry.get("last_error_type") if isinstance(entry.get("last_error_type"), str) else None,
        }
    return cleaned


def _save_key_health(path: Path | None, health: dict[str, dict[str, str | None]]) -> None:
    """Persist per-key health metadata atomically via temp file and os.replace."""
    if path is None:
        return
    tmp_path: Path | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=str(path.parent),
            prefix=f".{path.stem}_",
            suffix=".tmp",
        )
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(health, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except OSError:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass


def _classify_tts_error(exc: Exception, now: datetime) -> tuple[str, datetime]:
    """Classify a Gemini TTS failure and return (error_type, cooldown_until_utc)."""
    code = getattr(exc, "code", None)
    if not isinstance(code, int):
        status_code = getattr(exc, "status_code", None)
        code = status_code if isinstance(status_code, int) else None

    msg_parts = [type(exc).__name__, str(exc)]
    for attr in ("status", "message"):
        val = getattr(exc, attr, None)
        if isinstance(val, str) and val:
            msg_parts.append(val)
    text = " ".join(msg_parts).lower()

    if code in (401, 403) or any(
        token in text
        for token in (
            "401",
            "403",
            "unauthorized",
            "permission_denied",
            "permission denied",
            "forbidden",
            "api_key_invalid",
            "api key not valid",
            "invalid api key",
            "unauthenticated",
        )
    ):
        return "auth_error", now + timedelta(seconds=COOLDOWN_AUTH_SECONDS)

    if any(
        token in text
        for token in (
            "per day",
            "per_day",
            "perday",
            "daily quota",
            "daily limit",
            "requestsperday",
            "tokensperday",
            "rpd",
        )
    ):
        return "daily_quota", _next_utc_midnight(now)

    has_rate_marker = any(
        token in text
        for token in (
            "per minute",
            "per_minute",
            "perminute",
            "per second",
            "per_second",
            "rate limit",
            "rate_limit",
            "too many requests",
            "rpm",
        )
    )
    if not has_rate_marker and any(
        token in text
        for token in (
            "exceeded your current quota",
            "quota exceeded for quota metric",
            "insufficient_quota",
            "daily",
        )
    ):
        return "daily_quota", now + timedelta(seconds=COOLDOWN_DAILY_QUOTA_FALLBACK_SECONDS)

    if code == 429 or "429" in text or has_rate_marker or "resource_exhausted" in text:
        return "rate_limit", now + timedelta(seconds=COOLDOWN_RATE_LIMIT_SECONDS)

    return "transient", now + timedelta(seconds=COOLDOWN_TRANSIENT_SECONDS)


def _order_api_keys(
    api_keys: list[str],
    health: dict[str, dict[str, str | None]],
    now: datetime,
) -> list[str]:
    """Order healthy keys LRU-first (never-used first), with cooling keys last by soonest expiry."""
    epoch = datetime.min.replace(tzinfo=timezone.utc)
    healthy: list[tuple[bool, datetime, int, str]] = []
    cooling: list[tuple[datetime, int, str]] = []

    for idx, key in enumerate(api_keys):
        entry = health.get(_api_key_id(key)) or {}
        cooldown_dt = _parse_iso_utc(entry.get("cooldown_until"))
        if cooldown_dt is not None and cooldown_dt > now:
            cooling.append((cooldown_dt, idx, key))
        else:
            last_used_dt = _parse_iso_utc(entry.get("last_used_at"))
            healthy.append((last_used_dt is not None, last_used_dt or epoch, idx, key))

    healthy.sort(key=lambda item: (item[0], item[1], item[2]))
    cooling.sort(key=lambda item: (item[0], item[1]))
    return [item[3] for item in healthy] + [item[2] for item in cooling]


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
    health_path: str | Path | None = None,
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

    resolved_health_path = _resolve_health_path(health_path)
    key_health = _load_key_health(resolved_health_path)
    ordered_keys = _order_api_keys(api_keys, key_health, _utc_now())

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
    for idx, api_key in enumerate(ordered_keys):
        key_id = _api_key_id(api_key)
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
                        key_health[key_id] = {
                            "last_used_at": _utc_now().isoformat(),
                            "cooldown_until": None,
                            "last_error_type": None,
                        }
                        _save_key_health(resolved_health_path, key_health)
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
            error_type, cooldown_until = _classify_tts_error(exc, _utc_now())
            prev_entry = key_health.get(key_id) or {}
            key_health[key_id] = {
                "last_used_at": prev_entry.get("last_used_at"),
                "cooldown_until": cooldown_until.isoformat(),
                "last_error_type": error_type,
            }
            _save_key_health(resolved_health_path, key_health)
            if idx + 1 < len(ordered_keys):
                print(
                    f"[WARN] Gemini TTS key {key_id[:8]} ({idx + 1}/{len(ordered_keys)}) "
                    f"failed ({error_type}: {type(exc).__name__}); "
                    f"trying next key."
                )

    assert last_exc is not None
    raise last_exc
