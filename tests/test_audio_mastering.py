"""Unit tests for FFmpeg voiceover mastering and Quran recitation audio caching."""

from __future__ import annotations

import inspect
import math
import struct
import subprocess
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import responses

from src.models import PostContent
from src.reel_generator import find_bgm_track, generate_hyperframes_reel
from src.sources.audio_mastering import (
    AMBIENT_PAD_FILTER_CHAIN,
    DEFAULT_PAD_TARGET_LUFS,
    MASTERING_FILTER_CHAIN,
    _align_recognized_to_expected,
    compute_word_sync_timings,
    detect_speech_bounds,
    download_recitation_audio,
    extract_audio_envelope,
    extract_word_timestamps,
    generate_halal_ambient_pad,
    master_voiceover_tune,
)


def _write_sine_wav(path: Path, duration_sec: float = 1.5, sample_rate: int = 16000) -> Path:
    """Create a synthetic mono 16-bit PCM WAV with a 440Hz sine tone."""
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(duration_sec * sample_rate)
    frames = bytearray()
    for i in range(n_frames):
        sample = int(12000 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
        frames.extend(struct.pack("<h", sample))

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))
    return path


def test_master_voiceover_tune_synthetic_wav(tmp_path: Path) -> None:
    raw_wav = _write_sine_wav(tmp_path / "raw.wav", duration_sec=1.5, sample_rate=16000)
    out_wav = tmp_path / "mastered" / "voiceover.wav"

    result = master_voiceover_tune(raw_wav, out_wav, sample_rate=24000)
    assert result == out_wav
    assert out_wav.is_file() and out_wav.stat().st_size > 0

    with wave.open(str(out_wav), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 24000
        assert wf.getnframes() > 0


def test_master_voiceover_tune_missing_input_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Input audio file not found"):
        master_voiceover_tune(tmp_path / "missing.wav", tmp_path / "out.wav")


def test_mastering_filter_chain_contains_expected_filters() -> None:
    for token in ("highpass=f=80", "lowshelf=f=180:g=3", "aecho=", "loudnorm="):
        assert token in MASTERING_FILTER_CHAIN


@responses.activate
def test_download_recitation_audio_downloads_and_caches(tmp_path: Path) -> None:
    url = "https://cdn.islamic.network/quran/audio/128/ar.minshawi/1.mp3"
    mp3_bytes = b"ID3\x03\x00\x00\x00\x00\x00\x00fake-minshawi-mp3"
    responses.add(responses.GET, url, body=mp3_bytes, status=200)

    cache_dir = tmp_path / "tts_cache"
    dest1 = tmp_path / "run1" / "recitation.mp3"
    out1 = download_recitation_audio(url, dest1, cache_dir=cache_dir)

    assert out1 == dest1
    assert dest1.read_bytes() == mp3_bytes
    assert len(responses.calls) == 1
    assert any(cache_dir.glob("recitation_*.mp3"))

    # Second call with same URL hits cache without HTTP request
    dest2 = tmp_path / "run2" / "recitation.mp3"
    out2 = download_recitation_audio(url, dest2, cache_dir=cache_dir)
    assert out2 == dest2
    assert dest2.read_bytes() == mp3_bytes
    assert len(responses.calls) == 1


def test_download_recitation_audio_empty_url_raises(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="non-empty URL"):
        download_recitation_audio("   ", tmp_path / "out.mp3", cache_dir=tmp_path)


def test_reel_generator_uses_recitation_audio_and_mastering(tmp_path: Path) -> None:
    raw_recitation = _write_sine_wav(tmp_path / "downloaded_recitation.wav", duration_sec=2.0)
    bgm_dir = tmp_path / "bgm"
    bgm_dir.mkdir()
    bgm_file = bgm_dir / "halal_ambient.mp3"
    bgm_file.write_bytes(b"ID3dummy-bgm")

    post = PostContent(
        id="quran:1:1",
        content_type="quran",
        arabic_text="بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ",
        english_text="In the name of Allah, the Entirely Merciful, the Especially Merciful.",
        reference_ar="سورة الفاتحة • الآية ١",
        reference_en="AL-FATIHAH 1:1",
        audio_url="https://cdn.islamic.network/quran/audio/128/ar.minshawi/1.mp3",
    )

    tts_called = False

    def fail_if_tts_called(**_kwargs) -> Path:
        nonlocal tts_called
        tts_called = True
        raise AssertionError("Gemini TTS should not be called when post.audio_url is set")

    def fake_download(audio_url: str, dest_path: Path, **_kwargs) -> Path:
        assert audio_url == post.audio_url
        Path(dest_path).parent.mkdir(parents=True, exist_ok=True)
        Path(dest_path).write_bytes(raw_recitation.read_bytes())
        return Path(dest_path)

    def fake_run(cmd, **_kwargs):
        exe = Path(cmd[0]).name.lower()
        if exe.startswith("node"):
            return subprocess.CompletedProcess(cmd, 0, stdout="v22.20.0\n", stderr="")
        if exe.startswith("ffmpeg"):
            assert MASTERING_FILTER_CHAIN in cmd
            Path(cmd[-1]).write_bytes(raw_recitation.read_bytes())
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
        if "--version" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="0.10.10\n", stderr="")
        if "check" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout='{"ok": true, "errors": []}', stderr="")
        if "render" in cmd:
            out_idx = cmd.index("--output") + 1
            Path(cmd[out_idx]).write_bytes(b"\x00\x00\x00\x18ftypmp42")
            return subprocess.CompletedProcess(cmd, 0, stdout="rendered", stderr="")
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="unexpected")

    out_mp4 = tmp_path / "out" / "quran_reel.mp4"
    proj_dir = tmp_path / "proj"

    with (
        patch("src.reel_generator.download_recitation_audio", side_effect=fake_download),
        patch("src.reel_generator.shutil.which", side_effect=lambda name: f"C:/bin/{name}.exe"),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
    ):
        result = generate_hyperframes_reel(
            post=post,
            output_path=out_mp4,
            project_dir=proj_dir,
            bgm_dir=bgm_dir,
            tts_fn=fail_if_tts_called,
        )

    assert tts_called is False
    assert result == out_mp4
    assert out_mp4.is_file()
    assert (proj_dir / "assets" / "audio" / "voiceover.wav").is_file()
    assert (proj_dir / "assets" / "audio" / "bgm" / "halal_ambient.mp3").is_file()


