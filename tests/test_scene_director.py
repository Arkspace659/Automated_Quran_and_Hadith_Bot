"""Unit tests for the zero-quota local 37-scene Content-Aware Scene Director."""

from __future__ import annotations

import json
import re
import subprocess
import wave
from pathlib import Path

from src.hyperframes_reel.builder import build_reel_project
from src.hyperframes_reel.characters import build_articulated_figure
from src.hyperframes_reel.director import ALL_SCENE_IDS, direct_reel_scenes
from src.hyperframes_reel.split_horizon import _build_6_beats_svg_and_tweens
from src.models import PostContent
from src.reel_generator import _resolve_hyperframes_cmd, is_hyperframes_available


def _write_wav(path: Path, duration_sec: float = 42.0) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(8000)
        wf.writeframes(b"\x00\x00" * int(duration_sec * 8000))
    return path


def test_director_mercy_paradise_skips_crucible_locally():
    plan = direct_reel_scenes(
        "اللهم إنك عفو تحب العفو فاعف عني وارزقني رحمتك وسكينتك",
        "O Allah, You are Pardoning and love pardon, so grant me Your mercy and tranquility.",
        content_type="dua",
        total_duration=44.0,
    )
    assert plan.theme_name == "mercy_paradise"
    assert len(plan.scene_ids) == 6
    assert "crucible" not in plan.scene_ids
    assert "sakinah_dome" in plan.scene_ids
    assert plan.pace == "walk"


def test_director_trials_patience_includes_crucible_and_sprint():
    plan = direct_reel_scenes(
        "إن مع العسر يسرا، فاصبر على البلاء والشدة وجاهد في سبيل الله",
        "Verily with hardship comes ease; be patient through trials and strive steadfastly.",
        content_type="hadith",
        total_duration=46.0,
    )
    assert plan.theme_name == "trials_patience"
    assert len(plan.scene_ids) == 6
    assert "crucible" in plan.scene_ids
    assert plan.pace == "sprint"


def test_director_covers_specific_quran_and_hadith_themes():
    # Jannah & flowing rivers
    jannah = direct_reel_scenes("جنات تجري من تحتها الأنهار والفردوس الأعلى", "Gardens beneath which rivers flow in Firdaus.", total_duration=32.0)
    assert jannah.theme_name == "jannah_rivers"
    assert "flowing_rivers" in jannah.scene_ids

    # Quran & seeking knowledge
    know = direct_reel_scenes("اقرأ كتاب الله وتدبر آيات القرآن والعلم والحكمة", "Recite the Quran and seek wisdom and knowledge.", total_duration=32.0)
    assert know.theme_name == "quran_knowledge"
    assert "mushaf_light" in know.scene_ids or "quiet_library" in know.scene_ids

    # Night worship & prayer
    worship = direct_reel_scenes("أقم الصلاة في قيام الليل والتهجد والسجود والتسبيح", "Stand in tahajjud night prayer and prostrate in sujood.", total_duration=45.0)
    assert worship.theme_name == "worship_night"
    assert "sujood_sanctuary" in worship.scene_ids

    # Parents & charity ethics
    ethics = direct_reel_scenes("بر الوالدين والصدقة والإحسان إلى الجار والأخ", "Kindness to parents, charity, and brotherhood.", total_duration=45.0)
    assert ethics.theme_name == "brotherhood_ethics"
    assert "shared_lantern" in ethics.scene_ids

    # Hereafter & scales of Al-Mizan
    hereafter = direct_reel_scenes("والعصر، الميزان والحساب والصراط والآخرة", "Consider the scales of Al-Mizan and the Hereafter.", total_duration=45.0)
    assert hereafter.theme_name == "dunya_hereafter"
    assert "scales_horizon" in hereafter.scene_ids

    # Seerah & Madinah/Kaaba
    seerah = direct_reel_scenes("هجرة النبي محمد ﷺ من مكة والكعبة إلى المدينة المنورة", "Prophet Muhammad's Hijrah from Makkah and Kaaba to Madinah.", total_duration=45.0)
    assert seerah.theme_name == "seerah_prophetic"
    assert "madinah_dome" in seerah.scene_ids

    # Prophetic stories (Musa AS, Yunus AS, Cave of Thawr, Al-Aqsa)
    yunus = direct_reel_scenes("ودعا ذو النون يونس في الظلمات وموسى والأقصى", "Prophet Yunus in the depths, Musa at the sea, and Al-Aqsa.", total_duration=45.0)
    assert yunus.theme_name == "prophetic_stories"
    assert any(sid in yunus.scene_ids for sid in ("whales_depth", "aqsa_dome"))

    # Hajj & Ramadan seasons
    hajj = direct_reel_scenes("شهر رمضان وهلال الصيام وليلة القدر والحج وعرفة والصفا والمروة", "Ramadan crescent, fasting, Hajj at Arafat, Safa, Marwa, and Eid.", total_duration=45.0)
    assert hajj.theme_name == "hajj_ramadan"
    assert "arafat_plain" in hajj.scene_ids

    # Quranic parables & metaphors
    parable = direct_reel_scenes("مثل نوره كمشكاة فيها مصباح وشجرة طيبة وسبع سنابل والبرزخ", "Parable of light as a niche, a good tree, seven ears, and Barzakh.", total_duration=45.0)
    assert parable.theme_name == "quran_parables"
    assert "good_tree_roots" in parable.scene_ids


