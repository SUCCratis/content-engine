"""Milestone 3A unit & regression tests: provenance, FRED CSV, model tiering, 503 fallback, manual handoff, TTS cache."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from engine.audio.base import AudioProvider, SynthesizedBeat
from engine.audio.cue_aligner import align_beat_cues
from engine.audio.sfx_gen import ensure_ambient_music_bed
from engine.audio.timeline import synthesize_beat_cached
from engine.config import EngineSettings
from engine.episode import init_episode, run_episode_stages
from engine.llm.gemini_provider import GeminiProvider, build_gemini_config
from engine.packaging.render_bridge import stage_episode_assets
from engine.models import (
    Beat,
    ChannelAudio,
    ChapterOutline,
    CitedSource,
    CueSpec,
    FactGraph,
    FactItem,
    ShotType,
    Storyboard,
    ThumbnailConcept,
    ThumbnailSpec,
    VisualComponentType,
    WordTiming,
)
from engine.narrative import (
    HardLintError,
    find_ungrounded_thumbnail_numbers,
    lint_storyboard_hard,
    parse_script_md_strict,
    sanitize_spoken_numbers,
    strip_script_wrappers,
    validate_provenance,
    validate_thumbnail_concepts,
    validate_visual_directions,
    write_asset_briefs_md,
    write_script_md,
    write_task_sheet_md,
)
from engine.research.macro_fetchers import parse_fred_csv
from engine.research.verifier import (
    compute_nice_ticks,
    format_display,
    format_spoken,
    rebase_to_100,
    sanitize_unit,
)
from engine.research.web_grounding import resolve_grounding_redirect
from engine.router import load_channels


def test_fred_csv_parsing_missing_values_cagr_and_rebasing() -> None:
    sample_csv = (
        "observation_date,CUSR0000SETD\n"
        "2019-01-01,300.0\n"
        "2019-06-01,.\n"
        "2019-12-01,300.0\n"
        "2020-01-01,315.0\n"
        "2021-01-01,345.0\n"
        "2022-01-01,390.0\n"
        "2023-01-01,450.0\n"
    )
    parsed = parse_fred_csv(sample_csv, "CUSR0000SETD", start_year=2019, end_year=2023)
    assert parsed.labels == ["2019", "2020", "2021", "2022", "2023"]
    assert parsed.values[0] == 300.0
    assert parsed.values[-1] == 450.0
    assert parsed.total_pct_change == 50.0
    assert parsed.cagr_pct == pytest.approx(10.67, abs=0.05)
    assert parsed.source_url == "https://fred.stlouisfed.org/series/CUSR0000SETD"

    rebased = rebase_to_100(parsed.values)
    assert rebased[0] == 100.0
    assert rebased[-1] == 150.0


def test_per_claim_provenance_blocks_false_bls_attribution() -> None:
    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    facts = FactGraph(
        topic="Auto Insurance",
        hook_thesis="Test",
        research_mode="live_grounded",
        facts=[],
        cited_sources=[
            CitedSource(
                id="s1",
                title="AAA ADAS Repair Cost Study",
                publisher="AAA",
                url="https://newsroom.aaa.com/adas-study",
                date="2023",
            )
        ],
    )
    bad_sb = Storyboard(
        run_id="prov_test",
        title="Test",
        topic="Auto Insurance",
        channel_profile=macro,
        thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+50%", subtext="Why bills jumped"),
        beats=[
            Beat(
                id="b1_bumper",
                act="act1",
                shot_type=ShotType.EDITORIAL_CLIPPING,
                narration="A minor bumper tap with ultrasonic sensors and radar calibration costs four thousand dollars.",
                visual_component=VisualComponentType.EDITORIAL_ARTIFACT,
                headline="Bumper Cost",
                source_name="U.S. Bureau of Labor Statistics",
                source_line="Source: U.S. Bureau of Labor Statistics",
            )
        ],
    )
    errs = validate_provenance(bad_sb, facts)
    assert any("False BLS attribution" in e for e in errs)


def test_gemini_4_neon_thinking_config_and_503_fallback() -> None:
    # 1. Verify gemini-4-neon config uses ThinkingConfig(thinking_level="medium") with NO temperature/thinking_budget
    cfg_neon = build_gemini_config("gemini-4-neon", system_prompt="Write crisp prose.")
    assert cfg_neon.thinking_config is not None
    assert str(cfg_neon.thinking_config.thinking_level).lower().endswith("medium")
    assert cfg_neon.thinking_config.thinking_budget is None
    assert cfg_neon.temperature is None
    assert cfg_neon.top_p is None
    assert cfg_neon.top_k is None

    # 2. Verify automatic 503 fallback from gemini-4-neon -> gemini-4-hydrogen
    calls: list[str] = []

    class _FakeModels:
        def generate_content(self, model: str, contents: str, config: object):
            calls.append(model)
            if model == "gemini-4-neon":
                raise RuntimeError("503 UNAVAILABLE: temporary overload")
            return SimpleNamespace(text="Fallback prose output.")

    fake_client = SimpleNamespace(models=_FakeModels())
    provider = GeminiProvider(
        api_key="fake",
        model="gemini-4-neon",
        fallback_model="gemini-4-hydrogen",
        role="writer",
        client=fake_client,
    )
    out = provider._call_with_fallback("hello", max_retries_per_model=1)
    assert out.text == "Fallback prose output."
    assert calls == ["gemini-4-neon", "gemini-4-hydrogen"]
    assert provider.last_model_used == "gemini-4-hydrogen"


def test_spoken_number_homophone_sanitization_and_linter() -> None:
    assert sanitize_spoken_numbers("radar, 4 ultrasonic sensors across 2 states") == (
        "radar, four ultrasonic sensors across two states"
    )
    assert sanitize_spoken_numbers("rose 4 percent to 2 billion") == "rose 4 percent to 2 billion"

    unit, note = sanitize_unit("Index (1982-84=100)")
    assert unit == "pts" and "1982-84=100" in note
    assert format_display(550.2, "pts") == "550.2 pts"
    assert format_spoken(56.3, "%") == "56.3 percent"


def test_manual_script_mode_stub_wrapper_stripping_and_empty_fail(tmp_path: Path) -> None:
    # Build minimal isolated settings using real channels dir
    repo_root = Path(__file__).resolve().parent.parent
    ep_settings = EngineSettings.load(tmp_path)
    # Copy macro_signal.yaml into tmp channels
    (ep_settings.channels_dir / "macro_signal.yaml").write_text(
        (repo_root / "channels" / "macro_signal.yaml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    ep_dir = init_episode(ep_settings, "manual-test", "Why US Housing Froze", "macro_signal")

    # 1. Run dossier + manual script export (must NOT call writer API and must create 02_script_prompt.md + 03_script.md stub)
    res = run_episode_stages(
        settings=ep_settings,
        episode_dir=ep_dir,
        start_stage="dossier",
        end_stage="storyboard",
        force_demo_llm=True,
        script_mode="manual",
        no_open=True,
    )
    assert res["paused_for_manual"] is True
    assert (ep_dir / "02_script_prompt.md").exists()
    assert (ep_dir / "03_script.md").exists()
    assert "PASTE_SCRIPT_BELOW" in (ep_dir / "03_script.md").read_text(encoding="utf-8")
    assert not (ep_dir / "04_storyboard.json").exists()

    # 2. Resuming --from validate-script on untouched stub MUST fail cleanly
    with pytest.raises(ValueError, match="no script content yet"):
        run_episode_stages(
            settings=ep_settings,
            episode_dir=ep_dir,
            start_stage="validate-script",
            end_stage="validate-script",
            force_demo_llm=True,
        )

    # 3. Verify HTML comments + outer markdown code fences are stripped cleanly
    pasted = (
        "<!-- comment header -->\n"
        "```markdown\n"
        "# Clean Title\n\n"
        "## Beat: b01_hook | shot=stat_callout | act=hook | pause=400ms | duration=6s\n"
        "Chapter: Chapter 1\n"
        "Headline: Real Stakes\n"
        "Source: FRED / US Census (MSPUS)\n"
        "VisualDirection: Bold stat reveal\n\n"
        "A buyer in 2019 paid twelve hundred nineteen dollars every month.\n\n"
        "[CUE stage=1 action=reveal sfx=impact]: twelve hundred\n"
        "```\n"
    )
    stripped = strip_script_wrappers(pasted)
    assert stripped.startswith("# Clean Title")
    assert "```" not in stripped
    assert "<!--" not in stripped

    (ep_dir / "03_script.md").write_text(pasted, encoding="utf-8")
    facts = FactGraph.model_validate_json((ep_dir / "01_dossier.json").read_text(encoding="utf-8"))
    macro = load_channels(ep_settings.channels_dir)[0]
    sb, errs = parse_script_md_strict(ep_dir / "03_script.md", facts, macro, "manual-test")
    assert not errs
    assert len(sb.beats) == 1
    assert sb.beats[0].shot_type == ShotType.STAT_CALLOUT


def test_tts_beat_hash_cache(tmp_path: Path) -> None:
    calls = {"count": 0}

    class _CountingProvider(AudioProvider):
        name = "fake_elevenlabs"

        def synthesize_beat(self, text: str, output_path: Path, channel_audio: ChannelAudio) -> SynthesizedBeat:
            calls["count"] += 1
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(b"FAKE_MP3")
            return SynthesizedBeat(
                audio_path=output_path,
                duration_ms=1500,
                words=[WordTiming(word="Hello", start_ms=0, end_ms=400)],
            )

    prov = _CountingProvider()
    cfg = ChannelAudio()
    cache_dir = tmp_path / "cache"

    s1 = synthesize_beat_cached(prov, "Hello world.", tmp_path / "a.mp3", cfg, cache_dir)
    s2 = synthesize_beat_cached(prov, "Hello world.", tmp_path / "b.mp3", cfg, cache_dir)
    assert calls["count"] == 1
    assert s1.duration_ms == s2.duration_ms == 1500
    assert (tmp_path / "b.mp3").read_bytes() == b"FAKE_MP3"


def test_asset_briefs_generation_and_cue_aligner(tmp_path: Path) -> None:
    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    sb = Storyboard(
        run_id="briefs_test",
        title="Auto Insurance Shock",
        topic="Auto Insurance",
        channel_profile=macro,
        writer_model_used="gemini-4-neon",
        chapter_outline=[
            ChapterOutline(chapter_num=1, title="The Bumper Trap", target_seconds=90, key_question="Why did minor repairs jump?")
        ],
        thumbnail_concepts=[
            ThumbnailConcept(
                concept_name="Cracked Sensor",
                focal_visual="Daylight editorial photograph on warm paper #F4F1EA showing a cracked front bumper with an ink-annotated radar diagram",
                text_overlay="$4,200 TAP",
                curiosity_gap="Makes viewers wonder how a minor tap costs $4,200.",
                why_it_works="Tangible visual contrast + 2-word price tension.",
            )
        ],
        thumbnail_spec=ThumbnailSpec(headline="BUMPER SHOCK", stat_badge="+50% SURGE", subtext="Hidden sensor costs"),
        beats=[
            Beat(
                id="b01_hero",
                act="hook",
                shot_type=ShotType.MEDIA_OR_3D_HERO,
                narration="A minor tap cracks four ultrasonic sensors.",
                visual_component=VisualComponentType.EDITORIAL_ARTIFACT,
                headline="Hidden Bumper Sensors",
                source_name="AAA Repair Study",
                source_url="https://newsroom.aaa.com/adas",
                visual_direction="Editorial print cutaway on warm paper #F4F1EA showing radar and ultrasonic modules.",
                target_seconds=6.0,
            )
        ],
    )
    facts = FactGraph(
        topic="Auto Insurance",
        hook_thesis="Test",
        facts=[
            FactItem(
                id="f_bumper",
                claim="Minor bumper sensor repair reaches $4,200",
                value="4200",
                unit="dollars",
                source_name="AAA Repair Study",
                source_url="https://newsroom.aaa.com/adas",
            )
        ],
    )
    out = write_asset_briefs_md(sb, facts, tmp_path / "04_asset_briefs.md")
    text = out.read_text(encoding="utf-8")
    assert "gemini-4-neon" in text
    assert "b01_hero" in text
    assert "$4,200 TAP" in text
    assert "https://newsroom.aaa.com/adas" in text
    assert "#F4F1EA" in text


def test_script_io_cue_isolation(tmp_path: Path) -> None:
    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    sb = Storyboard(
        run_id="cue_iso_test",
        title="Cue Isolation Test",
        topic="Auto Insurance",
        channel_profile=macro,
        thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+50%", subtext="Why bills rose"),
        beats=[
            Beat(
                id="b01_hook",
                act="hook",
                shot_type=ShotType.STAT_CALLOUT,
                narration="Drivers opened their renewal bill to a 22.2 percent jump.",
                visual_component=VisualComponentType.EDITORIAL_HOOK,
                headline="Renewal Shock",
                source_name="BLS",
                cues=[
                    CueSpec(id="b01_hook_c1", stage=1, trigger_phrase="22.2 percent jump", action="reveal"),
                    # Deliberate duplicate & deliberate foreign cue from b02_repair
                    CueSpec(id="b01_hook_c1_dup", stage=1, trigger_phrase="22.2 percent jump", action="reveal"),
                    CueSpec(id="b02_repair_c1", stage=1, trigger_phrase="54 percent since 2019", action="punch"),
                ],
            ),
            Beat(
                id="b02_repair",
                act="act1",
                shot_type=ShotType.DATA_CHART,
                narration="Motor vehicle repair costs climbed 54 percent since 2019.",
                visual_component=VisualComponentType.MULTI_SERIES_CHART,
                headline="Repair Surge",
                source_name="FRED",
                cues=[
                    CueSpec(id="b02_repair_c1", stage=1, trigger_phrase="54 percent since 2019", action="punch"),
                    CueSpec(id="foreign_phrase", stage=2, trigger_phrase="22.2 percent jump", action="reveal"),
                ],
            ),
            Beat(
                id="b03_bridge",
                act="payoff",
                shot_type=ShotType.MEDIA_OR_3D_HERO,
                narration="Next we look inside the modern front bumper.",
                visual_component=VisualComponentType.EDITORIAL_ARTIFACT,
                headline="Inside the Bumper",
                source_name="CCC",
                cues=[
                    CueSpec(id="b03_bridge_c1", stage=1, trigger_phrase="modern front bumper", action="transition"),
                ],
            ),
        ],
    )
    script_path = tmp_path / "03_script.md"
    write_script_md(sb, script_path)
    raw = script_path.read_text(encoding="utf-8")

    # Split by beat header and verify each section has ONLY its own cue
    sections = raw.split("## Beat: ")[1:]
    assert len(sections) == 3
    assert sections[0].count("[CUE ") == 1
    assert "22.2 percent jump" in sections[0]
    assert "54 percent since 2019" not in sections[0]
    assert "modern front bumper" not in sections[0]

    assert sections[1].count("[CUE ") == 1
    assert "54 percent since 2019" in sections[1]
    assert "22.2 percent jump" not in sections[1]

    assert sections[2].count("[CUE ") == 1
    assert "modern front bumper" in sections[2]

    # Round-trip parse must preserve strict 1-cue-per-beat isolation
    facts = FactGraph(topic="Auto Insurance", hook_thesis="Test", facts=[])
    parsed, errs = parse_script_md_strict(script_path, facts, macro, "cue_iso_test")
    assert not errs
    assert [len(b.cues) for b in parsed.beats] == [1, 1, 1]
    assert parsed.beats[0].cues[0].trigger_phrase == "22.2 percent jump"
    assert parsed.beats[1].cues[0].trigger_phrase == "54 percent since 2019"
    assert parsed.beats[2].cues[0].trigger_phrase == "modern front bumper"


def test_resolve_grounding_redirect(monkeypatch: pytest.MonkeyPatch) -> None:
    import requests as req_mod

    direct = "https://fred.stlouisfed.org/series/CUSR0000SETD"
    assert resolve_grounding_redirect(direct) == direct

    vertex_url = "https://vertexaisearch.cloud.google.com/grounding-api-redirect/ABC123"
    canonical = "https://www.fitchratings.com/research/insurance/auto-insurers-2024"

    # Case 1: HEAD succeeds directly
    monkeypatch.setattr(
        req_mod,
        "head",
        lambda *a, **kw: SimpleNamespace(url=canonical, status_code=200),
    )
    assert resolve_grounding_redirect(vertex_url) == canonical

    # Case 2: HEAD returns 405 -> falls back to streaming GET
    monkeypatch.setattr(
        req_mod,
        "head",
        lambda *a, **kw: SimpleNamespace(url=vertex_url, status_code=405),
    )

    class _FakeResp:
        def __init__(self, url: str) -> None:
            self.url = url
            self.status_code = 200
            self.headers: dict[str, str] = {}

        def __enter__(self) -> _FakeResp:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    monkeypatch.setattr(req_mod, "get", lambda *a, **kw: _FakeResp(canonical))
    assert resolve_grounding_redirect(vertex_url) == canonical

    # Case 3: Network error/timeout -> safe fallback to original URL
    def _boom(*a: object, **kw: object) -> object:
        raise req_mod.Timeout("timed out")

    monkeypatch.setattr(req_mod, "head", _boom)
    monkeypatch.setattr(req_mod, "get", _boom)
    assert resolve_grounding_redirect(vertex_url) == vertex_url


def test_grounded_thumbnail_numbers_and_channel_art_direction() -> None:
    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    channels = {c.slug: c for c in load_channels(settings.channels_dir)}
    macro = channels["macro_signal"]
    tech = channels["tech_shift"]

    facts = FactGraph(
        topic="Auto Insurance",
        hook_thesis="Motor Vehicle Insurance CPI climbed 52.6% from 2019 to 2026.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f1",
                claim="Personal auto segment lost $17 billion in 2023",
                value="17",
                unit="billion dollars",
                source_name="AM Best",
                source_url="https://news.ambest.com/article",
            )
        ],
        verified_numbers={"primary_pct": "+52.6%"},
    )

    # 1. Ungrounded "$4,000" must be flagged; grounded "52%" and non-numeric hook must pass
    assert find_ungrounded_thumbnail_numbers("THE $4,000 BUMPER", facts) == ["$4,000"]
    assert find_ungrounded_thumbnail_numbers("TOTALED FOR THIS?", facts) == []
    assert find_ungrounded_thumbnail_numbers("THE 52% SQUEEZE", facts) == []
    assert find_ungrounded_thumbnail_numbers("THE $17B BLEED", facts) == []

    bad_concepts = [
        ThumbnailConcept(
            concept_name="Hallucinated Price",
            focal_visual="Cracked bumper on a dark moody background with subtle sparks and glowing radar",
            text_overlay="THE $4,000 BUMPER",
            curiosity_gap="Test",
            why_it_works="Test",
        )
    ]
    macro_errs = validate_thumbnail_concepts(bad_concepts, facts, macro)
    assert any("$4,000" in e for e in macro_errs)
    assert any("dark moody" in e for e in macro_errs)

    # 2. Print Editorial bans dark slate / glowing wireframe in VisualDirection, while terminal_dark allows them
    dark_vd_sb = Storyboard(
        run_id="art_dir_test",
        title="Test",
        topic="Auto Insurance",
        channel_profile=macro,
        thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+52.6%", subtext="Why bills rose"),
        beats=[
            Beat(
                id="b01",
                act="hook",
                shot_type=ShotType.STAT_CALLOUT,
                narration="Auto insurance jumped 52.6 percent.",
                visual_component=VisualComponentType.EDITORIAL_HOOK,
                headline="Rate Jump",
                source_name="BLS",
                visual_direction="Bold text on a dark slate background with a glowing wireframe bumper.",
            )
        ],
    )
    vd_errs = validate_visual_directions(dark_vd_sb)
    assert any("dark slate" in e for e in vd_errs)
    assert any("glowing wireframe" in e for e in vd_errs)

    tech_sb = dark_vd_sb.model_copy(update={"channel_profile": tech})
    assert validate_visual_directions(tech_sb) == []


def test_raw_script_md_cue_count_matches_sum_of_beats(tmp_path: Path) -> None:
    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    sb = Storyboard(
        run_id="raw_cue_count",
        title="Raw Cue Count Regression",
        topic="Auto Insurance",
        channel_profile=macro,
        thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+52.6%", subtext="Why bills rose"),
        beats=[
            Beat(
                id="b01",
                act="hook",
                shot_type=ShotType.MEDIA_OR_3D_HERO,
                narration="Your renewal bill arrives hundreds of dollars higher with no tickets.",
                visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
                headline="Renewal Notice",
                source_name="BLS",
                cues=[
                    CueSpec(id="b01_c1", stage=1, trigger_phrase="hundreds of dollars higher", action="reveal"),
                    CueSpec(id="b01_c2", stage=2, trigger_phrase="no tickets", action="punch"),
                ],
            ),
            Beat(
                id="b02",
                act="act1",
                shot_type=ShotType.STAT_CALLOUT,
                narration="Motor vehicle insurance jumped 52.6 percent nationwide.",
                visual_component=VisualComponentType.STAT_CALLOUT,
                headline="52.6% Jump",
                source_name="BLS",
                cues=[
                    CueSpec(id="b02_c1", stage=1, trigger_phrase="52.6 percent nationwide", action="punch"),
                ],
            ),
            Beat(
                id="b03",
                act="act1",
                shot_type=ShotType.DATA_CHART,
                narration="Overall consumer prices rose 30 percent over the same stretch.",
                visual_component=VisualComponentType.RANKED_BAR_BREAKDOWN,
                headline="CPI Comparison",
                source_name="FRED",
                cues=[
                    CueSpec(id="b03_c1", stage=1, trigger_phrase="rose 30 percent", action="draw"),
                    CueSpec(id="b03_c2", stage=2, trigger_phrase="same stretch", action="highlight"),
                ],
            ),
            Beat(
                id="b04",
                act="payoff",
                shot_type=ShotType.EDITORIAL_CLIPPING,
                narration="Three hidden forces drove that bill higher.",
                visual_component=VisualComponentType.EDITORIAL_CLIPPING,
                headline="Three Forces",
                source_name="CCC",
                cues=[
                    CueSpec(id="b04_c1", stage=1, trigger_phrase="Three hidden forces", action="reveal"),
                ],
            ),
        ],
    )
    out_md = tmp_path / "03_script.md"
    write_script_md(sb, out_md)
    raw = out_md.read_text(encoding="utf-8")

    expected_total = sum(len(b.cues) for b in sb.beats)
    assert expected_total == 6
    assert raw.count("[CUE ") == expected_total

    blocks = raw.split("## Beat: ")[1:]
    assert len(blocks) == 4
    phrases_by_beat = [[c.trigger_phrase for c in b.cues] for b in sb.beats]
    for i, block in enumerate(blocks):
        assert block.count("[CUE ") == len(phrases_by_beat[i])
        for own_phrase in phrases_by_beat[i]:
            assert own_phrase in block
        for j, other_phrases in enumerate(phrases_by_beat):
            if i == j:
                continue
            for foreign_phrase in other_phrases:
                assert foreign_phrase not in block


def test_compute_nice_ticks_clean_intervals() -> None:
    lo1, hi1, step1, ticks1 = compute_nice_ticks(95.4, 156.3, tick_count=5)
    assert step1 in {10.0, 20.0, 25.0}
    assert lo1 <= 95.4 and hi1 >= 156.3
    assert all(t == round(t) for t in ticks1)

    lo2, hi2, step2, ticks2 = compute_nice_ticks(0.0, 54.0, tick_count=4)
    assert lo2 == 0.0 and hi2 >= 54.0
    assert step2 in {10.0, 20.0, 25.0}
    assert ticks2[0] == 0.0

    lo3, hi3, step3, ticks3 = compute_nice_ticks(953.0, 2542.0, tick_count=5)
    assert step3 in {400.0, 500.0, 250.0, 1000.0}
    assert lo3 <= 953.0 and hi3 >= 2542.0
    assert all(t % 100 == 0 for t in ticks3)


def test_stage_episode_assets_manifest_and_ambient_bed(tmp_path: Path) -> None:
    import wave

    assets_dir = tmp_path / "assets"
    assets_dir.mkdir()
    (assets_dir / "b01_hook.png").write_bytes(b"\x89PNG\r\n\x1a\nFAKEPNG")
    (assets_dir / "b12_bridge.mp4").write_bytes(b"FAKE_MP4_CLIP")
    (assets_dir / "notes.txt").write_text("ignore non-media", encoding="utf-8")

    public_dir = tmp_path / "renderer_public"
    beats = [
        Beat(
            id="b01_hook",
            act="hook",
            shot_type=ShotType.MEDIA_OR_3D_HERO,
            narration="Hook.",
            visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
            headline="Hook",
            source_name="BLS",
        ),
        Beat(
            id="b04_clip",
            act="act1",
            shot_type=ShotType.EDITORIAL_CLIPPING,
            narration="Clip.",
            visual_component=VisualComponentType.EDITORIAL_CLIPPING,
            headline="Clip",
            source_name="CCC",
        ),
        Beat(
            id="b12_bridge",
            act="payoff",
            shot_type=ShotType.MEDIA_OR_3D_HERO,
            narration="Bridge.",
            visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
            headline="Bridge",
            source_name="BLS",
        ),
    ]
    manifest = stage_episode_assets("test-ep", assets_dir, public_dir, beats)
    assert set(manifest.keys()) == {"b01_hook", "b12_bridge"}
    assert manifest["b01_hook"] == {
        "rel_path": "episode_assets/test-ep/b01_hook.png",
        "media_kind": "image",
        "filename": "b01_hook.png",
    }
    assert manifest["b12_bridge"] == {
        "rel_path": "episode_assets/test-ep/b12_bridge.mp4",
        "media_kind": "video",
        "filename": "b12_bridge.mp4",
    }
    assert (public_dir / "episode_assets" / "test-ep" / "b01_hook.png").exists()
    assert (public_dir / "episode_assets" / "test-ep" / "b12_bridge.mp4").exists()
    assert not (public_dir / "episode_assets" / "test-ep" / "notes.txt").exists()

    bed_wav = ensure_ambient_music_bed(tmp_path / "bed.wav", duration_sec=4.0)
    assert bed_wav.exists() and bed_wav.stat().st_size > 10000
    with wave.open(str(bed_wav), "rb") as wf:
        assert wf.getnchannels() == 2
        assert wf.getframerate() == 44100
        assert wf.getnframes() == 44100 * 4


def test_your_tasks_sheet_zero_bloat_hex_stripping_and_checkbox_flip(tmp_path: Path) -> None:
    import re

    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    ep_dir = tmp_path / "ep-demo"
    (ep_dir / "assets").mkdir(parents=True)

    sb = Storyboard(
        run_id="ep-demo",
        title="Why Auto Insurance Surged",
        topic="Auto Insurance",
        channel_profile=macro,
        fps=30,
        total_frames=660,
        thumbnail_concepts=[
            ThumbnailConcept(
                concept_name="Totaled Bumper",
                focal_visual="Overhead editorial photo on warm paper (#F4F1EA) of a dented bumper beside a crimson (#C62E24) TOTAL LOSS stamp on #EAE4D7 paper.",
                text_overlay="TOTALED FOR THIS?",
                curiosity_gap="Shows contrast without spoiling the stats.",
                why_it_works="Fast mobile readability.",
            ),
            ThumbnailConcept(
                concept_name="The 52.6% Trap",
                focal_visual="Tactile collage on #F4F1EA newsprint featuring `#1A1918` ink cutaway of bumper sensors.",
                text_overlay="THE 52.6% TRAP",
                curiosity_gap="Pairs verified figure with physical cause.",
                why_it_works="Concrete object.",
            ),
        ],
        thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+52.6%", subtext="Why bills rose"),
        beats=[
            Beat(
                id="b01_hook_hero",
                act="hook",
                shot_type=ShotType.MEDIA_OR_3D_HERO,
                narration="You tear open your renewal notice and stare at the bill.",
                visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
                headline="Renewal Shock",
                source_name="BLS",
                source_url="https://data.bls.gov/timeseries/CUSR0000SETE",
                visual_direction="Overhead editorial photo on warm paper `#F4F1EA` of a renewal bill beside car keys in `#1A1918` ink with a crimson `#C62E24` circle.",
                target_seconds=6.0,
                duration_frames=180,
                cues=[CueSpec(id="c1", stage=1, trigger_phrase="stare at the bill", action="reveal")],
            ),
            Beat(
                id="b02_auto_stat",
                act="act1",
                shot_type=ShotType.STAT_CALLOUT,
                narration="Prices rose 52.6 percent.",
                visual_component=VisualComponentType.STAT_CALLOUT,
                headline="52.6% Surge",
                source_name="BLS",
                target_seconds=5.0,
                duration_frames=150,
            ),
            Beat(
                id="b03_auto_chart",
                act="act1",
                shot_type=ShotType.DATA_CHART,
                narration="Overall prices rose 30 percent.",
                visual_component=VisualComponentType.RANKED_BAR_BREAKDOWN,
                headline="CPI Gap",
                source_name="FRED",
                target_seconds=6.0,
                duration_frames=180,
            ),
            Beat(
                id="b04_clip",
                act="act1",
                shot_type=ShotType.EDITORIAL_CLIPPING,
                narration="Rate filings peaked at 22.6 percent.",
                visual_component=VisualComponentType.EDITORIAL_CLIPPING,
                headline="April 2024 Peak",
                source_name="Captive.com",
                source_url="https://www.captive.com/news/test",
                visual_direction="Close-up newsprint clipping on `#EAE4D7` paper over `#F4F1EA` warm background with `Newsreader` headline in `#1A1918` ink calling out 22.6% rate spikes.",
                target_seconds=5.0,
                duration_frames=150,
                cues=[CueSpec(id="c4", stage=1, trigger_phrase="22.6 percent", action="highlight")],
            ),
        ],
    )

    s1 = write_task_sheet_md(sb, ep_dir)
    md1 = s1.out_path.read_text(encoding="utf-8")

    # 1. Automated beats must NOT be listed individually (only 1-line summary)
    assert "Already automated by Remotion:** 2 chart/stat beats (no action needed)." in md1
    assert "b02_auto_stat" not in md1
    assert "b03_auto_chart" not in md1

    # 2. Zero hex codes in Sections 1-3; single palette cheatsheet in Section 4
    sections_1_to_3 = md1.split("## 4. Style Cheatsheet")[0]
    assert not re.search(r"#[0-9A-Fa-f]{6}", sections_1_to_3), f"Hex leaked above cheatsheet:\n{sections_1_to_3}"
    assert "Newsreader" not in sections_1_to_3
    assert "#F4F1EA" in md1.split("## 4. Style Cheatsheet")[1]

    # 3. Initial checkboxes unchecked
    assert "Status:** 0/2 beat assets ready | Thumbnail: missing" in md1
    assert "- [ ] **`assets/b04_clip.png`**" in md1
    assert "- [ ] **`assets/b01_hook_hero.mp4`** (or `.png` / `.mov` / `.webm`)" in md1

    # Run commands never pin a voice provider (the .env one is used) and the
    # asset-only re-render starts from previews, so the narration isn't re-voiced.
    run_next = md1.split("## 5. What to Run Next")[1]
    assert "AUDIO_PROVIDER=" not in run_next.replace("`AUDIO_PROVIDER` in `.env`", "")
    assert "$env:" not in run_next
    assert "--from previews --to render --demo-llm --no-open" in run_next
    assert "elevenlabs" not in run_next.lower() and "edge" not in run_next.lower()

    # 4. Drop dummy assets and verify checkbox + counts flip automatically
    (ep_dir / "assets" / "b04_clip.png").write_bytes(b"PNG")
    (ep_dir / "assets" / "thumbnail.png").write_bytes(b"PNG")
    s2 = write_task_sheet_md(sb, ep_dir)
    md2 = s2.out_path.read_text(encoding="utf-8")
    assert "Status:** 1/2 beat assets ready | Thumbnail: ready" in md2
    assert "- [x] **`assets/b04_clip.png`**" in md2
    assert "- [ ] **`assets/b01_hook_hero.mp4`** (or `.png` / `.mov` / `.webm`)" in md2


def test_data_refs_bind_own_data_and_critic_flags_ai_phrases() -> None:
    from engine.models import ChartSeries, FactItem
    from engine.narrative.compiler import assemble_script_prompt, bind_storyboard_data_payloads
    from engine.narrative.critic import audit_and_repair_storyboard
    from engine.narrative.linter import validate_data_bindings

    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]

    series = ChartSeries(
        id="fred_ins",
        title="Motor Vehicle Insurance CPI",
        series_id="CUSR0000SETE",
        labels=["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"],
        values=[100.0, 95.4, 99.0, 106.8, 125.4, 147.7, 156.3, 152.6],
        unit="",
        total_pct_change=52.6,
        cagr_pct=6.2,
        rebased_to_100=True,
        source_name="U.S. Bureau of Labor Statistics (BLS)",
    )
    facts = FactGraph(
        topic="Auto Insurance",
        hook_thesis="Rates rose 52.6 percent.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f_ins",
                claim="Insurance CPI rose 52.6% from 2019 to 2026",
                value="+52.6%",
                unit="%",
                source_name="U.S. Bureau of Labor Statistics (BLS)",
                dataset_or_date="2019–2026",
            ),
            FactItem(
                id="f_share",
                claim="23.1% of claims were total losses",
                value="23.1",
                unit="percent",
                source_name="CCC Intelligent Solutions",
                dataset_or_date="2024",
            ),
        ],
        series=[series],
        verified_numbers={"primary_pct": "+52.6%", "start_year": "2019", "end_year": "2026"},
    )
    existing_words = [WordTiming(word="dip", start_ms=500, end_ms=800, start_frame=15, end_frame=24)]
    existing_cues = [
        CueSpec(
            id="c_dip",
            stage=1,
            trigger_phrase="95.4",
            action="reveal",
            resolved_frame=45,
            matched_word="95.4",
            match_status="matched",
        )
    ]

    def beat(bid: str, shot: ShotType, narration: str, data_ref: str, source: str = "U.S. Bureau of Labor Statistics (BLS)") -> Beat:
        return Beat(
            id=bid,
            act="act1",
            shot_type=shot,
            narration=narration,
            visual_component=VisualComponentType.STAT_CALLOUT,
            headline=bid,
            source_name=source,
            data_ref=data_ref,
            start_frame=0,
            duration_frames=200,
            words=existing_words,
            cues=existing_cues,
        )

    sb = Storyboard(
        run_id="prog_test",
        title="Test",
        topic="Auto Insurance",
        channel_profile=macro,
        total_frames=600,
        thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+52.6%", subtext="Why bills rose"),
        beats=[
            beat("b02_stat", ShotType.STAT_CALLOUT, "It is not just one policy, up 52.6 percent. Rewind the tape.", "stat:f_ins"),
            beat("b05_dip", ShotType.DATA_CHART, "Back in 2020, the index fell to 95.4.", "line:fred_ins@2020"),
            beat("b10_plateau", ShotType.DATA_CHART, "After 2025, it stayed on a plateau.", "line:fred_ins@2025.."),
            beat("b11_share", ShotType.STAT_CALLOUT, "Nearly a quarter, 23.1 percent, were written off.", "stat:f_share", "CCC Intelligent Solutions"),
            beat("b12_no_ref", ShotType.DATA_CHART, "Costs kept climbing.", ""),
        ],
    )

    bound = bind_storyboard_data_payloads(sb, facts)
    b = {x.id: x for x in bound.beats}
    assert b["b02_stat"].data_payload["hero_stat"] == "+52.6%"
    assert b["b02_stat"].data_payload["context_label"] == "U.S. Bureau of Labor Statistics · 2019–2026"
    assert b["b05_dip"].data_payload["reveal_through_index"] == 1
    assert b["b10_plateau"].data_payload["start_drawn_index"] == 5
    assert b["b10_plateau"].data_payload["zoom_tail"] is True
    # Shares are shown exactly as the dossier gives them: no invented "+"
    assert b["b11_share"].data_payload["hero_stat"] == "23.1%"
    assert b["b11_share"].source_name == "CCC Intelligent Solutions"
    # A data beat without data never borrows another beat's numbers
    assert b["b12_no_ref"].shot_type == ShotType.EDITORIAL_CLIPPING
    assert b["b12_no_ref"].visual_component == VisualComponentType.EDITORIAL_CLIPPING
    assert "labels" not in b["b12_no_ref"].data_payload
    # Must preserve existing audio alignment & duration_frames cleanly
    assert b["b05_dip"].duration_frames == 200
    assert b["b05_dip"].words == existing_words
    assert b["b05_dip"].cues[0].resolved_frame == 45

    errs = " | ".join(validate_data_bindings(bound, facts, bound=True))
    assert "b12_no_ref" in errs and "turned into a clipping" in errs

    # Script-level gate: missing ref, reuse, unspoken stat, wrong source
    bad = sb.model_copy(
        update={
            "beats": [
                beat("b1", ShotType.STAT_CALLOUT, "Prices rose 52.6 percent.", "stat:f_ins"),
                beat("b2", ShotType.STAT_CALLOUT, "Prices rose 52.6 percent again.", "stat:f_ins"),
                beat("b3", ShotType.STAT_CALLOUT, "Lots of cars were written off.", "stat:f_share", "CCC Intelligent Solutions"),
                beat("b4", ShotType.STAT_CALLOUT, "A 23.1 percent share.", "stat:f_share", "Some Blog"),
                beat("b5", ShotType.DATA_CHART, "A chart.", "stat:f_ins"),
                beat("b6", ShotType.DATA_CHART, "A chart.", "line:nope"),
            ]
        }
    )
    errs = " | ".join(validate_data_bindings(bad, facts))
    assert "[b2] Shows the same data as b1" in errs
    assert "[b3] Stat card shows 23.1%" in errs
    assert "[b4] Source 'Some Blog'" in errs
    assert "[b5] `Data:` `data_chart` beats take" in errs
    assert "unknown ref 'line:nope'" in errs

    # Bound duplicates are caught even if refs were bypassed
    dup = bound.model_copy(update={"beats": [b["b05_dip"], b["b05_dip"].model_copy(update={"id": "b06_copy"})]})
    assert "Renders the same numbers as b05_dip" in " | ".join(validate_data_bindings(dup, facts, bound=True))

    # Critic should flag newly banned AI phrases & uncontracted stiffness
    reviewed = audit_and_repair_storyboard(bound, facts=facts, hard_fail=False)
    assert reviewed.critic_report is not None
    joined_issues = " | ".join(reviewed.critic_report.issues_found).lower()
    assert "rewind the tape" in joined_issues
    assert "it is not" in joined_issues

    # Prompt carries the data inventory and budget; used refs are marked
    prompt = assemble_script_prompt(facts, macro, target_minutes=7, chapter=1, used_data_refs={"stat:f_ins": 1})
    assert "~45 seconds" in prompt
    assert "DATA INVENTORY" in prompt
    assert "`line:fred_ins`" in prompt
    assert "`stat:f_ins` → shows **+52.6%**" in prompt and "USED UP" in prompt


def test_render_previews_prunes_stale_pngs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from engine.packaging import render_bridge

    settings = EngineSettings.load(Path(__file__).resolve().parent.parent)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]

    previews_dir = tmp_path / "previews"
    previews_dir.mkdir(parents=True)
    stale = previews_dir / "old_stale_frame.png"
    stale.write_bytes(b"OLD")

    narration_mp3 = tmp_path / "narration.mp3"
    narration_mp3.write_bytes(b"MP3")

    def fake_run_remotion(cmd: list[str], cwd: Path) -> None:
        # Write the destination PNG specified after "Thumbnail" or "MainVideo"
        for i, arg in enumerate(cmd):
            if arg in {"Thumbnail", "MainVideo"} and i + 1 < len(cmd):
                Path(cmd[i + 1]).write_bytes(b"FRESH_PNG")
                break

    monkeypatch.setattr(render_bridge, "_run_remotion", fake_run_remotion)
    monkeypatch.setattr(render_bridge, "_resolve_npx", lambda: "npx")
    monkeypatch.setattr(
        render_bridge,
        "_prepare_staged_props",
        lambda **kwargs: (
            Storyboard(
                run_id="prune_test",
                title="Test",
                topic="Test",
                channel_profile=macro,
                total_frames=90,
                thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+10%", subtext="Sub"),
                beats=[
                    Beat(
                        id="b01",
                        act="hook",
                        shot_type=ShotType.STAT_CALLOUT,
                        narration="Test.",
                        visual_component=VisualComponentType.STAT_CALLOUT,
                        headline="Test",
                        source_name="BLS",
                        start_frame=0,
                        duration_frames=90,
                    )
                ],
            ),
            tmp_path / "props.json",
        ),
    )

    out = render_bridge.render_previews(
        settings=settings,
        storyboard=Storyboard(
            run_id="prune_test",
            title="Test",
            topic="Test",
            channel_profile=macro,
            total_frames=90,
            thumbnail_spec=ThumbnailSpec(headline="TEST", stat_badge="+10%", subtext="Sub"),
            beats=[],
        ),
        full_narration_path=narration_mp3,
        previews_dir=previews_dir,
        props_out_path=tmp_path / "props.json",
        cues_out_path=tmp_path / "cues.json",
    )
    assert not stale.exists()
    assert (previews_dir / "thumbnail.png").exists()
    assert len(list(previews_dir.glob("*.png"))) == len(out)


def test_critic_model_routing_and_adversarial_gate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from engine.llm import DemoProvider, get_llm_provider
    from engine.llm.base import LLMProvider
    from engine.models import CriticActionItem, CriticDimension
    from engine.narrative.critic import (
        EditorialGateError,
        audit_and_repair_storyboard,
        format_critic_report_md,
        run_adversarial_critic,
    )

    # 1. Config & Gemini routing for LLM_CRITIC_MODEL (defaults to gemini-4-hydrogen)
    monkeypatch.delenv("LLM_CRITIC_MODEL", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    settings = EngineSettings.load(tmp_path)
    assert settings.llm_critic_model == "gemini-4-hydrogen"

    critic_provider = get_llm_provider(settings, role="critic")
    assert isinstance(critic_provider, GeminiProvider)
    assert critic_provider._model == "gemini-4-hydrogen"

    cfg = build_gemini_config("gemini-4-hydrogen", system_prompt="Be strict.")
    assert cfg.thinking_config is not None
    assert str(cfg.thinking_config.thinking_level).lower().endswith("medium")
    assert getattr(cfg, "temperature", None) is None
    assert getattr(cfg.thinking_config, "thinking_budget", None) is None

    # Build a clean valid storyboard
    repo_root = Path(__file__).resolve().parent.parent
    real_settings = EngineSettings.load(repo_root)
    macro = {c.slug: c for c in load_channels(real_settings.channels_dir)}["macro_signal"]
    from engine.models import ChartSeries

    facts = FactGraph(
        topic="Auto Insurance",
        hook_thesis="Rates rose 52.6 percent.",
        research_mode="demo",
        facts=[],
        series=[
            ChartSeries(
                id="s_ins",
                title="Motor Vehicle Insurance CPI",
                series_id="CUSR0000SETE",
                labels=["2019", "2020", "2021"],
                values=[100.0, 110.0, 152.6],
                source_name="BLS",
            )
        ],
    )
    sb = Storyboard(
        run_id="critic_gate_test",
        title="Test Episode",
        topic="Auto Insurance",
        channel_profile=macro,
        thumbnail_spec=ThumbnailSpec(headline="THE BILL", stat_badge="+52.6%", subtext="Auto rates"),
        beats=[
            Beat(
                id="b01_hook",
                act="hook",
                shot_type=ShotType.MEDIA_OR_3D_HERO,
                narration="A clean driver opened a 150 dollar higher bill.",
                visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
                headline="Renewal Shock",
                source_name="BLS",
                cues=[CueSpec(id="c1", stage=1, trigger_phrase="higher bill", action="reveal")],
            ),
            Beat(
                id="b02_chart",
                act="act1",
                shot_type=ShotType.DATA_CHART,
                narration="Insurance prices climbed fifty-two percent since 2019.",
                visual_component=VisualComponentType.MULTI_SERIES_CHART,
                headline="Up 52 Percent",
                source_name="BLS",
                data_ref="line:s_ins",
                cues=[CueSpec(id="c2", stage=1, trigger_phrase="fifty-two percent", action="reveal")],
            ),
        ],
    )

    # 2. DemoProvider -> preflight PASS, verdict SKIPPED, zero LLM calls
    demo_reviewed = audit_and_repair_storyboard(sb, facts=facts, llm=DemoProvider(), critic_llm=DemoProvider())
    assert demo_reviewed.critic_report is not None
    assert demo_reviewed.critic_report.preflight_status == "PASS"
    assert demo_reviewed.critic_report.verdict == "SKIPPED"
    assert demo_reviewed.critic_report.passed is True

    # 3. Mock adversarial critic returning REVISE + 4 scorecard dims + 9 items (capped at 7)
    class MockCriticLLM(LLMProvider):
        name = "mock_hydrogen"
        last_model_used = "gemini-4-hydrogen"

        def __init__(self, payload: dict) -> None:
            self._payload = payload
            self.calls = 0

        def complete_json(self, system_prompt: str, user_prompt: str, schema):
            self.calls += 1
            return schema.model_validate(self._payload)

        def complete_text(self, system_prompt: str, user_prompt: str) -> str:
            return ""

        def embed(self, texts: list[str]) -> list[list[float]]:
            return []

    dims = [
        {"dimension": "Click & Hook (First 15s)", "status": "FAIL", "justification": "Hook opens too slow."},
        {"dimension": "Writing, Info Density & Pacing", "status": "PASS", "justification": "Tight beat length."},
        {"dimension": "Spoken Voice & Anti-AI Phrasing", "status": "PASS", "justification": "Natural phrasing."},
        {"dimension": "Visual & Primary-Source Plan / YPP Risk", "status": "FAIL", "justification": "Needs real filing."},
    ]
    nine_items = [
        {
            "severity": "BLOCKER" if i < 2 else "POLISH",
            "beat_id": f"b0{(i % 2) + 1}_{'hook' if i % 2 == 0 else 'chart'}",
            "problem": f"Issue {i}",
            "exact_fix": f"Fix {i}",
        }
        for i in range(9)
    ]
    mock_revise = MockCriticLLM({"verdict": "REVISE", "scorecard": dims, "execution_queue": nine_items})
    rev_sb = audit_and_repair_storyboard(sb, facts=facts, llm=DemoProvider(), critic_llm=mock_revise)
    assert mock_revise.calls == 1
    assert rev_sb.critic_report is not None
    assert rev_sb.critic_report.preflight_status == "PASS"
    assert rev_sb.critic_report.verdict == "REVISE"
    assert rev_sb.critic_report.passed is False
    assert rev_sb.critic_report.critic_model_used == "gemini-4-hydrogen"
    assert len(rev_sb.critic_report.scorecard) == 4
    assert len(rev_sb.critic_report.execution_queue) == 7

    md = format_critic_report_md(rev_sb.critic_report, title="Test Episode")
    assert "VERDICT:` `REVISE`" in md or "VERDICT:** `REVISE`" in md
    assert "Click & Hook (First 15s)" in md
    assert "[BLOCKER]" in md
    assert "[POLISH]" in md

    # 4. Guardrail: SHIP alongside a BLOCKER must downgrade to REVISE
    mock_ship_with_blocker = MockCriticLLM(
        {
            "verdict": "SHIP",
            "scorecard": dims,
            "execution_queue": [
                {"severity": "BLOCKER", "beat_id": "b01_hook", "problem": "Bad hook", "exact_fix": "Fix hook"}
            ],
        }
    )
    verdict, _, _, queue = run_adversarial_critic(sb, facts, mock_ship_with_blocker)
    assert verdict == "REVISE"
    assert isinstance(queue[0], CriticActionItem)

    # 5. Stage 3 episode gate halts before storyboard on REVISE, allows --stage validate-script or --ignore-critic
    ep_settings = EngineSettings.load(tmp_path)
    (tmp_path / "channels").mkdir(exist_ok=True)
    for yf in (repo_root / "channels").glob("*.yaml"):
        (tmp_path / "channels" / yf.name).write_text(yf.read_text(encoding="utf-8"), encoding="utf-8")

    ep_dir = init_episode(ep_settings, "critic-ep", "Why US Auto Insurance Surged", "macro_signal")
    (ep_dir / "01_dossier.json").write_text(facts.model_dump_json(indent=2), encoding="utf-8")
    write_script_md(sb, ep_dir / "03_script.md")

    monkeypatch.setattr(
        "engine.episode.get_llm_provider",
        lambda s, role="fast": mock_revise if role == "critic" else DemoProvider(),
    )

    with pytest.raises(EditorialGateError):
        run_episode_stages(
            ep_settings,
            ep_dir,
            start_stage="validate-script",
            end_stage="storyboard",
            force_demo_llm=False,
        )
    assert (ep_dir / "03_critic_report.md").exists()
    assert not (ep_dir / "04_asset_briefs.md").exists()

    # Running validate-script alone saves report without raising
    res_only = run_episode_stages(
        ep_settings,
        ep_dir,
        start_stage="validate-script",
        end_stage="validate-script",
        force_demo_llm=False,
    )
    assert res_only["critic_report"].exists()

    # Overriding with ignore_critic=True proceeds through storyboard
    res_override = run_episode_stages(
        ep_settings,
        ep_dir,
        start_stage="validate-script",
        end_stage="storyboard",
        force_demo_llm=False,
        ignore_critic=True,
    )
    assert res_override["storyboard"].exists()
    assert (ep_dir / "04_asset_briefs.md").exists()


def test_multi_chapter_scripting_and_validation(tmp_path: Path) -> None:
    from engine.cli import build_parser
    from engine.llm import DemoProvider
    from engine.llm.base import LLMProvider
    from engine.narrative import (
        audit_and_repair_storyboard,
        generate_outline_and_thumbnails,
        parse_script_md_strict,
        summarize_chapter_pacing,
        write_multi_chapter_script_md,
    )
    from engine.narrative.critic import build_adversarial_critic_prompt

    repo_root = Path(__file__).resolve().parent.parent
    settings = EngineSettings.load(repo_root)
    macro = {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]
    facts = FactGraph(
        topic="Why US Auto Insurance Premiums Surged Since 2020",
        hook_thesis="Motor Vehicle Insurance CPI climbed 52.6% from 2019 to 2026.",
        research_mode="demo",
        facts=[],
    )

    # 1. Demo outline produces 5 chapters with Chapter 1 tightened to 45s
    ep_title, chapters, concepts = generate_outline_and_thumbnails(
        facts=facts, channel=macro, writer_llm=DemoProvider(), target_minutes=7
    )
    assert len(chapters) == 5
    assert chapters[0].chapter_num == 1
    assert chapters[0].target_seconds == 45
    assert len(concepts) >= 2

    # 2. write_multi_chapter_script_md calls writer once per chapter, injects PRIOR CHAPTERS, deduplicates IDs
    class MockWriterLLM(LLMProvider):
        name = "mock_writer"
        last_model_used = "gemini-4-neon"

        def __init__(self) -> None:
            self.prompts: list[str] = []

        def complete_json(self, system_prompt: str, user_prompt: str, schema):
            raise NotImplementedError

        def complete_text(self, system_prompt: str, user_prompt: str) -> str:
            idx = len(self.prompts) + 1
            self.prompts.append(user_prompt)
            shot = "media_or_3d_hero" if idx % 2 == 1 else "data_chart"
            act = "hook" if idx == 1 else ("payoff" if idx == 5 else "act2")
            # Intentionally emit colliding b01_hook ID on Ch 2 to verify deduplication
            bid = "b01_hook" if idx <= 2 else f"b{idx:02d}_core"
            return (
                f"# Stray Chapter Title {idx}\n\n"
                f"## Beat: {bid} | shot={shot} | act={act} | pause=350ms | duration=6s\n"
                f"Chapter: Chapter {idx} — Part {idx}\n"
                f"Headline: Chapter {idx} Headline\n"
                f"Source: U.S. Bureau of Labor Statistics (BLS)\n"
                f"SourceURL: https://data.bls.gov/timeseries/CUSR0000SETE\n"
                f"DatasetOrDate: BLS CUSR0000SETE (2019-2026)\n"
                f"VisualDirection: Warm paper #F4F1EA print editorial visual with #1A1918 ink for chapter {idx}.\n\n"
                f"Drivers in chapter {idx} saw renewal bills climb sharply.\n\n"
                f"[CUE stage=1 action=reveal sfx=tick]: renewal bills climb\n"
            )

        def embed(self, texts: list[str]) -> list[list[float]]:
            return []

    mock_writer = MockWriterLLM()
    out_script = tmp_path / "03_script.md"
    out_prompt = tmp_path / "02_script_prompt.md"
    last_model, models_used = write_multi_chapter_script_md(
        facts=facts,
        channel=macro,
        writer_llm=mock_writer,
        chapters=chapters,
        episode_title=ep_title,
        out_script_path=out_script,
        out_prompt_path=out_prompt,
        target_minutes=7,
    )
    assert last_model == "gemini-4-neon"
    assert len(models_used) == 5
    assert len(mock_writer.prompts) == 5
    assert "PRIOR CHAPTERS ALREADY WRITTEN" not in mock_writer.prompts[0]
    for ch_prompt in mock_writer.prompts[1:]:
        assert "PRIOR CHAPTERS ALREADY WRITTEN" in ch_prompt

    raw_md = out_script.read_text(encoding="utf-8")
    assert sum(1 for ln in raw_md.splitlines() if ln.startswith("# ")) == 1
    assert "Stray Chapter Title" not in raw_md
    assert out_prompt.exists()

    sb, parse_errors = parse_script_md_strict(out_script, facts=facts, channel=macro, run_id="mc_test")
    assert parse_errors == []
    assert len(sb.beats) == 5
    assert len({b.id for b in sb.beats}) == 5

    # 3. parse_script_md_strict rejects duplicate beat IDs
    dup_md = tmp_path / "dup_script.md"
    dup_md.write_text(
        "# Dup Test\n\n"
        "## Beat: b01_same | shot=stat_callout | act=hook | pause=300ms | duration=5s\n"
        "Chapter: Chapter 1\nHeadline: One\nSource: BLS\n\nFirst line.\n\n"
        "## Beat: b01_same | shot=data_chart | act=act1 | pause=300ms | duration=5s\n"
        "Chapter: Chapter 1\nHeadline: Two\nSource: BLS\n\nSecond line.\n",
        encoding="utf-8",
    )
    _, dup_errors = parse_script_md_strict(dup_md, facts=facts, channel=macro, run_id="dup_test")
    assert any("Duplicate beat ID 'b01_same'" in e for e in dup_errors)

    # 4. summarize_chapter_pacing & Chapter 1 > 55s warning + critic prompt breakdown
    long_ch1_words = " ".join(["word"] * 160)
    long_sb = sb.model_copy(
        update={
            "chapter_outline": chapters,
            "beats": [
                sb.beats[0].model_copy(update={"narration": long_ch1_words, "cues": []}),
                *sb.beats[1:],
            ],
        }
    )
    pacing = summarize_chapter_pacing(long_sb.beats)
    assert len(pacing) == 5
    assert pacing[0]["est_spoken_seconds"] > 55.0

    reviewed = audit_and_repair_storyboard(long_sb, facts=facts, llm=DemoProvider(), critic_llm=DemoProvider())
    assert reviewed.critic_report is not None
    assert any("Chapter 1 pacing warning" in iss for iss in reviewed.critic_report.issues_found)

    _, critic_user = build_adversarial_critic_prompt(long_sb, facts)
    assert "Chapter Pacing Breakdown" in critic_user

    # 5. CLI --chapter parsing
    parser = build_parser()
    assert parser.parse_args(["run", "episodes/x"]).chapter is None
    assert parser.parse_args(["run", "episodes/x", "--chapter", "all"]).chapter is None
    assert parser.parse_args(["run", "episodes/x", "--chapter", "1"]).chapter == 1


def test_task_sheet_channel_agnostic_and_critic_dimension_strict(tmp_path: Path) -> None:
    import re
    from pydantic import ValidationError
    from engine.models import CriticDimension

    repo_root = Path(__file__).resolve().parent.parent
    settings = EngineSettings.load(repo_root)
    tech = {c.slug: c for c in load_channels(settings.channels_dir)}["tech_shift"]
    ep_dir = tmp_path / "tech-ep"
    (ep_dir / "assets").mkdir(parents=True)

    sb = Storyboard(
        run_id="tech-ep",
        title="AI Power Bottleneck",
        topic="AI Data Center Power",
        channel_profile=tech,
        thumbnail_spec=ThumbnailSpec(headline="POWER WALL", stat_badge="30 GW", subtext="Grid limits"),
        beats=[
            Beat(
                id="b01_grid_filing",
                act="hook",
                shot_type=ShotType.EDITORIAL_CLIPPING,
                narration="Utility interconnection queues tripled.",
                visual_component=VisualComponentType.EDITORIAL_CLIPPING,
                headline="Interconnection Queue",
                source_name="FERC",
                visual_direction="Primary FERC filing excerpt on dark terminal background.",
                target_seconds=6.0,
            )
        ],
    )
    summary = write_task_sheet_md(sb, ep_dir)
    md = summary.out_path.read_text(encoding="utf-8")
    for forbidden in ("SERFF", "insurer", "AAA", "CCC"):
        assert not re.search(rf"\b{forbidden}\b", md, re.IGNORECASE), f"Found '{forbidden}' in tech_shift task sheet"

    for valid_dim in (
        "Click & Hook (First 15s)",
        "Writing, Info Density & Pacing",
        "Spoken Voice & Anti-AI Phrasing",
        "Visual & Primary-Source Plan / YPP Risk",
    ):
        dim = CriticDimension(dimension=valid_dim, status="PASS", justification="Clean.")
        assert dim.dimension == valid_dim

    with pytest.raises(ValidationError):
        CriticDimension(
            dimension="Click & Hook (First 15sOpening Stakes & Alignment",  # type: ignore[arg-type]
            status="PASS",
            justification="Garbled.",
        )