def test_quran_reel_without_audio_url_resolves_minshawi_never_calls_tts(tmp_path: Path) -> None:
    from src.models import PostContent
    from src.reel_generator import generate_hyperframes_reel

    raw_recitation = _write_sine_wav(tmp_path / "minshawi_14_24.wav", duration_sec=1.8)

    bgm_dir = tmp_path / "bgm"
    bgm_dir.mkdir(parents=True, exist_ok=True)
    (bgm_dir / "halal_ambient.mp3").write_bytes(b"ID3dummy-bgm")

    post = PostContent(
        id="quran:14:24",
        content_type="quran",
        arabic_text="أَلَمْ تَرَ كَيْفَ ضَرَبَ ٱللَّهُ مَثَلًا كَلِمَةً طَيِّبَةً كَشَجَرَةٍ طَيِّبَةٍ",
        english_text="Have you not considered how Allah presents an example, a good word like a good tree...",
        reference_ar="سورة إبراهيم • الآية ٢٤",
        reference_en="IBRAHIM 14:24",
        audio_url="",
    )
    resolved_url = "https://cdn.islamic.network/quran/audio/128/ar.minshawi/1774.mp3"
    tts_called = False
    deep_voice_seen: list[bool] = []

    def fail_if_tts_called(**_kwargs) -> Path:
        nonlocal tts_called
        tts_called = True
        raise AssertionError("Gemini TTS must never be called for Quran verses")

    def fake_fetch(surah: int, ayah: int, *, reciter: str = "", include_tafsir: bool = True) -> PostContent:
        assert (surah, ayah) == (14, 24)
        assert reciter == "ar.minshawi"
        assert include_tafsir is False
        return PostContent(
            id="quran:14:24",
            content_type="quran",
            arabic_text=post.arabic_text,
            english_text=post.english_text,
            reference_ar=post.reference_ar,
            reference_en=post.reference_en,
            audio_url=resolved_url,
        )

    def fake_download(audio_url: str, dest_path: Path, **_kwargs) -> Path:
        assert audio_url == resolved_url
        Path(dest_path).parent.mkdir(parents=True, exist_ok=True)
        Path(dest_path).write_bytes(raw_recitation.read_bytes())
        return Path(dest_path)

    def fake_master(raw_path: Path, out_path: Path, *, deep_voice: bool = False) -> Path:
        deep_voice_seen.append(deep_voice)
        Path(out_path).write_bytes(Path(raw_path).read_bytes())
        return Path(out_path)

    def fake_run(cmd, **_kwargs):
        exe = Path(cmd[0]).name.lower()
        if exe.startswith("node"):
            return subprocess.CompletedProcess(cmd, 0, stdout="v22.20.0\n", stderr="")
        if "--version" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="0.10.10\n", stderr="")
        if "check" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout='{"ok": true, "errors": []}', stderr="")
        if "render" in cmd:
            out_idx = cmd.index("--output") + 1
            Path(cmd[out_idx]).write_bytes(b"\x00\x00\x00\x18ftypmp42")
            return subprocess.CompletedProcess(cmd, 0, stdout="rendered", stderr="")
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="unexpected")

    out_mp4 = tmp_path / "out" / "minshawi_reel.mp4"
    proj_dir = tmp_path / "proj"

    with (
        patch("src.reel_generator.fetch_specific_ayah", side_effect=fake_fetch),
        patch("src.reel_generator.download_recitation_audio", side_effect=fake_download),
        patch("src.reel_generator.master_voiceover_tune", side_effect=fake_master),
        patch("src.reel_generator.shutil.which", side_effect=lambda name: f"C:/bin/{name}.exe"),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
    ):
        result = generate_hyperframes_reel(
            post=post,
            output_path=out_mp4,
            project_dir=proj_dir,
            bgm_dir=bgm_dir,
            tts_fn=fail_if_tts_called,
        )

    assert tts_called is False
    assert deep_voice_seen == [False]
    assert result == out_mp4
    assert (proj_dir / "_recitation_raw.mp3").is_file()
    assert not (proj_dir / "_tts_voiceover.wav").exists()


