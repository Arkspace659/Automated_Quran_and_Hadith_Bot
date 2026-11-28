"""Unit and integration tests for src.video_generator."""

from __future__ import annotations

import asyncio
import inspect
import subprocess
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.models import PostContent
from src.sources.tts_client import (
    DEFAULT_ARABIC_VOICE,
    DEFAULT_TTS_LANGUAGE_CODE,
    DEFAULT_TTS_STYLE,
    synthesize_arabic_audio,
)
from src.video_generator import (
    DEFAULT_DURATION_FALLBACK,
    build_filter_complex,
    download_audio,
    find_ffmpeg,
    generate_content_video,
    generate_quran_video,
    probe_audio_duration,
)


def _sample_quran_post() -> PostContent:
    return PostContent(
        id="quran:1:1",
        content_type="quran",
        arabic_text="بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
        english_text="In the name of Allah, the Entirely Merciful, the Especially Merciful.",
        reference_ar="سورة الفاتحة • الآية 1",
        reference_en="Surah Al-Fatihah • Ayah 1",
        audio_url="https://cdn.islamic.network/quran/audio/128/ar.minshawi/1.mp3",
    )


def test_find_ffmpeg_prefers_path():
    with patch("src.video_generator.shutil.which", return_value="/usr/bin/ffmpeg"):
        assert find_ffmpeg() == "/usr/bin/ffmpeg"


def test_find_ffmpeg_falls_back_to_windows_default(tmp_path):
    fake_exe = tmp_path / "ffmpeg.exe"
    fake_exe.write_bytes(b"exe")
    with (
        patch("src.video_generator.shutil.which", return_value=None),
        patch("src.video_generator.DEFAULT_FFMPEG_FALLBACK", fake_exe),
    ):
        assert find_ffmpeg() == str(fake_exe)


def test_find_ffmpeg_raises_when_missing(tmp_path):
    missing_exe = tmp_path / "missing_ffmpeg.exe"
    with (
        patch("src.video_generator.shutil.which", return_value=None),
        patch("src.video_generator.DEFAULT_FFMPEG_FALLBACK", missing_exe),
    ):
        with pytest.raises(RuntimeError, match="FFmpeg executable not found"):
            find_ffmpeg()


def test_download_audio_writes_bytes(tmp_path):
    mock_resp = MagicMock()
    mock_resp.content = b"ID3-fake-mp3-data"
    dest = tmp_path / "nested" / "verse.mp3"

    with patch("src.video_generator.requests.get", return_value=mock_resp) as mock_get:
        out = download_audio("https://cdn.example.com/1.mp3", dest, timeout=15)

    mock_get.assert_called_once_with("https://cdn.example.com/1.mp3", timeout=15)
    mock_resp.raise_for_status.assert_called_once()
    assert out == dest
    assert dest.read_bytes() == b"ID3-fake-mp3-data"


def test_download_audio_rejects_empty_url(tmp_path):
    with pytest.raises(ValueError, match="audio_url"):
        download_audio("", tmp_path / "a.mp3")


def test_probe_audio_duration_uses_ffprobe_stdout(tmp_path):
    audio = tmp_path / "a.mp3"
    audio.write_bytes(b"mp3")
    ffprobe_res = MagicMock(returncode=0, stdout="14.25\n", stderr="")

    with (
        patch("src.video_generator._find_ffprobe", return_value="ffprobe"),
        patch("src.video_generator.subprocess.run", return_value=ffprobe_res),
    ):
        assert probe_audio_duration(audio, ffmpeg_bin="ffmpeg") == 14.25


def test_probe_audio_duration_falls_back_to_ffmpeg_stderr(tmp_path):
    audio = tmp_path / "a.mp3"
    audio.write_bytes(b"mp3")
    ffmpeg_res = MagicMock(
        returncode=1,
        stdout="",
        stderr="  Duration: 00:01:05.50, start: 0.000000, bitrate: 128 kb/s",
    )

    with (
        patch("src.video_generator._find_ffprobe", return_value=None),
        patch("src.video_generator.subprocess.run", return_value=ffmpeg_res),
    ):
        assert probe_audio_duration(audio, ffmpeg_bin="ffmpeg") == 65.5


