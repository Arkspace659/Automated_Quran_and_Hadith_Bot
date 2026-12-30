"""Tests for the HyperFrames 9:16 reel project builder and reel_generator."""

from __future__ import annotations

import json
import re
import subprocess
import wave
from pathlib import Path
from unittest.mock import patch

import pytest

from src.hyperframes_reel import (
    build_reel_project,
    chunk_bilingual_captions,
    elongate_andalusi_word,
    highlight_keywords_ar,
    highlight_keywords_en,
)
from src.hyperframes_reel.split_horizon import resolve_split_horizon_pace
from src.models import ContentType, PostContent
from src.reel_generator import (
    _resolve_hyperframes_cmd,
    find_bgm_track,
    generate_hyperframes_reel,
    get_hyperframes_status,
    is_hyperframes_available,
    run_hyperframes_check,
)


def _write_dummy_wav(path: Path, duration_sec: float = 4.5, sample_rate: int = 16000) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(duration_sec * sample_rate)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)
    return path


def _make_post(content_type: ContentType) -> PostContent:
    if content_type == "misconception":
        return PostContent(
            id="misconception:1",
            content_type="misconception",
            question_ar="هل يتعارض الصبر مع الأخذ بالأسباب؟",
            question_en="Does patience mean doing nothing?",
            arabic_text="الصَّبْرُ الحَقُّ هُوَ الثَّبَاتُ مَعَ السَّعْيِ وَالتَّوَكُّلِ عَلَى اللَّهِ.",
            english_text="True patience is steadfastness paired with effort and trust in Allah.",
            reference_ar="توضيح مفاهيمي",
            reference_en="FAITH CLARITY • 01",
        )
    return PostContent(
        id=f"{content_type}:1",
        content_type=content_type,
        arabic_text="رَبَّنَا أَوْزِعْنِي أَنْ أَشْكُرَ نِعْمَتَكَ وَأَنْ أَعْمَلَ صَالِحًا تَرْضَاهُ",
        english_text="My Lord, enable me to be grateful and to work righteousness of which You will approve.",
        reference_ar="سورة الأحقاف • الآية ١٥",
        reference_en="AL-AHQAF 46:15",
        narrator_en="Narrated in Sahih al-Bukhari" if content_type == "hadith" else "",
        series_label="Light of Seerah" if content_type == "seerah" else "",
    )


@pytest.mark.parametrize(
    "content_type",
    ["seerah", "misconception", "quran", "hadith", "rabbana_dua"],
)
def test_build_reel_project_all_content_types(tmp_path: Path, content_type: ContentType) -> None:
    post = _make_post(content_type)
    wav_path = _write_dummy_wav(tmp_path / "input_vo.wav", duration_sec=5.0)
    bgm_path = tmp_path / "nasheed_ambient.mp3"
    bgm_path.write_bytes(b"ID3dummy-mp3")

    project_dir = tmp_path / f"proj_{content_type}"
    spec = build_reel_project(
        post=post,
        project_dir=project_dir,
        voiceover_path=wav_path,
        bgm_path=bgm_path,
    )

    assert spec.width == 1080
    assert spec.height == 1920
    assert spec.fps == 30
    assert spec.hook.duration == pytest.approx(3.0, abs=0.05)
    assert spec.story.duration == pytest.approx(6.0, abs=0.05)
    assert spec.voiceover_path is not None and spec.voiceover_path.is_file()
    assert spec.total_duration == pytest.approx(12.0, abs=0.05)

    index_html = (project_dir / "index.html").read_text(encoding="utf-8")
    hook_html = (project_dir / "compositions" / "hook.html").read_text(encoding="utf-8")
    story_html = (project_dir / "compositions" / "story.html").read_text(encoding="utf-8")
    outro_html = (project_dir / "compositions" / "outro.html").read_text(encoding="utf-8")

    # Root contract & dimensions
    assert 'data-composition-id="main"' in index_html
    assert 'data-width="1080"' in index_html
    assert 'data-height="1920"' in index_html
    assert 'data-fps="30"' in index_html
    assert 'data-composition-variables=' in index_html
    assert 'window.__timelines["main"] = tl;' in index_html

    # Sub-composition hosts & timelines
    for scene in ("hook", "story", "outro"):
        assert f'data-composition-id="{scene}"' in index_html
        assert f'data-composition-src="compositions/{scene}.html"' in index_html

    assert 'window.__timelines["hook"] = tl;' in hook_html
    assert 'window.__timelines["story"] = tl;' in story_html
    assert 'window.__timelines["outro"] = tl;' in outro_html

    # Deterministic contract: no Date.now(), no Math.random(), no repeat: -1
    for content in (index_html, hook_html, story_html, outro_html):
        assert "Date.now" not in content
        assert "Math.random" not in content
        assert "repeat: -1" not in content

    # Audio tracks: voiceover + ducked bgm
    assert (project_dir / "assets" / "audio" / "voiceover.wav").is_file()
    assert (project_dir / "assets" / "audio" / "bgm" / "nasheed_ambient.mp3").is_file()
    assert '<audio' in index_html and 'id="voiceover"' in index_html
    assert 'id="bgm"' in index_html and 'data-volume="0.14"' in index_html

    # Bundled fonts copied
    assert (project_dir / "assets" / "fonts" / "amiri-arabic-700.woff2").is_file()
    assert (project_dir / "assets" / "fonts" / "inter-latin-500.woff2").is_file()

    # Rounded pill title removed; editable bindings & gold highlights preserved
    assert 'class="badge-pill"' not in hook_html
    assert 'id="hook-badge-pill"' not in hook_html
    assert 'data-var-text="reference_ar"' in story_html
    assert 'data-var-text="reference_en"' in story_html
    assert 'data-var-text="creator_handle"' in outro_html
    assert '<span class="gold-hl">' in story_html

    if content_type == "misconception":
        assert '<span class="gold-hl">patience</span>' in hook_html
        assert "Does patience mean doing nothing?" in re.sub(r"<[^>]+>", "", hook_html)