def test_quran_reel_raises_when_minshawi_audio_unavailable(tmp_path: Path) -> None:
    from src.models import PostContent
    from src.reel_generator import generate_hyperframes_reel

    bgm_dir = tmp_path / "bgm"
    bgm_dir.mkdir(parents=True, exist_ok=True)
    (bgm_dir / "halal_ambient.mp3").write_bytes(b"ID3dummy-bgm")

    post = PostContent(
        id="quran:14:24",
        content_type="quran",
        arabic_text="أَلَمْ تَرَ كَيْفَ ضَرَبَ ٱللَّهُ مَثَلًا كَلِمَةً طَيِّبَةً كَشَجَرَةٍ طَيِّبَةٍ",
        english_text="A good word like a good tree.",
        reference_ar="سورة إبراهيم • الآية ٢٤",
        reference_en="IBRAHIM 14:24",
        audio_url="",
    )

    def fail_if_tts_called(**_kwargs) -> Path:
        raise AssertionError("Gemini TTS must never be called for Quran verses")

    with (
        patch("src.reel_generator.get_hyperframes_status", return_value=(True, "ok")),
        patch("src.reel_generator.fetch_specific_ayah", return_value=None),
    ):
        with pytest.raises(RuntimeError, match="ar.minshawi"):
            generate_hyperframes_reel(
                post=post,
                output_path=tmp_path / "out" / "fail.mp4",
                project_dir=tmp_path / "proj",
                bgm_dir=bgm_dir,
                tts_fn=fail_if_tts_called,
            )