def test_probe_audio_duration_defaults_when_unparseable(tmp_path):
    audio = tmp_path / "a.mp3"
    audio.write_bytes(b"mp3")
    ffmpeg_res = MagicMock(returncode=1, stdout="", stderr="no duration here")

    with (
        patch("src.video_generator._find_ffprobe", return_value=None),
        patch("src.video_generator.subprocess.run", return_value=ffmpeg_res),
    ):
        assert probe_audio_duration(audio, ffmpeg_bin="ffmpeg") == DEFAULT_DURATION_FALLBACK


def test_generate_quran_video_signature():
    sig = inspect.signature(generate_quran_video)
    params = list(sig.parameters.keys())
    assert params == [
        "post",
        "output_path",
        "branding",
        "width",
        "height",
        "fps",
        "image_path",
    ]
    assert sig.parameters["branding"].default == "Daily Guidance • هداية يومية"
    assert sig.parameters["width"].default == 1080
    assert sig.parameters["height"].default == 1350
    assert sig.parameters["fps"].default == 24
    assert sig.parameters["image_path"].default is None


def test_build_filter_complex_progress_bar_only():
    fc = build_filter_complex(duration=8.0, width=1080, height=1350, fps=24)
    assert "zoompan" not in fc
    assert "showwaves" not in fc
    assert "color=c=#e5c158@0.95:s=1080x6:r=24" in fc
    assert "overlay=x='min(0,-W+(t/8.000)*W)':y=H-6:shortest=1[vout]" in fc


def test_generate_quran_video_command_and_cleanup(tmp_path):
    post = _sample_quran_post()
    out_mp4 = tmp_path / "out" / "post.mp4"
    created_tmp_dirs: list[Path] = []
    concat_contents: list[str] = []

    def fake_download(url: str, dest: str | Path, timeout: int = 30) -> Path:
        p = Path(dest)
        created_tmp_dirs.append(p.parent)
        p.write_bytes(b"fake-mp3")
        return p

    def fake_frames(
        post: PostContent,
        output_dir: str | Path,
        branding: str = "Daily Guidance • هداية يومية",
        width: int = 1080,
        height: int = 1350,
    ) -> list[Path]:
        out_dir = Path(output_dir)
        frames = []
        for idx in range(3):
            f = out_dir / f"frame_{idx:03d}.png"
            f.write_bytes(b"\x89PNG\r\n\x1a\n")
            frames.append(f)
        return frames

    def fake_run(cmd, **kwargs):
        concat_idx = cmd.index("-i") + 1
        concat_contents.append(Path(cmd[concat_idx]).read_text(encoding="utf-8"))
        return MagicMock(returncode=0, stdout="", stderr="")

    with (
        patch("src.video_generator.find_ffmpeg", return_value="ffmpeg-bin"),
        patch("src.video_generator.download_audio", side_effect=fake_download),
        patch("src.video_generator.probe_audio_duration", return_value=6.0),
        patch(
            "src.image_generator.generate_video_highlight_frames",
            side_effect=fake_frames,
            create=True,
        ),
        patch("src.video_generator.subprocess.run", side_effect=fake_run) as mock_run,
    ):
        result = generate_quran_video(post=post, output_path=out_mp4)

    assert result == out_mp4
    assert len(created_tmp_dirs) == 1
    assert not created_tmp_dirs[0].exists()

    cmd = mock_run.call_args.args[0]
    assert cmd[0] == "ffmpeg-bin"
    assert "-f" in cmd and cmd[cmd.index("-f") + 1] == "concat"
    assert "-safe" in cmd and cmd[cmd.index("-safe") + 1] == "0"
    assert "-r" in cmd and cmd[cmd.index("-r") + 1] == "24"
    assert "-c:v" in cmd and cmd[cmd.index("-c:v") + 1] == "libx264"
    assert "-pix_fmt" in cmd and cmd[cmd.index("-pix_fmt") + 1] == "yuv420p"
    assert "-c:a" in cmd and cmd[cmd.index("-c:a") + 1] == "aac"
    assert "-b:a" in cmd and cmd[cmd.index("-b:a") + 1] == "192k"
    assert "-movflags" in cmd and cmd[cmd.index("-movflags") + 1] == "+faststart"
    assert "-shortest" in cmd
    fc_val = cmd[cmd.index("-filter_complex") + 1]
    assert "zoompan" not in fc_val
    assert "showwaves" not in fc_val
    assert "overlay=" in fc_val
    assert str(out_mp4) == cmd[-1]

    # Verify concat file has 3 frames + 1 repeated last frame for concat demuxer safety.
    assert len(concat_contents) == 1
    file_lines = [ln for ln in concat_contents[0].splitlines() if ln.startswith("file ")]
    dur_lines = [ln for ln in concat_contents[0].splitlines() if ln.startswith("duration ")]
    assert len(file_lines) == 4
    assert len(dur_lines) == 3
    assert file_lines[-1] == file_lines[-2]