def test_seerah_hook_uses_post_hook_ar_en(tmp_path: Path) -> None:
    """When post.hook_ar/hook_en are non-empty, hook.html displays them in the first 3s."""
    post = PostContent.model_construct(
        id="seerah:cave",
        content_type="seerah",
        arabic_text="لَا تَحْزَنْ إِنَّ اللَّهَ مَعَنَا",
        english_text="Do not grieve; indeed Allah is with us.",
        reference_ar="غار ثور",
        reference_en="CAVE OF THAWR",
        hook_ar="مَاذَا قَالَ النَّبِيُّ ﷺ فِي أَصْعَبِ لَحْظَةٍ؟",
        hook_en="What did the Prophet say at his darkest hour?",
    )
    project_dir = tmp_path / "proj_seerah_hook"
    spec = build_reel_project(post=post, project_dir=project_dir)

    assert spec.hook.start == 0.0
    assert spec.hook.duration == pytest.approx(3.0, abs=0.05)
    hook_html = (project_dir / "compositions" / "hook.html").read_text(encoding="utf-8")
    plain_hook = re.sub(r"<[^>]+>", "", hook_html)
    assert "What did the Prophet say at his darkest hour?" in plain_hook
    assert "مَاذَا قَالَ النَّبِيُّ ﷺ" in plain_hook


def test_index_variables_json_is_valid(tmp_path: Path) -> None:
    post = _make_post("quran")
    project_dir = tmp_path / "proj_vars"
    build_reel_project(post=post, project_dir=project_dir)

    index_html = (project_dir / "index.html").read_text(encoding="utf-8")
    match = re.search(r'data-composition-variables="([^"]+)"', index_html)
    assert match is not None
    raw_json = match.group(1).replace("&quot;", '"').replace("&amp;", "&")
    variables = json.loads(raw_json)
    ids = {item["id"] for item in variables}
    assert {"badge_label", "hook_ar", "story_ar", "reference_ar", "reference_en", "creator_handle"} <= ids


def test_selective_gold_highlights_preserve_tashkeel() -> None:
    ar_out = highlight_keywords_ar("أَعْمَلَ صَالِحًا تَرْضَاهُ")
    assert '<span class="gold-hl">صَالِحًا</span>' in ar_out

    en_out = highlight_keywords_en("to work righteousness of which You will approve")
    assert '<span class="gold-hl">righteousness</span>' in en_out


def test_find_bgm_track_picks_first_supported_file(tmp_path: Path) -> None:
    bgm_dir = tmp_path / "bgm"
    assert find_bgm_track(bgm_dir) is None
    bgm_dir.mkdir()
    (bgm_dir / "notes.txt").write_text("ignore", encoding="utf-8")
    (bgm_dir / "b_ambient.wav").write_bytes(b"RIFF")
    (bgm_dir / "a_nasheed.mp3").write_bytes(b"ID3")
    found = find_bgm_track(bgm_dir)
    assert found is not None
    assert found.name == "a_nasheed.mp3"


def test_is_hyperframes_available_rejects_old_node() -> None:
    def fake_run(cmd, **_kwargs):
        if Path(cmd[0]).name.startswith("node"):
            return subprocess.CompletedProcess(cmd, 0, stdout="v22.15.0\n", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="0.10.10\n", stderr="")

    with (
        patch("src.reel_generator.shutil.which", side_effect=lambda name: f"C:/bin/{name}.exe"),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
        patch("src.reel_generator.master_voiceover_tune", side_effect=lambda src, dst: _write_dummy_wav(Path(dst), duration_sec=3.5)),
    ):
        ok, detail = get_hyperframes_status()
        assert ok is False
        assert "22.19.0" in detail
        assert is_hyperframes_available() is False


def test_is_hyperframes_available_accepts_node_22_19_plus() -> None:
    def fake_run(cmd, **_kwargs):
        if Path(cmd[0]).name.startswith("node"):
            return subprocess.CompletedProcess(cmd, 0, stdout="v22.19.0\n", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="0.10.10\n", stderr="")

    with (
        patch("src.reel_generator.shutil.which", side_effect=lambda name: f"C:/bin/{name}.exe"),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
        patch("src.reel_generator.master_voiceover_tune", side_effect=lambda src, dst: _write_dummy_wav(Path(dst), duration_sec=3.5)),
    ):
        ok, detail = get_hyperframes_status()
        assert ok is True
        assert "0.10.10" in detail
        assert is_hyperframes_available() is True