def test_ambient_pad_filter_chain_contains_expected_filters() -> None:
    for token in ("highpass=", "lowpass=", "aecho="):
        assert token in AMBIENT_PAD_FILTER_CHAIN
    assert DEFAULT_PAD_TARGET_LUFS == -22.0
    sig = inspect.signature(generate_halal_ambient_pad)
    assert sig.parameters["duration_seconds"].default == 65.0
    assert sig.parameters["target_lufs"].default == -22.0


def test_generate_halal_ambient_pad_creates_seamless_continuous_wav(tmp_path: Path) -> None:
    out_wav = tmp_path / "bgm" / "halal_ambient_pad.wav"
    result = generate_halal_ambient_pad(out_wav, duration_seconds=4.0, sample_rate=24000)

    assert result == out_wav
    assert out_wav.is_file() and out_wav.stat().st_size > 0

    with wave.open(str(out_wav), "rb") as wf:
        assert wf.getnchannels() == 2
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 24000
        n_frames = wf.getnframes()
        duration = n_frames / wf.getframerate()
        assert duration == pytest.approx(4.0, abs=0.05)
        raw = wf.readframes(n_frames)

    samples = struct.unpack(f"<{len(raw) // 2}h", raw)
    max_abs = max(abs(s) for s in samples)
    assert 100 < max_abs < 32767

    # Continuous energy across every 0.25s window (zero abrupt silence gaps)
    win_samples = 24000 // 4 * 2  # stereo frames * 2 channels
    for offset in range(0, len(samples) - win_samples + 1, win_samples):
        chunk = samples[offset : offset + win_samples]
        rms = math.sqrt(sum(s * s for s in chunk) / len(chunk))
        assert rms > 40.0

    # Seamless loop boundary continuity on both stereo channels
    assert abs(samples[0] - samples[-2]) < max_abs * 0.25
    assert abs(samples[1] - samples[-1]) < max_abs * 0.25

    assert find_bgm_track(out_wav.parent) == out_wav


def test_generate_halal_ambient_pad_invalid_args_raise(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="duration_seconds"):
        generate_halal_ambient_pad(tmp_path / "bad.wav", duration_seconds=0.0)
    with pytest.raises(ValueError, match="sample_rate"):
        generate_halal_ambient_pad(tmp_path / "bad.wav", duration_seconds=2.0, sample_rate=0)


def test_detect_speech_bounds_finds_active_segments_around_silence(tmp_path: Path) -> None:
    sample_rate = 16000
    wav_path = tmp_path / "gapped_speech.wav"
    frames = bytearray()
    # 0.8s tone, 0.7s silence, 0.8s tone
    for idx in range(int(0.8 * sample_rate)):
        frames.extend(struct.pack("<h", int(10000 * math.sin(2.0 * math.pi * 300.0 * idx / sample_rate))))
    frames.extend(b"\x00\x00" * int(0.7 * sample_rate))
    for idx in range(int(0.8 * sample_rate)):
        frames.extend(struct.pack("<h", int(10000 * math.sin(2.0 * math.pi * 300.0 * idx / sample_rate))))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))

    bounds = detect_speech_bounds(wav_path, noise_db=-38.0, min_silence_duration=0.25)
    assert len(bounds) == 2
    assert bounds[0][0] == pytest.approx(0.0, abs=0.05)
    assert bounds[0][1] == pytest.approx(0.8, abs=0.1)
    assert bounds[1][0] == pytest.approx(1.5, abs=0.1)
    assert bounds[1][1] == pytest.approx(2.3, abs=0.05)


def test_detect_speech_bounds_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Audio file not found"):
        detect_speech_bounds(tmp_path / "missing.wav")


