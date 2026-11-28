"""Arabic text-to-speech client backed by Google Gemini TTS."""

from __future__ import annotations

import os
import wave
from pathlib import Path

from google import genai
from google.genai import types

DEFAULT_GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
DEFAULT_GEMINI_TTS_VOICE = "Charon"
DEFAULT_ARABIC_VOICE = DEFAULT_GEMINI_TTS_VOICE
DEFAULT_SAMPLE_RATE = 24000
DEFAULT_TTS_LANGUAGE_CODE = "ar"
DEFAULT_TTS_STYLE = (
    "Warm, resonant male Makkah (Masjid al-Haram) Hadith and Dua reciter voice. "
    "Dignified, unhurried, and deeply reverent Classical Arabic (Fusha) delivery "
    "with Hijazi Haramain spiritual gravitas, crisp makharij, full tashkeel and "
    "i'rab endings, gentle chest warmth, measured pauses at punctuation, and "
    "calm, natural pacing without theatrical exaggeration."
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


def synthesize_arabic_audio(
    text: str,
    output_path: str | Path,
    voice: str = DEFAULT_GEMINI_TTS_VOICE,
    model: str = DEFAULT_GEMINI_TTS_MODEL,
    style: str | None = DEFAULT_TTS_STYLE,
    language_code: str = DEFAULT_TTS_LANGUAGE_CODE,
) -> Path:
    """Synthesize Arabic speech from text into a WAV file using Gemini TTS."""
    if not text or not text.strip():
        raise ValueError("text must not be empty")

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY (or GOOGLE_API_KEY) is not set in environment or .env"
        )

    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    # google-genai defaults to v1, which rejects speechConfig; v1beta is required for TTS.
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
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
    response = client.models.generate_content(
        model=model,
        contents=content,
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                language_code=language_code,
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice,
                    )
                ),
            ),
        ),
    )

    candidates = getattr(response, "candidates", None) or []
    for candidate in candidates:
        content = getattr(candidate, "content", None)
        parts = getattr(content, "parts", None) or []
        for part in parts:
            inline_data = getattr(part, "inline_data", None)
            data = getattr(inline_data, "data", None) if inline_data else None
            if data:
                mime_type = getattr(inline_data, "mime_type", None)
                return _write_audio_file(dest, data, mime_type)

    raise RuntimeError("Gemini TTS response did not contain audio data")