def test_generate_hyperframes_reel_mocked_pipeline(tmp_path: Path) -> None:
    post = _make_post("rabbana_dua")
    output_mp4 = tmp_path / "output" / "latest_reel.mp4"
    project_dir = tmp_path / "hf_proj"

    def fake_tts(text: str, output_path: Path, **_kwargs) -> Path:
        return _write_dummy_wav(Path(output_path), duration_sec=3.5)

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

    with (
        patch("src.reel_generator.shutil.which", side_effect=lambda name: f"C:/bin/{name}.exe"),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
        patch("src.reel_generator.master_voiceover_tune", side_effect=lambda src, dst: _write_dummy_wav(Path(dst), duration_sec=3.5)),
    ):
        result = generate_hyperframes_reel(
            post=post,
            output_path=output_mp4,
            project_dir=project_dir,
            tts_fn=fake_tts,
        )

    assert result == output_mp4
    assert output_mp4.is_file() and output_mp4.stat().st_size > 0
    assert (project_dir / "index.html").is_file()


@pytest.mark.parametrize(
    ("content_type", "topic_tag", "expected_scene", "expected_marker"),
    [
        ("misconception", "patience_hardship", "traveler_dawn", "td-horizon-sun"),
        ("quran", "guidance_light", "mushaf_light", "ml-mushaf"),
        ("seerah", "hijrah_journey", "desert_caravan", "dc-caravan"),
        ("hadith", "mercy_prayer", "mosque_prayer", "mp-lantern"),
    ],
)
def test_figurative_scenes_render_and_lint_cleanly(
    tmp_path: Path,
    content_type: ContentType,
    topic_tag: str,
    expected_scene: str,
    expected_marker: str,
) -> None:
    post = PostContent(
        id=f"{content_type}:fig",
        content_type=content_type,
        arabic_text="رَبَّنَا أَوْزِعْنِي أَنْ أَشْكُرَ نِعْمَتَكَ",
        english_text="My Lord, enable me to be grateful for Your favor.",
        reference_ar="سورة الأحقاف",
        reference_en="AL-AHQAF 46:15",
        topic_tag=topic_tag,
    )
    project_dir = tmp_path / f"fig_{expected_scene}"
    spec = build_reel_project(post=post, project_dir=project_dir)

    assert spec.figurative_scene == expected_scene
    index_html = (project_dir / "index.html").read_text(encoding="utf-8")
    assert 'id="figurative-stage"' in index_html
    assert expected_marker in index_html

    if is_hyperframes_available():
        cmd = _resolve_hyperframes_cmd()
        assert cmd is not None
        res = subprocess.run(
            [*cmd, "lint", "--json"],
            cwd=str(project_dir),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert res.returncode == 0, res.stdout + res.stderr
        payload = json.loads(res.stdout)
        assert payload["ok"] is True
        assert payload["errorCount"] == 0


def test_split_horizon_style_and_max_duration_cap(tmp_path: Path) -> None:
    post = _make_post("rabbana_dua")
    long_wav = _write_dummy_wav(tmp_path / "long_vo.wav", duration_sec=75.0)
    bgm_path = tmp_path / "halal_ambient_pad.wav"
    _write_dummy_wav(bgm_path, duration_sec=60.0)
    project_dir = tmp_path / "proj_split_horizon"

    spec = build_reel_project(
        post=post,
        project_dir=project_dir,
        voiceover_path=long_wav,
        bgm_path=bgm_path,
        style="split_horizon",
        max_duration=60.0,
    )

    assert spec.style == "split_horizon"
    assert spec.total_duration == 60.0

    index_html = (project_dir / "index.html").read_text(encoding="utf-8")
    assert 'id="sh-sky"' in index_html
    assert 'id="sh-horizon-line"' in index_html
    assert 'id="sh-ground"' in index_html
    assert 'id="sh-stars-far"' in index_html
    assert 'id="sh-stars-near"' in index_html
    assert 'id="sh-hills-back"' in index_html
    assert 'id="sh-hills-front"' in index_html
    assert 'id="sh-grain-rect"' in index_html
    assert 'id="sh-b5-roots-overlay"' in index_html
    assert 'id="sh-beat-5-roots"' in index_html
    assert 'scale(1.55)' in index_html
    assert "font-family: 'Tajawal'" in index_html
    assert "tajawal-arabic-700.woff2" in index_html
    assert "tajawal-arabic-800.woff2" in index_html
    assert 'class="sh-word"' in index_html
    assert 'id="sh-w-0-0"' in index_html
    assert 'id="sh-sky-bokeh-0"' in index_html
    assert 'id="sh-b5-canopy-core"' in index_html
    assert 'id="sh-b5-root-pulse-0"' in index_html
    assert 'id="sh-b6-ray-0"' in index_html
    assert 'id="sh-b6-star-0"' in index_html
    assert 'id="sh-panorama-cam"' in index_html
    assert 'data-scene-theme="gratitude_blessing"' in index_html
    assert 'id="sh-roots-world"' in index_html
    assert 'id="sh-panorama-trail"' in index_html
    assert 'id="sh-beat-edge-mask"' in index_html
    assert 'tl.fromTo("#sh-panorama-cam", { x: 0.0 }' in index_html
    assert "x: -1058.0" in index_html
    assert "x: -5400.0" in index_html
    assert 'ease: "power2.inOut"' in index_html
    assert 'ease: "sine.inOut"' in index_html
    assert (project_dir / "assets" / "fonts" / "tajawal-arabic-700.woff2").is_file()
    assert (project_dir / "assets" / "fonts" / "tajawal-arabic-800.woff2").is_file()
    # Gratitude dua directs 6 serene scenes at 60s (omitting Beat 3 crucible flames)
    assert 'id="sh-beat-3"' not in index_html
    assert 'id="sh-beat-5"' in index_html
    assert 'id="sh-beat-6"' in index_html
    assert 'id="sh-b5-root-0"' in index_html
    assert 'id="sh-b6-shard-0"' in index_html
    assert 'id="sh-cap-0"' in index_html
    assert "اللهم آمين" in index_html
    assert 'data-duration="60.00"' in index_html
    assert 'id="bgm"' in index_html and 'data-volume="0.34"' in index_html
    assert 'data-fade-in="0.2"' in index_html
    assert "repeat: -1" not in index_html
    assert "Math.random" not in index_html
    assert "Date.now" not in index_html

    if is_hyperframes_available():
        cmd = _resolve_hyperframes_cmd()
        assert cmd is not None
        res = subprocess.run(
            [*cmd, "lint", "--json"],
            cwd=str(project_dir),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert res.returncode == 0, res.stdout + res.stderr
        payload = json.loads(res.stdout)
        assert payload["ok"] is True
        assert payload["errorCount"] == 0


def test_split_horizon_captions_non_overlapping() -> None:
    chunks = chunk_bilingual_captions(
        "اللهم إني أبرأ من حولي وقوتي إلى حولك وقوتك واحفظني بحفظك",
        "O Allah I disavow my own strength and power for Your strength and power protect me",
        total_duration=18.0,
    )
    assert len(chunks) >= 3
    for idx in range(len(chunks) - 1):
        end_cur = round(chunks[idx].start + chunks[idx].duration, 2)
        assert end_cur <= chunks[idx + 1].start
    last_end = round(chunks[-1].start + chunks[-1].duration, 2)
    assert last_end <= 18.0


def test_split_horizon_captions_clause_aligned_sheikh_dua() -> None:
    ar_text = (
        "اللهم إني أبرأ من حولي وقوتي إلى حولك وقوتك. "
        "اللهم أعني ولا تعن علي، وانصرني ولا تنصر علي. "
        "عند كربتي، اجعل ما أخافه برداً وسلاماً على إبراهيم. "
        "اللهم أصلح لي شأني كله، واكتب لي عملاً صالحاً ترضاه، وأصلح لي قلبي. "
        "اللهم اكفني هم التفكير والترتيب، ودبّر لي فإني لا أحسن التدبير."
    )
    en_text = (
        "O Allah, I disavow my own strength and power and seek refuge in Your strength and power. "
        "O Allah, aid me and do not aid against me, grant me victory and do not grant victory against me. "
        "In my distress, make what I fear coolness and peace upon Ibrahim. "
        "O Allah, rectify all my affairs, decree for me righteous deeds pleasing to You, and rectify my heart. "
        "O Allah, suffice me from the burden of overthinking and planning, and arrange my affairs for I do not plan well."
    )
    chunks = chunk_bilingual_captions(ar_text, en_text, total_duration=21.6)
    ibrahim_chunks = [ch for ch in chunks if "إبراهيم" in re.sub(r"<[^>]+>", "", ch.arabic_html)]
    assert len(ibrahim_chunks) == 1
    en_plain = re.sub(r"<[^>]+>", "", ibrahim_chunks[0].english_html)
    assert "Ibrahim" in en_plain

    for idx in range(len(chunks) - 1):
        end_cur = round(chunks[idx].start + chunks[idx].duration, 2)
        assert end_cur <= chunks[idx + 1].start
    assert round(chunks[-1].start + chunks[-1].duration, 2) == pytest.approx(21.6, abs=0.01)


def test_split_horizon_word_sync_timings_from_speech_bounds() -> None:
    chunks = chunk_bilingual_captions(
        "اللهم أرني الحق حقا. وأصلح لي ذريتي.",
        "O Allah show me truth as truth. And make righteous my offspring.",
        total_duration=20.0,
        speech_bounds=[(0.0, 7.5), (10.5, 18.0)],
        voiceover_start=0.3,
    )
    assert len(chunks) == 2
    assert len(chunks[0].word_timings) == 4
    assert len(chunks[1].word_timings) == 3
    # Second chunk starts after the pause (~10.8s shifted), not evenly at 10.0s.
    assert chunks[1].word_timings[0].start >= 10.0
    for ch in chunks:
        for wt in ch.word_timings:
            assert wt.start < wt.end
            assert wt.start >= ch.start
            assert wt.end <= round(ch.start + ch.duration, 2)


def test_split_horizon_explicit_word_timestamps_sync() -> None:
    explicit = [
        ("اللهم", 0.5, 1.2),
        ("أرني", 1.3, 2.0),
        ("الحق", 2.1, 3.0),
        ("حقا", 3.1, 4.0),
    ]
    chunks = chunk_bilingual_captions(
        "اللهم أرني الحق حقا",
        "O Allah show me truth as truth",
        total_duration=10.0,
        word_timestamps=explicit,
        voiceover_start=0.3,
    )
    assert len(chunks) == 1
    assert [wt.start for wt in chunks[0].word_timings] == [0.8, 1.6, 2.4, 3.4]
    assert [wt.end for wt in chunks[0].word_timings] == [1.5, 2.3, 3.3, 4.3]


@pytest.mark.skipif(
    not is_hyperframes_available(),
    reason="HyperFrames CLI requires Node.js >= 22.19",
)
def test_live_hyperframes_check_json(tmp_path: Path) -> None:
    post = _make_post("quran")
    wav_path = _write_dummy_wav(tmp_path / "vo.wav", duration_sec=4.0)
    project_dir = tmp_path / "live_check_proj"
    build_reel_project(post=post, project_dir=project_dir, voiceover_path=wav_path)
    payload = run_hyperframes_check(project_dir)
    assert isinstance(payload, dict)


@pytest.mark.skipif(
    not is_hyperframes_available(),
    reason="HyperFrames CLI requires Node.js >= 22.19",
)
def test_live_hyperframes_check_split_horizon_json(tmp_path: Path) -> None:
    post = _make_post("rabbana_dua")
    wav_path = _write_dummy_wav(tmp_path / "vo.wav", duration_sec=10.0)
    bgm_path = _write_dummy_wav(tmp_path / "pad.wav", duration_sec=12.0)
    project_dir = tmp_path / "live_check_sh_proj"
    build_reel_project(
        post=post,
        project_dir=project_dir,
        voiceover_path=wav_path,
        bgm_path=bgm_path,
        style="split_horizon",
        min_duration=0.0,
        max_duration=60.0,
    )
    payload = run_hyperframes_check(project_dir)
    assert payload.get("ok") is True
    assert payload["lint"]["errorCount"] == 0
    assert payload["layout"]["errorCount"] == 0
    assert payload["contrast"]["errorCount"] == 0


def test_split_horizon_duration_between_40_and_60_seconds(tmp_path: Path) -> None:
    post = _make_post("rabbana_dua")

    # 47s voiceover fits inside [40, 60]s and starts immediately at 0.30s.
    vo_47 = _write_dummy_wav(tmp_path / "vo_47.wav", duration_sec=47.0)
    proj_47 = tmp_path / "proj_47"
    spec_47 = build_reel_project(post=post, project_dir=proj_47, voiceover_path=vo_47, style="split_horizon")
    assert 40.0 <= spec_47.total_duration <= 60.0
    assert spec_47.total_duration == pytest.approx(47.8, abs=0.05)
    html_47 = (proj_47 / "index.html").read_text(encoding="utf-8")
    vo_match = re.search(r'<audio id="voiceover"[^>]*data-start="([^"]+)"', html_47)
    assert vo_match is not None
    assert float(vo_match.group(1)) == pytest.approx(0.3, abs=0.01)

    # 20s voiceover clamps up to min_duration=40.0.
    vo_20 = _write_dummy_wav(tmp_path / "vo_20.wav", duration_sec=20.0)
    spec_20 = build_reel_project(post=post, project_dir=tmp_path / "proj_20", voiceover_path=vo_20, style="split_horizon")
    assert spec_20.total_duration == 40.0

    # 75s voiceover clamps down to max_duration=60.0.
    vo_75 = _write_dummy_wav(tmp_path / "vo_75.wav", duration_sec=75.0)
    spec_75 = build_reel_project(post=post, project_dir=tmp_path / "proj_75", voiceover_path=vo_75, style="split_horizon")
    assert spec_75.total_duration == 60.0


def test_split_horizon_walk_vs_sprint_pace(tmp_path: Path) -> None:
    assert resolve_split_horizon_pace("auto", topic_tag="patience_reflection") == "walk"
    assert resolve_split_horizon_pace("auto", topic_tag="hijrah_urgency_trial") == "sprint"

    post_sprint = PostContent(
        id="seerah:sprint",
        content_type="seerah",
        arabic_text="فَفِرُّوا إِلَى اللَّهِ إِنِّي لَكُم مِّنْهُ نَذِيرٌ مُّبِينٌ",
        english_text="So flee to Allah and strive in trials with urgency.",
        reference_ar="سورة الذاريات",
        reference_en="ADH-DHARIYAT 51:50",
        topic_tag="striving_trials",
    )
    proj_sprint = tmp_path / "proj_sprint"
    build_reel_project(post=post_sprint, project_dir=proj_sprint, style="split_horizon", min_duration=0.0)
    sprint_html = (proj_sprint / "index.html").read_text(encoding="utf-8")
    assert 'data-pace="sprint"' in sprint_html
    assert 'id="sh-b2-streak-0"' in sprint_html
    assert "rotation: 14" in sprint_html

    proj_walk = tmp_path / "proj_walk"
    build_reel_project(post=post_sprint, project_dir=proj_walk, style="split_horizon", min_duration=0.0, pace="walk")
    walk_html = (proj_walk / "index.html").read_text(encoding="utf-8")
    assert 'data-pace="walk"' in walk_html
    assert 'id="sh-b2-streak-0"' not in walk_html


@pytest.mark.parametrize(
    ("content_type", "expected_outro"),
    [
        ("quran", "صدق الله العظيم"),
        ("hadith", "صلّوا على النبي ﷺ"),
    ],
)
def test_split_horizon_next_level_motion_and_quran_hadith_branding(
    tmp_path: Path,
    content_type: ContentType,
    expected_outro: str,
) -> None:
    post = _make_post(content_type)
    vo = _write_dummy_wav(tmp_path / f"{content_type}_vo.wav", duration_sec=12.0)
    proj = tmp_path / f"proj_{content_type}_next"
    build_reel_project(
        post=post,
        project_dir=proj,
        voiceover_path=vo,
        style="split_horizon",
        min_duration=0.0,
        max_duration=60.0,
    )
    html_text = (proj / "index.html").read_text(encoding="utf-8")

    # Procedural Canvas 2D atmosphere + audio-reactive horizon glow & reflection
    assert 'id="sh-atmo-canvas"' in html_text
    assert "const AUDIO_ENV =" in html_text
    assert 'id="sh-horizon-glow"' in html_text
    assert 'id="sh-ground-reflection"' in html_text
    # Seamless continuous panoramic camera pans with multi-layer parallax & subtle optical accents
    assert 'id="sh-panorama-cam"' in html_text
    assert 'id="sh-roots-world"' in html_text
    assert 'id="sh-trans-leak-gold"' in html_text
    assert 'id="sh-trans-leak-cyan"' in html_text
    assert 'tl.fromTo("#sh-panorama-cam"' in html_text
    assert 'tl.fromTo("#sh-roots-world"' in html_text
    assert 'tl.fromTo("#sh-hills-back"' in html_text
    assert 'tl.fromTo("#sh-hills-front"' in html_text
    # New lifeful scene IDs across Beats 1-6
    assert 'id="sh-b1-breath"' in html_text
    assert 'id="sh-b4-halo-counter"' in html_text
    assert 'id="sh-b5-canopy-core"' in html_text
    assert 'id="sh-b6-ray-0"' in html_text
    # Top rounded pill title removed; reference citation and tailored closing phrase preserved
    assert 'id="sh-top-badge"' not in html_text
    assert 'id="sh-ref-badge"' in html_text
    assert "AL-AHQAF 46:15" in html_text
    assert expected_outro in html_text


def test_split_horizon_redesigned_scenes_gestures_and_sfx(tmp_path: Path) -> None:
    post = _make_post("rabbana_dua").model_copy(
        update={
            "arabic_text": "الْحَمْدُ لِلَّهِ كَثِيرًا وَدَائِمًا.",
            "english_text": "All praise belongs to Allah abundantly.",
        }
    )
    vo = _write_dummy_wav(tmp_path / "vo_full.wav", duration_sec=44.0)
    proj = tmp_path / "proj_redesigned"
    spec = build_reel_project(
        post=post,
        project_dir=proj,
        voiceover_path=vo,
        style="split_horizon",
        min_duration=40.0,
        max_duration=60.0,
    )
    assert 40.0 <= spec.total_duration <= 60.0
    html_text = (proj / "index.html").read_text(encoding="utf-8")

    # Articulated character rig details (cloak, robe-hem, shoulder-rim, dual hands, handheld lantern)
    for beat_idx in range(1, 7):
        assert f'id="sh-b{beat_idx}-cloak"' in html_text
        assert f'id="sh-b{beat_idx}-shoulder-rim"' in html_text
        assert f'id="sh-b{beat_idx}-hand-r"' in html_text
        assert f'id="sh-b{beat_idx}-hand-l"' in html_text
    assert 'id="sh-b2-lantern-wrap"' in html_text

    # Enclosed rich architectural, environmental, botanical, and dawn scene details
    for marker in (
        'id="sh-b1-arch-frame"',
        'id="sh-b1-lantern-l"',
        'id="sh-b2-sanctuary"',
        'id="sh-b2-reed-0"',
        'id="sh-b3-rocks"',
        'id="sh-b3-coal-cracks"',
        'id="sh-b3-smoke-0"',
        'id="sh-b4-lattice"',
        'id="sh-b4-water-0"',
        'id="sh-b5-foliage-0"',
        'id="sh-b5-tree-wood"',
        'id="sh-b5-root-sub2-0"',
        'id="sh-b6-bird-0"',
        'id="sh-b6-cloud-0"',
        'id="sh-b6-ground-lantern"',
        'id="sh-trans-mist"',
        'id="sh-trans-ember"',
        'id="sh-horizon-burst"',
        'id="sh-ground-divider"',
    ):
        assert marker in html_text, f"Missing redesigned scene marker: {marker}"

    # Procedural halal SFX library copied & wired into audio tracks
    sfx_dir = proj / "assets" / "audio" / "sfx"
    for wav_name in (
        "whoosh_mist.wav",
        "ember_swell.wav",
        "sakinah_shimmer.wav",
        "organic_rise.wav",
        "fajr_bloom.wav",
        "footstep_sand.wav",
        "hearth_ambient.wav",
        "canopy_breeze.wav",
    ):
        wav_path = sfx_dir / wav_name
        assert wav_path.is_file() and wav_path.stat().st_size > 1024

    for sfx_id in ("sfx-open-light", "sfx-trans-12", "sfx-trans-56", "sfx-step-1-0", "sfx-b3-hearth", "sfx-breeze-4"):
        assert f'id="{sfx_id}"' in html_text

    # Thmanyah Sans calligraphic display font & Kashida elongation assertions
    assert "font-family: 'Thmanyah Sans'" in html_text
    assert "thmanyah-sans-700.woff2" in html_text
    assert (proj / "assets" / "fonts" / "thmanyah-sans-700.woff2").is_file()
    assert "\u0640" in html_text
    assert "font-family: 'Aldhabi'" not in html_text


def test_andalusi_kashida_elongation_rules() -> None:
    # Sacred words, short particles, and ﷺ remain untouched
    assert elongate_andalusi_word("الله") == "الله"
    assert elongate_andalusi_word("اللهم") == "اللهم"
    assert elongate_andalusi_word("في") == "في"
    assert elongate_andalusi_word("ﷺ") == "ﷺ"
    # Never breaks lam-alef ligature
    assert "ل\u0640ا" not in elongate_andalusi_word("سلام")
    # Long words gain tasteful Kashida while preserving tashkeel on host letters
    elongated = elongate_andalusi_word("الشَّرِيفَتَانِ")
    assert "\u0640" in elongated
    assert elongated.replace("\u0640", "") == "الشَّرِيفَتَانِ"


def test_instant_workflow_defaults_match_config_yaml() -> None:
    import inspect
    import yaml
    from src.models import ContentConfig
    from src.reel_generator import generate_hyperframes_reel

    cfg = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))["content"]
    defaults = ContentConfig()
    assert defaults.reel_fps == cfg["reel_fps"] == 30
    assert defaults.reel_run_check is cfg["reel_run_check"] is False
    assert defaults.reel_quality == cfg["reel_quality"] == "high"
    assert inspect.signature(generate_hyperframes_reel).parameters["run_check"].default is False