def test_compute_word_sync_timings_maps_words_monotonically() -> None:
    words = ["وَنَادَوْا", "يَا", "مَالِكُ", "لِيَقْضِ"]
    bounds = [(0.2, 1.4), (1.8, 3.0)]
    timings = compute_word_sync_timings(words, bounds)

    assert [w for w, _, _ in timings] == words
    assert timings[0][1] == pytest.approx(0.2, abs=0.01)
    assert timings[-1][2] == pytest.approx(3.0, abs=0.01)
    for idx, (_, start, end) in enumerate(timings):
        assert end > start
        if idx > 0:
            assert start >= timings[idx - 1][2] - 1e-4


def test_cairo_fonts_present_and_declared_in_fonts_css() -> None:
    fonts_dir = Path("src/templates/fonts")
    for fname in ("cairo-arabic-700.woff2", "cairo-arabic-900.woff2"):
        font_file = fonts_dir / fname
        assert font_file.is_file()
        assert font_file.stat().st_size > 1000
        assert font_file.read_bytes()[:4] == b"wOF2"

    css_text = (fonts_dir / "fonts.css").read_text(encoding="utf-8")
    assert "font-family: 'Cairo'" in css_text
    assert "cairo-arabic-700.woff2" in css_text
    assert "cairo-arabic-900.woff2" in css_text


def test_tajawal_fonts_present_and_declared_in_fonts_css() -> None:
    fonts_dir = Path("src/templates/fonts")
    for fname in ("tajawal-arabic-700.woff2", "tajawal-arabic-800.woff2"):
        font_file = fonts_dir / fname
        assert font_file.is_file()
        assert font_file.stat().st_size > 1000
        assert font_file.read_bytes()[:4] == b"wOF2"

    css_text = (fonts_dir / "fonts.css").read_text(encoding="utf-8")
    assert "font-family: 'Tajawal'" in css_text
    assert "tajawal-arabic-700.woff2" in css_text
    assert "tajawal-arabic-800.woff2" in css_text


def test_extract_word_timestamps_aligns_recognized_words_to_expected(tmp_path: Path) -> None:
    wav_path = _write_sine_wav(tmp_path / "speech.wav", duration_sec=4.0, sample_rate=16000)
    expected = ["ونادوا", "يا", "مالك", "ليقض", "علينا", "ربك"]

    fake_words = [
        SimpleNamespace(word=" وَنَادَوْا", start=0.10, end=0.75),
        SimpleNamespace(word=" يامالك", start=0.80, end=1.65),
        SimpleNamespace(word=" علينا", start=2.30, end=2.95),
        SimpleNamespace(word=" ربك", start=3.05, end=3.70),
    ]
    fake_model = SimpleNamespace(
        transcribe=lambda *_args, **_kwargs: ([SimpleNamespace(words=fake_words)], SimpleNamespace())
    )

    with patch("src.sources.audio_mastering._load_whisper_model", return_value=fake_model):
        timings = extract_word_timestamps(wav_path, expected_words=expected)

    assert [w for w, _, _ in timings] == expected
    assert timings[0] == ("ونادوا", pytest.approx(0.10, abs=1e-3), pytest.approx(0.75, abs=1e-3))
    assert timings[4] == ("علينا", pytest.approx(2.30, abs=1e-3), pytest.approx(2.95, abs=1e-3))
    assert timings[5] == ("ربك", pytest.approx(3.05, abs=1e-3), pytest.approx(3.70, abs=1e-3))
    for idx, (_, st, en) in enumerate(timings):
        assert en > st
        if idx > 0:
            assert st >= timings[idx - 1][2] - 1e-4


def test_extract_word_timestamps_falls_back_when_whisper_unavailable(tmp_path: Path) -> None:
    wav_path = _write_sine_wav(tmp_path / "fallback.wav", duration_sec=2.0, sample_rate=16000)
    expected = ["ونادوا", "يا", "مالك"]

    with patch("src.sources.audio_mastering._load_whisper_model", side_effect=ImportError("no whisper")):
        timings = extract_word_timestamps(wav_path, expected_words=expected)

    assert [w for w, _, _ in timings] == expected
    assert timings[0][1] == pytest.approx(0.0, abs=0.05)
    assert timings[-1][2] == pytest.approx(2.0, abs=0.05)


