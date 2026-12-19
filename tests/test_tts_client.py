"""Unit tests for Gemini TTS LRU key selection and persisted per-key cooldowns."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from src.sources.tts_client import (
    COOLDOWN_AUTH_SECONDS,
    COOLDOWN_DAILY_QUOTA_FALLBACK_SECONDS,
    COOLDOWN_RATE_LIMIT_SECONDS,
    COOLDOWN_TRANSIENT_SECONDS,
    _api_key_id,
    _classify_tts_error,
    _load_key_health,
    _order_api_keys,
    synthesize_arabic_audio,
)


def _fake_audio_response() -> MagicMock:
    inline = MagicMock(data=b"RIFF\x00\x00\x00\x00WAVE" + b"\x00" * 40, mime_type="audio/wav")
    return MagicMock(candidates=[MagicMock(content=MagicMock(parts=[MagicMock(inline_data=inline)]))])


class _CodedError(Exception):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


def test_api_key_id_is_short_sha256_and_never_raw():
    raw = "AIzaSySecretKeyExample123456"
    key_id = _api_key_id(raw)
    assert len(key_id) == 16
    assert raw not in key_id
    assert all(ch in "0123456789abcdef" for ch in key_id)


def test_order_api_keys_prefers_never_used_then_oldest_lru():
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    k1, k2, k3, k4 = "key-1", "key-2", "key-3", "key-4"
    health = {
        _api_key_id(k1): {"last_used_at": (now - timedelta(minutes=5)).isoformat(), "cooldown_until": None, "last_error_type": None},
        _api_key_id(k2): {"last_used_at": (now - timedelta(hours=2)).isoformat(), "cooldown_until": None, "last_error_type": None},
        # k3 is never used
        _api_key_id(k4): {"last_used_at": (now - timedelta(minutes=30)).isoformat(), "cooldown_until": None, "last_error_type": None},
    }
    ordered = _order_api_keys([k1, k2, k3, k4], health, now)
    assert ordered == [k3, k2, k4, k1]


def test_order_api_keys_skips_cooling_and_appends_by_soonest_expiry():
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    k_cool_late, k_used, k_cool_soon, k_fresh = "cool-late", "used", "cool-soon", "fresh"
    health = {
        _api_key_id(k_cool_late): {
            "last_used_at": None,
            "cooldown_until": (now + timedelta(hours=5)).isoformat(),
            "last_error_type": "auth_error",
        },
        _api_key_id(k_used): {
            "last_used_at": (now - timedelta(minutes=10)).isoformat(),
            "cooldown_until": (now - timedelta(seconds=1)).isoformat(),  # expired cooldown -> healthy
            "last_error_type": "rate_limit",
        },
        _api_key_id(k_cool_soon): {
            "last_used_at": (now - timedelta(hours=1)).isoformat(),
            "cooldown_until": (now + timedelta(seconds=45)).isoformat(),
            "last_error_type": "rate_limit",
        },
    }
    ordered = _order_api_keys([k_cool_late, k_used, k_cool_soon, k_fresh], health, now)
    assert ordered == [k_fresh, k_used, k_cool_soon, k_cool_late]


@pytest.mark.parametrize(
    ("exc", "expected_type", "expected_delta_seconds"),
    [
        (_CodedError("Unauthorized", 401), "auth_error", COOLDOWN_AUTH_SECONDS),
        (_CodedError("Forbidden", 403), "auth_error", COOLDOWN_AUTH_SECONDS),
        (RuntimeError("API_KEY_INVALID: API key not valid"), "auth_error", COOLDOWN_AUTH_SECONDS),
        (RuntimeError("429 Quota exceeded for quota metric 'requests' per minute"), "rate_limit", COOLDOWN_RATE_LIMIT_SECONDS),
        (RuntimeError("429 RESOURCE_EXHAUSTED"), "rate_limit", COOLDOWN_RATE_LIMIT_SECONDS),
        (RuntimeError("Quota exceeded for quota metric 'GenerateRequests' (unclear)"), "daily_quota", COOLDOWN_DAILY_QUOTA_FALLBACK_SECONDS),
        (RuntimeError("503 Service Unavailable"), "transient", COOLDOWN_TRANSIENT_SECONDS),
        (TimeoutError("Request timed out"), "transient", COOLDOWN_TRANSIENT_SECONDS),
    ],
)
def test_classify_tts_error_cooldowns(exc, expected_type, expected_delta_seconds):
    now = datetime(2026, 12, 19, 15, 30, tzinfo=timezone.utc)
    error_type, until = _classify_tts_error(exc, now)
    assert error_type == expected_type
    assert until == now + timedelta(seconds=expected_delta_seconds)


def test_classify_daily_quota_cools_until_next_utc_midnight():
    now = datetime(2026, 12, 19, 15, 30, 45, tzinfo=timezone.utc)
    error_type, until = _classify_tts_error(
        RuntimeError("429 Quota exceeded: GenerateRequestsPerDayPerProjectPerModel"),
        now,
    )
    assert error_type == "daily_quota"
    assert until == datetime(2026, 12, 20, 0, 0, 0, tzinfo=timezone.utc)


def test_load_key_health_handles_missing_and_corrupt_json(tmp_path):
    missing = tmp_path / "does_not_exist.json"
    assert _load_key_health(missing) == {}

    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("{not valid json", encoding="utf-8")
    assert _load_key_health(corrupt) == {}

    wrong_type = tmp_path / "list.json"
    wrong_type.write_text("[1, 2, 3]", encoding="utf-8")
    assert _load_key_health(wrong_type) == {}


def test_synthesize_persists_health_rotates_lru_and_never_stores_raw_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("TTS_CACHE_DIR", "off")
    monkeypatch.setenv("GEMINI_API_KEY", "secret-raw-key-1")
    monkeypatch.setenv("GEMINI_BACKUP_API_KEYS", "secret-raw-key-2")
    health_path = tmp_path / "tts_key_health.json"
    monkeypatch.setenv("TTS_KEY_HEALTH_PATH", str(health_path))

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = _fake_audio_response()

    with patch("src.sources.tts_client.genai.Client", return_value=mock_client) as mock_cls:
        synthesize_arabic_audio("بِسْمِ اللَّهِ", tmp_path / "out1.wav")
        synthesize_arabic_audio("بِسْمِ اللَّهِ", tmp_path / "out2.wav")
        synthesize_arabic_audio("بِسْمِ اللَّهِ", tmp_path / "out3.wav")

    used_keys = [c.kwargs["api_key"] for c in mock_cls.call_args_list]
    assert used_keys == ["secret-raw-key-1", "secret-raw-key-2", "secret-raw-key-1"]

    raw_text = health_path.read_text(encoding="utf-8")
    assert "secret-raw-key-1" not in raw_text
    assert "secret-raw-key-2" not in raw_text
    data = json.loads(raw_text)
    assert set(data.keys()) == {_api_key_id("secret-raw-key-1"), _api_key_id("secret-raw-key-2")}
    for entry in data.values():
        assert entry["last_used_at"] is not None
        assert entry["cooldown_until"] is None
        assert entry["last_error_type"] is None


def test_synthesize_cooldown_skips_failed_key_and_clears_on_recovery(tmp_path, monkeypatch):
    monkeypatch.setenv("TTS_CACHE_DIR", "off")
    monkeypatch.setenv("GEMINI_API_KEY", "key-a")
    monkeypatch.setenv("GEMINI_BACKUP_API_KEYS", "key-b")
    health_path = tmp_path / "tts_key_health.json"
    monkeypatch.setenv("TTS_KEY_HEALTH_PATH", str(health_path))

    # First call: key-a hits 403 (24h cooldown), key-b succeeds.
    client_fail = MagicMock()
    client_fail.models.generate_content.side_effect = _CodedError("Forbidden", 403)
    client_ok = MagicMock()
    client_ok.models.generate_content.return_value = _fake_audio_response()

    with patch("src.sources.tts_client.genai.Client", side_effect=[client_fail, client_ok]) as mock_cls:
        synthesize_arabic_audio("الحَمْدُ لِلَّهِ", tmp_path / "r1.wav")
    assert [c.kwargs["api_key"] for c in mock_cls.call_args_list] == ["key-a", "key-b"]

    health = json.loads(health_path.read_text(encoding="utf-8"))
    assert health[_api_key_id("key-a")]["last_error_type"] == "auth_error"
    assert health[_api_key_id("key-a")]["cooldown_until"] is not None
    assert health[_api_key_id("key-b")]["last_error_type"] is None
    assert health[_api_key_id("key-b")]["cooldown_until"] is None

    # Second call: key-a is still in cooldown so key-b is tried first even though key-b was used more recently.
    with patch("src.sources.tts_client.genai.Client", return_value=client_ok) as mock_cls2:
        synthesize_arabic_audio("سُبْحَانَ اللَّهِ", tmp_path / "r2.wav")
    assert [c.kwargs["api_key"] for c in mock_cls2.call_args_list] == ["key-b"]

    # Third call: if key-b fails transiently, key-a is still tried as a last-resort fallback tail
    # and on success its cooldown and last_error_type are cleared.
    client_transient = MagicMock()
    client_transient.models.generate_content.side_effect = RuntimeError("503 unavailable")
    with patch("src.sources.tts_client.genai.Client", side_effect=[client_transient, client_ok]) as mock_cls3:
        synthesize_arabic_audio("اللَّهُ أَكْبَرُ", tmp_path / "r3.wav")
    assert [c.kwargs["api_key"] for c in mock_cls3.call_args_list] == ["key-b", "key-a"]

    health_after = json.loads(health_path.read_text(encoding="utf-8"))
    assert health_after[_api_key_id("key-a")]["cooldown_until"] is None
    assert health_after[_api_key_id("key-a")]["last_error_type"] is None
    assert health_after[_api_key_id("key-a")]["last_used_at"] is not None
    assert health_after[_api_key_id("key-b")]["last_error_type"] == "transient"
    assert health_after[_api_key_id("key-b")]["last_used_at"] is not None