def test_has_hardware_gpu_and_worker_resolution(monkeypatch: pytest.MonkeyPatch) -> None:
    from src.reel_generator import _has_hardware_gpu, _resolve_render_workers

    # Non-Linux hosts keep desktop GPU defaults
    monkeypatch.setattr("src.reel_generator.sys.platform", "win32")
    monkeypatch.delenv("HYPERFRAMES_WORKERS", raising=False)
    assert _has_hardware_gpu() is True
    assert _resolve_render_workers() is None

    # CPU-only Linux without /dev/dri or nvidia-smi enables software worker sizing
    monkeypatch.setattr("src.reel_generator.sys.platform", "linux")
    monkeypatch.setattr("src.reel_generator.Path.is_dir", lambda self: False)
    monkeypatch.setattr("src.reel_generator.Path.exists", lambda self: False)
    monkeypatch.setattr("src.reel_generator.shutil.which", lambda _name: None)
    assert _has_hardware_gpu() is False

    monkeypatch.setattr("src.reel_generator._read_total_ram_gib", lambda: 15.0)
    monkeypatch.setattr("src.reel_generator.os.cpu_count", lambda: 4)
    assert _resolve_render_workers() == 4

    monkeypatch.setattr("src.reel_generator._read_total_ram_gib", lambda: 4.0)
    assert _resolve_render_workers() == 1

    monkeypatch.setenv("HYPERFRAMES_WORKERS", "3")
    assert _resolve_render_workers() == 3