def test_generate_quran_video_cleans_up_temp_dir_on_failure(tmp_path):
    post = _sample_quran_post()
    out_mp4 = tmp_path / "post.mp4"
    created_tmp_dirs: list[Path] = []

    def fake_download(url: str, dest: str | Path, timeout: int = 30) -> Path:
        p = Path(dest)
        created_tmp_dirs.append(p.parent)
        p.write_bytes(b"fake-mp3")
        return p

    def fake_frames(post, output_dir, **kwargs):
        f = Path(output_dir) / "frame_000.png"
        f.write_bytes(b"\x89PNG\r\n\x1a\n")
        return [f]

    mock_proc = MagicMock(returncode=1, stdout="", stderr="boom")
    with (
        patch("src.video_generator.find_ffmpeg", return_value="ffmpeg-bin"),
        patch("src.video_generator.download_audio", side_effect=fake_download),
        patch("src.video_generator.probe_audio_duration", return_value=5.0),
        patch(
            "src.image_generator.generate_video_highlight_frames",
            side_effect=fake_frames,
            create=True,
        ),
        patch("src.video_generator.subprocess.run", return_value=mock_proc),
    ):
        with pytest.raises(RuntimeError, match="FFmpeg video render failed"):
            generate_quran_video(post=post, output_path=out_mp4)

    assert len(created_tmp_dirs) == 1
    assert not created_tmp_dirs[0].exists()


def test_generate_quran_video_integration_real_ffmpeg(tmp_path):
    try:
        ffmpeg_bin = find_ffmpeg()
    except RuntimeError:
        pytest.skip("ffmpeg not installed")

    post = _sample_quran_post()
    sample_mp3 = tmp_path / "sample.mp3"
    out_mp4 = tmp_path / "rendered.mp4"

    subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=1.2",
            "-c:a",
            "libmp3lame",
            str(sample_mp3),
        ],
        check=True,
        capture_output=True,
    )

    def fake_frames(
        post: PostContent,
        output_dir: str | Path,
        branding: str = "Daily Guidance • هداية يومية",
        width: int = 1080,
        height: int = 1350,
    ) -> list[Path]:
        out_dir = Path(output_dir)
        frames: list[Path] = []
        colors = ["0x0f281e", "0x153628", "0x1b4433"]
        for idx, color in enumerate(colors):
            frame_path = out_dir / f"frame_{idx:03d}.png"
            subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    f"color=c={color}:s={width}x{height}",
                    "-frames:v",
                    "1",
                    str(frame_path),
                ],
                check=True,
                capture_output=True,
            )
            frames.append(frame_path)
        return frames

    mp3_bytes = sample_mp3.read_bytes()
    mock_resp = MagicMock(content=mp3_bytes)

    with (
        patch("src.video_generator.requests.get", return_value=mock_resp),
        patch(
            "src.image_generator.generate_video_highlight_frames",
            side_effect=fake_frames,
            create=True,
        ),
    ):
        rendered = generate_quran_video(
            post=post,
            output_path=out_mp4,
        )

    assert rendered.is_file()
    assert rendered.stat().st_size > 5_000