def test_extract_word_timestamps_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Audio file not found"):
        extract_word_timestamps(tmp_path / "missing.wav")


def test_extract_audio_envelope_returns_normalized_frames(tmp_path: Path) -> None:
    wav_path = _write_sine_wav(tmp_path / "tone.wav", duration_sec=2.0, sample_rate=16000)
    env = extract_audio_envelope(wav_path, fps=30)

    assert 58 <= len(env) <= 62
    assert all(0.0 <= v <= 1.0 for v in env)
    assert max(env) >= 0.85


def test_extract_audio_envelope_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Audio file not found"):
        extract_audio_envelope(tmp_path / "missing.wav")


def test_extract_word_timestamps_does_not_pass_initial_prompt(tmp_path: Path) -> None:
    wav_path = _write_sine_wav(tmp_path / "no_prompt.wav", duration_sec=3.0, sample_rate=16000)
    expected = ["كان", "النبي", "ﷺ", "يقوم", "الليل"]
    captured_kwargs: dict[str, object] = {}

    def fake_transcribe(_audio, **kwargs):
        captured_kwargs.update(kwargs)
        words = [
            SimpleNamespace(word="كان", start=0.0, end=0.25),
            SimpleNamespace(word="النبي", start=0.25, end=0.90),
        ]
        return ([SimpleNamespace(words=words)], SimpleNamespace())

    fake_model = SimpleNamespace(transcribe=fake_transcribe)
    with patch("src.sources.audio_mastering._load_whisper_model", return_value=fake_model):
        extract_word_timestamps(wav_path, expected_words=expected)

    assert "initial_prompt" not in captured_kwargs


def test_compute_word_sync_timings_expands_honorific_ligatures() -> None:
    ligature_timings = compute_word_sync_timings(["قال", "ﷺ", "آمين"], [(0.0, 10.0)])
    expanded_timings = compute_word_sync_timings(["قال", "صلى الله عليه وسلم", "آمين"], [(0.0, 10.0)])
    lig_dur = ligature_timings[1][2] - ligature_timings[1][1]
    exp_dur = expanded_timings[1][2] - expanded_timings[1][1]
    assert lig_dur == pytest.approx(exp_dur, abs=1e-4)

    other_ligs = compute_word_sync_timings(["و", "ﷻ", "ؑ", "ؓ"], [(0.0, 10.0)])
    one_char_dur = other_ligs[0][2] - other_ligs[0][1]
    for idx, glyph in ((1, "ﷻ"), (2, "ؑ"), (3, "ؓ")):
        assert other_ligs[idx][0] == glyph
        assert (other_ligs[idx][2] - other_ligs[idx][1]) > one_char_dur * 5


def test_align_recognized_to_expected_spans_ligature_over_whisper_tokens() -> None:
    expected = ["كان", "النبي", "ﷺ", "يقوم"]
    recognized = [
        ("كان", 0.00, 0.24),
        ("النبي", 0.24, 0.92),
        ("صلى", 0.92, 1.55),
        ("الله", 1.55, 2.20),
        ("عليه", 2.20, 2.95),
        ("وسلم", 2.95, 3.78),
        ("يقوم", 3.78, 5.26),
    ]
    aligned = _align_recognized_to_expected(expected, recognized, total_duration=5.5)

    assert [w for w, _, _ in aligned] == expected
    assert aligned[0] == ("كان", pytest.approx(0.00, abs=1e-3), pytest.approx(0.24, abs=1e-3))
    assert aligned[1] == ("النبي", pytest.approx(0.24, abs=1e-3), pytest.approx(0.92, abs=1e-3))
    assert aligned[2] == ("ﷺ", pytest.approx(0.92, abs=1e-3), pytest.approx(3.78, abs=1e-3))
    assert aligned[3] == ("يقوم", pytest.approx(3.78, abs=1e-3), pytest.approx(5.26, abs=1e-3))