def test_render_hyperframes_reel_flags_for_cpu_vs_gpu(tmp_path: Path) -> None:
    from src.reel_generator import render_hyperframes_reel

    proj = tmp_path / "proj"
    proj.mkdir()
    out_mp4 = tmp_path / "out.mp4"
    calls: list[tuple[list[str], int | None]] = []

    def fake_run(cmd, **kwargs):
        calls.append((list(cmd), kwargs.get("timeout")))
        Path(cmd[cmd.index("--output") + 1]).write_bytes(b"\x00\x00\x00\x18ftypmp42")
        return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

    with (
        patch("src.reel_generator.get_hyperframes_status", return_value=(True, "ok")),
        patch("src.reel_generator._resolve_hyperframes_cmd", return_value=["hyperframes"]),
        patch("src.reel_generator._has_hardware_gpu", return_value=False),
        patch("src.reel_generator._resolve_render_workers", return_value=4),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
    ):
        render_hyperframes_reel(proj, output_path=out_mp4, quality="standard")

    with (
        patch("src.reel_generator.get_hyperframes_status", return_value=(True, "ok")),
        patch("src.reel_generator._resolve_hyperframes_cmd", return_value=["hyperframes"]),
        patch("src.reel_generator._has_hardware_gpu", return_value=True),
        patch("src.reel_generator._resolve_render_workers", return_value=None),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
    ):
        render_hyperframes_reel(proj, output_path=out_mp4, quality="standard")

    assert calls[0] == (
        [
            "hyperframes",
            "render",
            "--quality",
            "standard",
            "--no-browser-gpu",
            "--workers",
            "4",
            "--output",
            str(out_mp4.resolve()),
        ],
        900,
    )
    assert calls[1] == (
        [
            "hyperframes",
            "render",
            "--quality",
            "standard",
            "--output",
            str(out_mp4.resolve()),
        ],
        900,
    )