def _sample_hadith_post() -> PostContent:
    return PostContent(
        id="hadith:bukhari:1",
        content_type="hadith",
        arabic_text="إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
        english_text="Actions are but by intentions.",
        reference_ar="صحيح البخاري • 1",
        reference_en="Sahih al-Bukhari • 1",
        audio_url="",
    )


def _sample_dua_post() -> PostContent:
    return PostContent(
        id="dua:hisn:1",
        content_type="dua",
        arabic_text="اللَّهُمَّ أَعِنِّي عَلَى ذِكْرِكَ وَشُكْرِكَ وَحُسْنِ عِبَادَتِكَ",
        english_text="O Allah, help me remember You, thank You, and worship You well.",
        reference_ar="حصن المسلم",
        reference_en="Hisn al-Muslim",
        audio_url="",
    )


def test_synthesize_arabic_audio_uses_gemini_tts_and_wraps_pcm_as_wav(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    dest = tmp_path / "nested" / "tts.wav"

    fake_inline = MagicMock(data=b"\x01\x00\x02\x00", mime_type="audio/L16;rate=24000")
    fake_part = MagicMock(inline_data=fake_inline)
    fake_candidate = MagicMock(content=MagicMock(parts=[fake_part]))
    fake_resp = MagicMock(candidates=[fake_candidate])

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = fake_resp

    with patch("src.sources.tts_client.genai.Client", return_value=mock_client) as mock_cls:
        out = synthesize_arabic_audio("بِسْمِ اللَّهِ", dest)

    mock_cls.assert_called_once_with(
        api_key="test-key",
        http_options={"api_version": "v1beta"},
    )
    mock_client.models.generate_content.assert_called_once()
    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    assert call_kwargs["model"] == "gemini-3.8-flash-tts"
    content = call_kwargs["contents"]
    assert content.parts[0].text == "بِسْمِ اللَّهِ"
    assert content.parts[0].speech_metadata.style == DEFAULT_TTS_STYLE
    speech_cfg = call_kwargs["config"].speech_config
    assert speech_cfg.language_code == DEFAULT_TTS_LANGUAGE_CODE
    assert speech_cfg.voice_config.prebuilt_voice_config.voice_name == "Charon"
    assert out == dest
    assert dest.read_bytes().startswith(b"RIFF")


def test_synthesize_arabic_audio_allows_custom_style_and_voice(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    dest = tmp_path / "custom.wav"

    fake_inline = MagicMock(data=b"RIFF\x00\x00\x00\x00WAVE", mime_type="audio/wav")
    fake_part = MagicMock(inline_data=fake_inline)
    fake_candidate = MagicMock(content=MagicMock(parts=[fake_part]))
    fake_resp = MagicMock(candidates=[fake_candidate])

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = fake_resp

    with patch("src.sources.tts_client.genai.Client", return_value=mock_client):
        out = synthesize_arabic_audio(
            "الحَمْدُ لِلَّهِ",
            dest,
            voice="Orus",
            style=None,
            language_code="ar",
        )

    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    part = call_kwargs["contents"].parts[0]
    assert part.text == "الحَمْدُ لِلَّهِ"
    assert part.speech_metadata is None
    assert call_kwargs["config"].speech_config.voice_config.prebuilt_voice_config.voice_name == "Orus"
    assert out == dest


def test_synthesize_arabic_audio_requires_api_key(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        synthesize_arabic_audio("السَّلَامُ عَلَيْكُمْ", tmp_path / "no_key.wav")


def test_synthesize_arabic_audio_rejects_empty_text(tmp_path):
    with pytest.raises(ValueError, match="text"):
        synthesize_arabic_audio("   ", tmp_path / "empty.wav")


def test_generate_content_video_signature():
    sig = inspect.signature(generate_content_video)
    params = list(sig.parameters.keys())
    assert params == [
        "post",
        "output_path",
        "branding",
        "width",
        "height",
        "fps",
        "image_path",
        "max_steps",
        "theme",
        "tts_voice",
        "tts_model",
        "tts_style",
    ]
    assert sig.parameters["max_steps"].default == 24
    assert sig.parameters["theme"].default is None
    assert sig.parameters["tts_voice"].default == DEFAULT_ARABIC_VOICE
    assert sig.parameters["tts_model"].default == "gemini-3.8-flash-tts"


def test_generate_content_video_hadith_uses_tts_and_passes_theme_and_max_steps(tmp_path):
    post = _sample_hadith_post()
    out_mp4 = tmp_path / "hadith.mp4"
    recorded_frame_calls: list[dict[str, object]] = []

    def fake_tts(text: str, output_path: str | Path, voice: str = DEFAULT_ARABIC_VOICE, model: str = "gemini-3.8-flash-tts", **kwargs) -> Path:
        p = Path(output_path)
        p.write_bytes(b"fake-tts-wav")
        return p

    def fake_frames(
        post: PostContent,
        output_dir: str | Path,
        branding: str = "Daily Guidance • هداية يومية",
        width: int = 1080,
        height: int = 1350,
        max_steps: int = 24,
        mood: str | None = None,
    ) -> list[Path]:
        recorded_frame_calls.append({"max_steps": max_steps, "mood": mood})
        f = Path(output_dir) / "frame_000.png"
        f.write_bytes(b"\x89PNG\r\n\x1a\n")
        return [f]

    with (
        patch("src.video_generator.find_ffmpeg", return_value="ffmpeg-bin"),
        patch("src.video_generator.download_audio") as mock_download,
        patch("src.video_generator.synthesize_arabic_audio", side_effect=fake_tts) as mock_tts,
        patch("src.video_generator.probe_audio_duration", return_value=7.5),
        patch(
            "src.image_generator.generate_video_highlight_frames",
            side_effect=fake_frames,
            create=True,
        ),
        patch(
            "src.video_generator.subprocess.run",
            return_value=MagicMock(returncode=0, stdout="", stderr=""),
        ),
    ):
        result = generate_content_video(
            post=post,
            output_path=out_mp4,
            max_steps=16,
            theme="ocean_calm",
            tts_voice="Orus",
        )

    assert result == out_mp4
    mock_download.assert_not_called()
    mock_tts.assert_called_once()
    assert mock_tts.call_args.args[0] == post.arabic_text
    assert mock_tts.call_args.kwargs["voice"] == "Orus"
    assert recorded_frame_calls == [{"max_steps": 16, "mood": "ocean_calm"}]


def test_generate_content_video_dua_uses_tts_fallback(tmp_path):
    post = _sample_dua_post()
    out_mp4 = tmp_path / "dua.mp4"

    def fake_tts(text: str, output_path: str | Path, voice: str = DEFAULT_ARABIC_VOICE, model: str = "gemini-3.8-flash-tts", **kwargs) -> Path:
        p = Path(output_path)
        p.write_bytes(b"fake-dua-tts")
        return p

    def fake_frames(post: PostContent, output_dir: str | Path, **kwargs) -> list[Path]:
        f = Path(output_dir) / "frame_000.png"
        f.write_bytes(b"\x89PNG\r\n\x1a\n")
        return [f]

    with (
        patch("src.video_generator.find_ffmpeg", return_value="ffmpeg-bin"),
        patch("src.video_generator.download_audio") as mock_download,
        patch("src.video_generator.synthesize_arabic_audio", side_effect=fake_tts) as mock_tts,
        patch("src.video_generator.probe_audio_duration", return_value=5.0),
        patch(
            "src.image_generator.generate_video_highlight_frames",
            side_effect=fake_frames,
            create=True,
        ),
        patch(
            "src.video_generator.subprocess.run",
            return_value=MagicMock(returncode=0, stdout="", stderr=""),
        ),
    ):
        result = generate_content_video(post=post, output_path=out_mp4)

    assert result == out_mp4
    mock_download.assert_not_called()
    mock_tts.assert_called_once()
    assert mock_tts.call_args.args[0] == post.arabic_text
    assert mock_tts.call_args.kwargs["voice"] == DEFAULT_ARABIC_VOICE