def test_director_scales_scene_count_to_recitation_duration():
    ar = "اللهم اهدنا الصراط المستقيم وأنر قلوبنا بالقرآن"
    en = "Guide us to the straight path and illuminate our hearts with light."
    assert len(direct_reel_scenes(ar, en, content_type="quran", total_duration=10.0).scene_ids) == 2
    assert len(direct_reel_scenes(ar, en, content_type="quran", total_duration=16.0).scene_ids) == 3
    assert len(direct_reel_scenes(ar, en, content_type="quran", total_duration=26.0).scene_ids) == 4
    assert len(direct_reel_scenes(ar, en, content_type="quran", total_duration=36.0).scene_ids) == 5
    assert len(direct_reel_scenes(ar, en, content_type="quran", total_duration=48.0).scene_ids) == 6


def test_all_82_scenes_render_and_pass_hyperframes_lint(tmp_path: Path):
    assert len(ALL_SCENE_IDS) == 82
    # Render all 70 extended scenes (Beats 13-82) across SVG compositions and verify every beat ID
    new_70 = [sid for sid in ALL_SCENE_IDS if sid in ALL_SCENE_IDS[12:]]
    assert len(new_70) == 70
    base_plan = direct_reel_scenes("نص عام", "general", content_type="dua", total_duration=45.0)
    for start in range(0, 70, 5):
        batch = tuple(new_70[start : start + 5])
        custom_plan = type(base_plan)(
            theme_name=f"batch_{start}",
            scene_ids=batch,
            pace="walk",
            matched_keywords=(),
        )
        svg, _, tweens = _build_6_beats_svg_and_tweens(32.0, pace="walk", scene_plan=custom_plan)
        assert "repeat: -1" not in tweens
        for sid in batch:
            assert f'data-scene-id="{sid}"' in svg

    # Explicitly assert all 30 newest scenes (Beats 53-82) have unique root IDs and tweens
    newest_30 = ALL_SCENE_IDS[52:]
    assert len(newest_30) == 30
    for start in range(0, 30, 5):
        batch = tuple(newest_30[start : start + 5])
        custom_plan = type(base_plan)(
            theme_name=f"newest_{start}",
            scene_ids=batch,
            pace="walk",
            matched_keywords=(),
        )
        svg, _, tweens = _build_6_beats_svg_and_tweens(32.0, pace="walk", scene_plan=custom_plan)
        assert "repeat: -1" not in tweens
        for sid in batch:
            assert f'data-scene-id="{sid}"' in svg

    # Build a project matching dunya_hereafter (verifies upgraded scales_horizon pendulum & walking physics)
    scales_plan = direct_reel_scenes("الميزان والحساب والصراط والآخرة", "Scales of Al-Mizan and the Hereafter.", total_duration=36.0)
    assert "scales_horizon" in scales_plan.scene_ids
    scales_svg, _, scales_tw = _build_6_beats_svg_and_tweens(36.0, pace="walk", scene_plan=scales_plan)
    assert 'id="sh-b33-astrolabe"' in scales_svg
    assert 'id="sh-b33-pan-l"' in scales_svg and 'id="sh-b33-pan-r"' in scales_svg
    assert 'tl.to("#sh-b33-pan-l"' in scales_tw and 'tl.to("#sh-b33-pan-r"' in scales_tw
    assert "shin-l" in scales_tw and "lantern-wrap" in scales_tw

    # Build a complete project matching quran_parables (Beats 63-72) & verify lint
    parable_post = PostContent(
        id="quran:parables:1",
        content_type="quran",
        arabic_text="مَثَلُ نُورِهِ كَمِشْكَاةٍ فِيهَا مِصْبَاحٌ، وَشَجَرَةٍ طَيِّبَةٍ وَسَبْعِ سَنَابِلَ وَالْبَرْزَخِ.",
        english_text="Parable of His light as a niche, a good tree, seven ears of grain, and Barzakh.",
        reference_ar="سورة النور وإبراهيم",
        reference_en="QURAN PARABLES",
        topic_tag="quran_parables",
    )
    proj = tmp_path / "proj_parables"
    vo = _write_wav(tmp_path / "parables.wav", duration_sec=24.0)
    spec = build_reel_project(
        post=parable_post,
        project_dir=proj,
        voiceover_path=vo,
        style="split_horizon",
        min_duration=6.0,
        max_duration=60.0,
    )
    assert 24.0 <= spec.total_duration <= 25.5
    html_text = (proj / "index.html").read_text(encoding="utf-8")
    assert 'data-scene-theme="quran_parables"' in html_text
    assert "font-family: 'Thmanyah Sans'" in html_text
    assert (proj / "assets" / "fonts" / "thmanyah-sans-700.woff2").is_file()

    if is_hyperframes_available():
        cmd = _resolve_hyperframes_cmd()
        assert cmd is not None
        res = subprocess.run(
            [*cmd, "lint", "--json"],
            cwd=str(proj),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert res.returncode == 0, res.stdout + res.stderr
        assert json.loads(res.stdout)["errorCount"] == 0


def test_all_82_scenes_clean_pivots_and_no_missing_ids(tmp_path: Path):
    shell_post = PostContent(
        id="audit:shell:1",
        content_type="dua",
        arabic_text="رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً",
        english_text="Our Lord, grant us good in this world",
        reference_ar="البقرة",
        reference_en="QURAN 2:201",
        topic_tag="dua",
    )
    shell_proj = tmp_path / "proj_shell_audit"
    shell_vo = _write_wav(tmp_path / "shell_audit.wav", duration_sec=12.0)
    build_reel_project(
        post=shell_post,
        project_dir=shell_proj,
        voiceover_path=shell_vo,
        style="split_horizon",
        min_duration=6.0,
        max_duration=60.0,
    )
    shell_html = (shell_proj / "index.html").read_text(encoding="utf-8")
    shell_ids = set(re.findall(r'id="(sh-[^"]+)"', shell_html))

    base_plan = direct_reel_scenes("نص عام", "general", content_type="dua", total_duration=45.0)
    missing: list[str] = []
    conflicts: list[str] = []
    bad_px: list[tuple[str, str]] = []

    scales_tw = ""
    hourglass_svg = ""

    for start in range(0, len(ALL_SCENE_IDS), 6):
        batch = tuple(ALL_SCENE_IDS[start : start + 6])
        custom_plan = type(base_plan)(
            theme_name=f"pivot_audit_{start}",
            scene_ids=batch,
            pace="walk",
            matched_keywords=(),
        )
        svg, roots, tweens = _build_6_beats_svg_and_tweens(36.0, pace="walk", scene_plan=custom_plan)
        assert "repeat: -1" not in tweens
        if "scales_horizon" in batch:
            scales_tw = tweens
        if "hourglass_dunya" in batch:
            hourglass_svg = svg

        combined = svg + "\n" + roots
        ids_in_scene = set(re.findall(r'id="(sh-[^"]+)"', combined)) | shell_ids
        for gid in sorted(set(re.findall(r'"#(sh-[a-zA-Z0-9_-]+)"', tweens))):
            if gid not in ids_in_scene:
                missing.append(gid)

        for match in re.finditer(r'tl\.(?:fromTo|to)\(\s*"#(sh-[^"]+)"\s*,\s*([^\n]+)', tweens):
            tid, block = match.group(1), match.group(2)
            if re.search(r"\b(x|y|rotation|scale|scaleX|scaleY|skewX|skewY)\s*:", block):
                tag_m = re.search(rf'<[^>]*id="{re.escape(tid)}"[^>]*>', combined)
                if tag_m and "transform=" in tag_m.group(0):
                    conflicts.append(tid)
            for to_m in re.finditer(r'transformOrigin:\s*"([^"]*px[^"]*)"', block):
                bad_px.append((tid, to_m.group(1)))

    assert not missing, f"Missing GSAP target IDs: {missing}"
    assert not conflicts, f"Inline transform= conflicts with GSAP on: {sorted(set(conflicts))}"
    assert not bad_px, f"Raw px transformOrigin found: {bad_px}"

    assert 'shLocalOrigin("#sh-b33-beam", 0, 0)' in scales_tw
    assert 'shLocalOrigin("#sh-b33-pan-l", 0, 0)' in scales_tw
    assert 'shLocalOrigin("#sh-b33-pan-r", 0, 0)' in scales_tw
    assert 'id="sh-b79-top-clip"' in hourglass_svg
    assert 'id="sh-b79-bot-clip"' in hourglass_svg

    # Ground-contact & full-length thobe silhouette check for pose="walking" (matches standing rig)
    walk_svg = build_articulated_figure("walk_chk", 300, 1064, pose="walking", carry_lantern=True)
    assert '<ellipse id="walk_chk-shadow" cx="0" cy="2"' in walk_svg
    assert 'id="walk_chk-pelvis"' in walk_svg and 'translate(0, -70)' not in walk_svg
    assert 'id="walk_chk-robe-skirt"' in walk_svg and 'd="M-24 0 ' in walk_svg
    assert 'id="walk_chk-robe-hem"' in walk_svg
    assert '<g opacity="0">' in walk_svg and 'id="walk_chk-thigh-l"' in walk_svg
    assert '<g transform="translate(-12, -116)">' in walk_svg and 'id="walk_chk-cloak"' in walk_svg
    assert '<g transform="translate(1, -134)">' in walk_svg and 'id="walk_chk-lantern-wrap"' in walk_svg


def test_director_uthmani_normalization():
    parents = direct_reel_scenes(
        "وَبِٱلْوَٰلِدَيْنِ إِحْسَٰنًا",
        "",
        content_type="quran",
        total_duration=36.0,
    )
    assert parents.theme_name == "brotherhood_ethics"
    assert "parents_shelter" in parents.scene_ids

    quran = direct_reel_scenes(
        "بِٱلْقُرْءَانِ",
        "",
        content_type="quran",
        total_duration=36.0,
    )
    assert quran.theme_name == "quran_knowledge"
    assert "mushaf_light" in quran.scene_ids


def test_director_arabic_morphological_boundary_safety():
    takbir = direct_reel_scenes("الله أكبر", "", content_type="adhkar", total_duration=30.0)
    assert takbir.theme_name != "brotherhood_ethics"
    assert "بر" not in takbir.matched_keywords

    bi_rahmatika = direct_reel_scenes("برحمتك", "", content_type="dua", total_duration=30.0)
    assert bi_rahmatika.theme_name != "brotherhood_ethics"
    assert "بر" not in bi_rahmatika.matched_keywords

    for tricky_ar in ("أخزيته", "أخرى"):
        plan = direct_reel_scenes(tricky_ar, "", content_type="dua", total_duration=30.0)
        assert plan.theme_name != "brotherhood_ethics"
        assert "أخ" not in plan.matched_keywords
        assert "اخ" not in plan.matched_keywords

    as_sami = direct_reel_scenes("السميع العليم", "", content_type="adhkar", total_duration=30.0)
    assert as_sami.theme_name != "quran_knowledge"


def test_director_english_word_boundary_and_honorific_safety():
    for non_pen_word in ("open", "spent", "repent"):
        plan = direct_reel_scenes(
            "",
            f"Do not {non_pen_word} carelessly in this reminder.",
            content_type="hadith",
            total_duration=30.0,
        )
        assert "pen" not in plan.matched_keywords
        assert plan.theme_name != "quran_knowledge"

    honorific_only = direct_reel_scenes(
        "",
        "He sat and spoke peace be upon him with his companions.",
        content_type="hadith",
        total_duration=30.0,
    )
    assert honorific_only.theme_name != "mercy_paradise"
    assert "peace" not in honorific_only.matched_keywords


def test_director_refuge_clause_dampening():
    jannah_refuge = direct_reel_scenes(
        "اللهم إني أسألك الجنة وأعوذ بك من النار",
        "O Allah, I ask You for Paradise and seek refuge in You from the Fire.",
        content_type="dua",
        total_duration=36.0,
    )
    assert jannah_refuge.theme_name != "trials_patience"
    assert jannah_refuge.pace != "sprint"
    assert "نار" not in jannah_refuge.matched_keywords
    assert "fire" not in jannah_refuge.matched_keywords

    rabbana_refuge = direct_reel_scenes(
        "ربنا إننا آمنا فاغفر لنا ذنوبنا وقنا عذاب النار",
        "Our Lord, indeed we have believed, so forgive us our sins and protect us from the punishment of the Fire.",
        content_type="dua",
        total_duration=36.0,
    )
    assert rabbana_refuge.theme_name != "trials_patience"
    assert rabbana_refuge.pace != "sprint"
    assert "نار" not in rabbana_refuge.matched_keywords
    assert "عذاب" not in rabbana_refuge.matched_keywords


def test_director_scene_level_affinity_promotion():
    cases = [
        ("يونس", "whales_depth"),
        ("سورة الكهف", "mountain_cave"),
        ("الوالدين", "parents_shelter"),
        ("عرفة", "arafat_plain"),
        ("ليلة القدر", "laylatul_qadr"),
    ]
    for ar_text, expected_scene in cases:
        plan = direct_reel_scenes(ar_text, "", content_type="quran", total_duration=40.0)
        assert expected_scene in plan.scene_ids, (
            f"Expected {expected_scene!r} for {ar_text!r}, got theme={plan.theme_name!r}, "
            f"scenes={plan.scene_ids!r}, hits={plan.matched_keywords!r}"
        )


def test_all_82_scenes_reachable_in_theme_arcs():
    from src.hyperframes_reel.director import SCENE_SPECS, _THEME_ARCS

    assert len(SCENE_SPECS) == 82
    reachable = {
        sid
        for arcs in _THEME_ARCS.values()
        for arc in arcs
        for sid in arc
    }
    orphaned = sorted(set(SCENE_SPECS.keys()) - reachable)
    unknown = sorted(reachable - set(SCENE_SPECS.keys()))
    assert not orphaned, f"Orphaned scenes not reachable in _THEME_ARCS: {orphaned}"
    assert not unknown, f"Unknown scene IDs in _THEME_ARCS: {unknown}"


def test_director_audit_precision_regressions():
    # 'كفروا' ("disbelieved") must not trigger sprint via 'ك' proclitic + 'فروا'
    disbelieved = direct_reel_scenes(
        "ربنا لا تجعلنا فتنة للذين كفروا",
        "Our Lord, make us not an object of trial for those who disbelieved.",
        content_type="dua",
        total_duration=30.0,
    )
    assert disbelieved.pace != "sprint"

    # Negated English 'do not hasten' must not trigger sprint
    not_hasten = direct_reel_scenes(
        "",
        "Do not hasten in judging others before hearing the truth.",
        content_type="hadith",
        total_duration=30.0,
    )
    assert not_hasten.pace != "sprint"

    # Superlative 'أحسن' ("best") must not be rewritten to 'إحسان'
    best_deed = direct_reel_scenes(
        "أيكم أحسن عملا",
        "Which of you is best in deed.",
        content_type="quran",
        total_duration=30.0,
    )
    assert best_deed.theme_name != "brotherhood_ethics"
    assert "احسان" not in best_deed.matched_keywords

    # 'من صلى الفجر في جماعة' stays worship_night (not outscored by doubled الفجر/فجر)
    fajr_prayer = direct_reel_scenes(
        "من صلى الفجر في جماعة",
        "Whoever prays Fajr in congregation.",
        content_type="hadith",
        total_duration=30.0,
    )
    assert fajr_prayer.theme_name == "worship_night"

    # Honorific stripping must remove full pronoun suffixes without stray trailing letters
    from src.hyperframes_reel.director import _prepare_arabic_forms

    stripped_f, _, _ = _prepare_arabic_forms("رضي الله عنها")
    stripped_p, _, _ = _prepare_arabic_forms("رضي الله عنهم")
    assert stripped_f == ""
    assert stripped_p == ""

    # 'ذَكَرٍ' ("male") must not route to worship_night as dhikr
    gender_ayah = direct_reel_scenes(
        "إنا خلقناكم من ذكر وأنثى",
        "Indeed, We created you from male and female.",
        content_type="quran",
        total_duration=30.0,
    )
    assert gender_ayah.theme_name != "worship_night"

    # Bare 'نعم' must not promote crescent_oasis
    wakil = direct_reel_scenes(
        "حسبنا الله ونعم الوكيل",
        "Sufficient for us is Allah, and He is the best Disposer of affairs.",
        content_type="dua",
        total_duration=36.0,
    )
    assert "crescent_oasis" not in wakil.scene_ids

    # 'eid' topic_tag boosts hajj_ramadan rather than falling back
    eid = direct_reel_scenes("تقبل الله منا ومنكم", "May Allah accept from us and you.", content_type="dua", topic_tag="eid", total_duration=30.0)
    assert eid.theme_name == "hajj_ramadan"

    # 'اليوم الآخر' / 'last day' routes to dunya_hereafter
    last_day = direct_reel_scenes(
        "من كان يؤمن بالله واليوم الآخر",
        "Whoever believes in Allah and the Last Day.",
        content_type="hadith",
        total_duration=30.0,
    )
    assert last_day.theme_name == "dunya_hereafter"