def test_snapshot_hyperframes_reel_invokes_cli_and_returns_pngs(tmp_path: Path) -> None:
    from src.reel_generator import snapshot_hyperframes_reel

    proj = tmp_path / "proj"
    proj.mkdir()
    out_dir = tmp_path / "snaps"
    seen_cmds: list[list[str]] = []

    def fake_run(cmd, **_kwargs):
        seen_cmds.append(list(cmd))
        (out_dir / "frame-00-at-0.8s.png").write_bytes(b"png0")
        (out_dir / "frame-01-at-4s.png").write_bytes(b"png1")
        return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

    with (
        patch("src.reel_generator.get_hyperframes_status", return_value=(True, "ok")),
        patch("src.reel_generator._resolve_hyperframes_cmd", return_value=["npx", "--no-install", "hyperframes"]),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
    ):
        snaps = snapshot_hyperframes_reel(proj, out_dir, times=(0.8, 4.0))

    assert seen_cmds == [["npx", "--no-install", "hyperframes", "snapshot", "--at", "0.8,4", "--output", str(out_dir.resolve())]]
    assert [p.name for p in snaps] == ["frame-00-at-0.8s.png", "frame-01-at-4s.png"]


def test_snapshot_hyperframes_reel_empty_times_raises(tmp_path: Path) -> None:
    from src.reel_generator import snapshot_hyperframes_reel

    with (
        patch("src.reel_generator.get_hyperframes_status", return_value=(True, "ok")),
        pytest.raises(ValueError, match="at least one timestamp"),
    ):
        snapshot_hyperframes_reel(tmp_path, tmp_path / "snaps", times=())


def test_has_cached_headless_shell(tmp_path: Path) -> None:
    from src.reel_generator import _has_cached_headless_shell

    missing = tmp_path / "missing"
    assert _has_cached_headless_shell(missing) is False

    empty = tmp_path / "empty"
    empty.mkdir()
    assert _has_cached_headless_shell(empty) is False

    shell_bin = empty / "linux-158" / "chrome-headless-shell-linux64" / "chrome-headless-shell"
    shell_bin.parent.mkdir(parents=True)
    shell_bin.write_bytes(b"fake")
    assert _has_cached_headless_shell(empty) is True


def test_build_hyperframes_env_browser_resolution(monkeypatch: pytest.MonkeyPatch) -> None:
    from src.reel_generator import _build_hyperframes_env

    # 1. Explicit HYPERFRAMES_BROWSER_PATH is preserved
    monkeypatch.setenv("HYPERFRAMES_BROWSER_PATH", "/custom/chrome")
    monkeypatch.setattr("src.reel_generator._has_cached_headless_shell", lambda: False)
    monkeypatch.setattr("src.reel_generator._resolve_system_browser_path", lambda: "/usr/bin/google-chrome")
    assert _build_hyperframes_env()["HYPERFRAMES_BROWSER_PATH"] == "/custom/chrome"

    # 2. Cached chrome-headless-shell leaves env var unset
    monkeypatch.delenv("HYPERFRAMES_BROWSER_PATH", raising=False)
    monkeypatch.setattr("src.reel_generator._has_cached_headless_shell", lambda: True)
    assert "HYPERFRAMES_BROWSER_PATH" not in _build_hyperframes_env()

    # 3. Missing cache auto-selects system Chrome
    monkeypatch.setattr("src.reel_generator._has_cached_headless_shell", lambda: False)
    assert _build_hyperframes_env()["HYPERFRAMES_BROWSER_PATH"] == "/usr/bin/google-chrome"

    # 4. Missing cache and no system Chrome leaves env var unset
    monkeypatch.setattr("src.reel_generator._resolve_system_browser_path", lambda: None)
    assert "HYPERFRAMES_BROWSER_PATH" not in _build_hyperframes_env()


def test_render_hyperframes_reel_retries_with_system_chrome_on_stale_cache(tmp_path: Path) -> None:
    from src.reel_generator import render_hyperframes_reel

    proj = tmp_path / "proj"
    proj.mkdir()
    out_mp4 = tmp_path / "out.mp4"
    seen_envs: list[str | None] = []

    def fake_run(cmd, **kwargs):
        env = kwargs.get("env") or {}
        seen_envs.append(env.get("HYPERFRAMES_BROWSER_PATH"))
        if len(seen_envs) == 1:
            return subprocess.CompletedProcess(
                cmd,
                1,
                stdout="",
                stderr="export HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome",
            )
        Path(cmd[cmd.index("--output") + 1]).write_bytes(b"\x00\x00\x00\x18ftypmp42")
        return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

    with (
        patch("src.reel_generator.get_hyperframes_status", return_value=(True, "ok")),
        patch("src.reel_generator._resolve_hyperframes_cmd", return_value=["hyperframes"]),
        patch("src.reel_generator._build_hyperframes_env", return_value={}),
        patch("src.reel_generator._resolve_system_browser_path", return_value="/usr/bin/google-chrome"),
        patch("src.reel_generator.subprocess.run", side_effect=fake_run),
    ):
        result = render_hyperframes_reel(proj, output_path=out_mp4, quality="standard")

    assert result == out_mp4.resolve()
    assert seen_envs == [None, "/usr/bin/google-chrome"]


@pytest.mark.parametrize("style", ["split_horizon", "default"])
def test_build_reel_project_bundles_local_gsap(tmp_path: Path, style: str) -> None:
    post = _make_post("seerah")
    project_dir = tmp_path / f"gsap_{style}"
    build_reel_project(post=post, project_dir=project_dir, style=style, min_duration=6.0, max_duration=12.0)

    gsap_copy = project_dir / "assets" / "vendor" / "gsap.min.js"
    assert gsap_copy.is_file() and gsap_copy.stat().st_size > 10_000
    index_html = (project_dir / "index.html").read_text(encoding="utf-8")
    assert 'src="assets/vendor/gsap.min.js"' in index_html
    assert "cdn.jsdelivr.net" not in index_html
