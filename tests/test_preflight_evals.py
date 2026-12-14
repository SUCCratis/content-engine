"""Offline pre-flight evaluation tests modeling Episode 1's real historical failures."""

from __future__ import annotations

from pathlib import Path

import pytest

from engine.config import EngineSettings
from engine.llm.base import LLMProvider
from engine.models import (
    Beat,
    FactGraph,
    FactItem,
    MechanismNode,
    ShotType,
    Storyboard,
    ThumbnailConcept,
    ThumbnailSpec,
    VisualComponentType,
)
from engine.narrative.linter import HardLintError, lint_storyboard_hard
from engine.router import load_channels


def _macro_channel():
    repo_root = Path(__file__).resolve().parent.parent
    settings = EngineSettings.load(repo_root)
    return {c.slug: c for c in load_channels(settings.channels_dir)}["macro_signal"]


# ---------------------------------------------------------------------------
# Stage 1: Grounded evidence_quote verifier
# ---------------------------------------------------------------------------


def test_evidence_verifier_fails_misattributed_url_missing_figure(tmp_path: Path) -> None:
    """Episode 1 historical bug: personal auto 55% claim attributed to commercial auto article."""
    from engine.research.verifier import EvidenceVerificationError, verify_dossier_evidence

    url = "https://riskandinsurance.com/commercial-auto-underwriting-results/"
    commercial_html = (
        "<html><body><article>"
        "<h1>Commercial Auto Underwriting Results</h1>"
        "<p>U.S. commercial auto insurers posted $4.9 billion in underwriting losses in 2024.</p>"
        "<p>The average loss per commercial auto claim rose to $31,537 in 2025.</p>"
        "</article></body></html>"
    )
    facts = FactGraph(
        topic="Auto Insurance",
        hook_thesis="Auto insurance climbed 52.6%.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="fact_1",
                claim="Personal auto insurance rates climbed 55% between February 2020 and late 2025.",
                value="55",
                unit="percent",
                source_name="Risk & Insurance",
                source_url=url,
                dataset_or_date="2020-2025",
                verified_by_code=False,
            )
        ],
    )

    def fake_fetcher(u: str) -> tuple[int, str]:
        assert u == url
        return 200, commercial_html

    with pytest.raises(EvidenceVerificationError) as exc_info:
        verify_dossier_evidence(
            facts,
            sources_dir=tmp_path / "_sources",
            fetcher=fake_fetcher,
            fail_fast=True,
        )

    msg = str(exc_info.value)
    assert "fact_1" in msg
    assert url in msg
    assert "_sources" in msg


def test_evidence_verifier_rejects_non_verbatim_llm_quote(tmp_path: Path) -> None:
    """An LLM-returned quote that is not a verbatim substring of the page must FAIL."""
    from engine.research.verifier import EvidenceVerificationError, verify_dossier_evidence

    url = "https://example.org/industry-report"
    page_html = (
        "<html><body><article>"
        "<p>Industry analysts noted elevated claim severity across coastal regions throughout the year.</p>"
        "<p>Carriers adjusted underwriting appetite as material costs stabilized in the fourth quarter.</p>"
        "</article></body></html>"
    )

    class HallucinatingFastLLM(LLMProvider):
        name = "mock_fast"
        last_model_used = "gemini-3.5-flash-lite"

        def __init__(self) -> None:
            self.calls = 0

        def complete_json(self, system_prompt, user_prompt, schema):
            self.calls += 1
            return schema.model_validate(
                {
                    "quote": "Industry analysts reported average rates jumped 38.4% in 2024.",
                }
            )

    facts = FactGraph(
        topic="Coastal Insurance",
        hook_thesis="Rates rose.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f_coastal",
                claim="Average rates jumped 38.4% in 2024.",
                value="38.4",
                unit="percent",
                source_name="Industry Report",
                source_url=url,
                verified_by_code=False,
            )
        ],
    )
    mock_llm = HallucinatingFastLLM()

    with pytest.raises(EvidenceVerificationError) as exc_info:
        verify_dossier_evidence(
            facts,
            sources_dir=tmp_path / "_sources",
            llm=mock_llm,
            fetcher=lambda _u: (200, page_html),
            fail_fast=True,
        )

    assert mock_llm.calls >= 1
    assert "f_coastal" in str(exc_info.value)


def test_evidence_verifier_fails_on_403_and_paywall_and_accepts_local_snapshot(tmp_path: Path) -> None:
    """Blocked fetches (403 / Cloudflare interstitial) fail loudly; local _sources/ snapshot passes."""
    from engine.research.verifier import EvidenceVerificationError, verify_dossier_evidence

    url = "https://paywalled.example.com/report-2025"
    sources_dir = tmp_path / "_sources"
    facts = FactGraph(
        topic="Repair Costs",
        hook_thesis="Repairs surged.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f_radar",
                claim="Front radar sensor replacement adds $1,540 in calibration costs.",
                value="1540",
                unit="USD",
                source_name="AAA Newsroom",
                source_url=url,
                verified_by_code=False,
            )
        ],
        mechanisms=[
            MechanismNode(
                id="m_total_loss",
                title="Total Loss Frequency Peak",
                summary="Total loss frequency hit a record high as ADAS costs rose.",
                named_entities=["CCC Intelligent Solutions"],
                key_stat="23.1% total loss frequency",
                source_name="CCC Intelligent Solutions",
                source_url=url,
            )
        ],
    )

    # 1. HTTP 403 must fail loudly with actionable error
    with pytest.raises(EvidenceVerificationError) as exc_403:
        verify_dossier_evidence(
            facts,
            sources_dir=sources_dir,
            fetcher=lambda _u: (403, "<html><body>403 Forbidden</body></html>"),
            fail_fast=True,
        )
    assert "403" in str(exc_403.value)
    assert "_sources" in str(exc_403.value)

    # 2. Bot/Cloudflare interstitial on 200 OK must also fail loudly
    cf_html = (
        "<html><head><title>Just a moment...</title></head>"
        "<body>Enable JavaScript and cookies to continue</body></html>"
    )
    with pytest.raises(EvidenceVerificationError) as exc_cf:
        verify_dossier_evidence(
            facts,
            sources_dir=sources_dir,
            fetcher=lambda _u: (200, cf_html),
            fail_fast=True,
        )
    assert "blocked" in str(exc_cf.value).lower() or "interstitial" in str(exc_cf.value).lower()

    # 3. Dropping local snapshots in _sources/ resolves offline without any HTTP fetch
    sources_dir.mkdir(parents=True, exist_ok=True)
    (sources_dir / "f_radar.html").write_text(
        "<html><body><p>AAA found front radar sensor replacement adds $1,540 in calibration costs.</p></body></html>",
        encoding="utf-8",
    )
    (sources_dir / "m_total_loss.txt").write_text(
        "CCC Intelligent Solutions reported total loss frequency reached a record 23.1% across all collision claims.",
        encoding="utf-8",
    )

    fetch_calls: list[str] = []

    def should_not_fetch(u: str) -> tuple[int, str]:
        fetch_calls.append(u)
        return 500, ""

    updated, report = verify_dossier_evidence(
        facts,
        sources_dir=sources_dir,
        fetcher=should_not_fetch,
        fail_fast=True,
    )
    assert fetch_calls == []
    assert report.ok
    assert "$1,540" in updated.facts[0].evidence_quote
    assert "23.1%" in updated.mechanisms[0].evidence_quote


def test_evidence_verifier_caches_single_fetch_per_url_and_skips_code_verified(tmp_path: Path) -> None:
    """Fetch each unique source_url once, persist cache across re-runs, and skip verified_by_code=True."""
    from engine.research.verifier import verify_dossier_evidence

    shared_url = "https://newsroom.aaa.com/2023/12/adas-repair-costs/"
    html = (
        "<html><head><style>.x{color:red}</style><script>var n=9999;</script></head>"
        "<body><article>"
        "<p>AAA found front radar components average $1,540 in a minor front collision.</p>"
        "<p>Side mirror blind-spot camera components average $1,067, or 70.8% of total mirror repair.</p>"
        "<p>Overall ADAS calibration adds up to 37.6% of total crash repair costs.</p>"
        "</article></body></html>"
    )
    facts = FactGraph(
        topic="Auto Repair",
        hook_thesis="Repair CPI jumped 54%.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f_bls_cpi",
                claim="Repair CPI rose +54.0% from 2019 to 2026",
                value="+54.0%",
                unit="%",
                source_name="FRED",
                source_url="https://fred.stlouisfed.org/series/CUSR0000SETD",
                verified_by_code=True,
            ),
            FactItem(
                id="f_front",
                claim="Front radar components average $1,540.",
                value="1540",
                unit="USD",
                source_name="AAA Newsroom",
                source_url=shared_url,
                verified_by_code=False,
            ),
            FactItem(
                id="f_mirror",
                claim="Side mirror blind-spot camera components average $1,067.",
                value="1067",
                unit="USD",
                source_name="AAA Newsroom",
                source_url=shared_url,
                verified_by_code=False,
            ),
        ],
        mechanisms=[
            MechanismNode(
                id="m_adas",
                title="ADAS Calibration Share",
                summary="ADAS adds up to 37.6% of total crash repair costs.",
                named_entities=["AAA"],
                key_stat="37.6% of total crash repair costs",
                source_name="AAA Newsroom",
                source_url=shared_url,
            )
        ],
    )

    fetched: list[str] = []

    def counting_fetcher(u: str) -> tuple[int, str]:
        fetched.append(u)
        return 200, html

    sources_dir = tmp_path / "_sources"
    updated, report = verify_dossier_evidence(
        facts,
        sources_dir=sources_dir,
        fetcher=counting_fetcher,
        fail_fast=True,
    )
    assert fetched == [shared_url]
    assert report.ok
    assert updated.facts[0].evidence_quote == ""  # verified_by_code=True untouched
    assert "$1,540" in updated.facts[1].evidence_quote
    assert "$1,067" in updated.facts[2].evidence_quote
    assert "37.6%" in updated.mechanisms[0].evidence_quote

    # Re-run against the same sources_dir: zero network fetches
    fetched_rerun: list[str] = []
    updated2, report2 = verify_dossier_evidence(
        facts,
        sources_dir=sources_dir,
        fetcher=lambda u: (fetched_rerun.append(u) or (500, "")),  # type: ignore[func-returns-value]
        fail_fast=True,
    )
    assert fetched_rerun == []
    assert report2.ok
    assert updated2.facts[1].evidence_quote == updated.facts[1].evidence_quote


def test_linter_enforces_evidence_quote_on_live_grounded_dossier() -> None:
    """Manual edits to a live_grounded dossier without evidence_quote fail validate-script lint."""
    ch = _macro_channel()
    sb = Storyboard(
        run_id="ev_gate",
        title="Why Repairs Doubled",
        topic="Auto Repair",
        channel_profile=ch,
        thumbnail_spec=ThumbnailSpec(headline="THE HIDDEN COST", stat_badge="+54%", subtext="Repair inflation"),
        beats=[
            Beat(
                id="b01_hook",
                act="hook",
                shot_type=ShotType.MEDIA_OR_3D_HERO,
                narration="Repair bills climbed steadily over five years.",
                visual_component=VisualComponentType.MEDIA_OR_3D_HERO,
                headline="Repair Bills Climbed",
                source_name="AAA Newsroom",
            )
        ],
    )
    unquoted_live = FactGraph(
        topic="Auto Repair",
        hook_thesis="Repairs rose.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f_manual_edit",
                claim="Front radar costs $1,540.",
                value="1540",
                unit="USD",
                source_name="AAA Newsroom",
                source_url="https://newsroom.aaa.com/2023/12/adas/",
                verified_by_code=False,
                evidence_quote="",
            )
        ],
    )
    with pytest.raises(HardLintError) as exc_info:
        lint_storyboard_hard(sb, facts=unquoted_live, fail_fast=True, check_provenance=True)
    assert "f_manual_edit" in str(exc_info.value)
    assert "evidence_quote" in str(exc_info.value)

    # Demo dossiers skip the live evidence_quote requirement
    demo_facts = unquoted_live.model_copy(update={"research_mode": "demo"})
    assert lint_storyboard_hard(sb, facts=demo_facts, fail_fast=False, check_provenance=True) == []


# ---------------------------------------------------------------------------
# Stage 2: YPP & packaging pre-flight gates + golden Episode 1 evals
# ---------------------------------------------------------------------------


def _make_beat(
    idx: int,
    shot: ShotType,
    comp: VisualComponentType | None = None,
    *,
    custom_component: str = "",
    visual: str = "",
    source_name: str = "U.S. Bureau of Labor Statistics (BLS)",
) -> Beat:
    resolved_comp = comp or {
        ShotType.DATA_CHART: VisualComponentType.MULTI_SERIES_CHART,
        ShotType.STAT_CALLOUT: VisualComponentType.STAT_CALLOUT,
        ShotType.EDITORIAL_CLIPPING: VisualComponentType.EDITORIAL_CLIPPING,
        ShotType.MEDIA_OR_3D_HERO: (
            VisualComponentType.CUSTOM_SCENE if custom_component else VisualComponentType.MEDIA_OR_3D_HERO
        ),
    }[shot]
    payload = {"custom_component": custom_component} if custom_component else {}
    return Beat(
        id=f"b{idx:02d}",
        act="hook" if idx == 1 else ("payoff" if idx >= 30 else "act1"),
        shot_type=shot,
        narration="This segment traces the structural shift in carrier underwriting costs.",
        visual_component=resolved_comp,
        headline=f"Beat {idx} Headline",
        source_name=source_name,
        visual=visual,
        data_payload=payload,
    )


def _clean_ep1_storyboard() -> Storyboard:
    """Episode 1's clean final structural profile: <=8 active clippings, no stat clusters, >=2 custom scenes, clean titles/thumbs."""
    ch = _macro_channel()
    beats: list[Beat] = []
    # 30 beats total: 6 active clippings (+2 hold), 4 spread-out stat cards, 5 data charts, 9 heroes, 4 custom scenes
    layout: list[tuple[ShotType, str, str]] = [
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.DATA_CHART, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "AdasRepairBreakdown", ""),
        (ShotType.STAT_CALLOUT, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.DATA_CHART, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", "hold"),  # held line: no new clipping shown
        (ShotType.MEDIA_OR_3D_HERO, "AcvThresholdRule", ""),
        (ShotType.STAT_CALLOUT, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.DATA_CHART, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "TotalLossScissors", ""),
        (ShotType.STAT_CALLOUT, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.DATA_CHART, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "CourtroomExcessGap", ""),
        (ShotType.EDITORIAL_CLIPPING, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.STAT_CALLOUT, "", ""),
        (ShotType.DATA_CHART, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", ""),
        (ShotType.EDITORIAL_CLIPPING, "", "hold"),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
        (ShotType.MEDIA_OR_3D_HERO, "", ""),
    ]
    for i, (shot, custom_name, vis) in enumerate(layout, start=1):
        beats.append(_make_beat(i, shot, custom_component=custom_name, visual=vis))

    return Storyboard(
        run_id="ep1_clean_eval",
        title="Why Your Car Insurance Surged 52.6% (Even If You Never Crashed)",
        topic="Why US Auto Insurance Premiums Surged Since 2020",
        channel_profile=ch,
        thumbnail_spec=ThumbnailSpec(
            headline="THE HIDDEN BILL",
            stat_badge="+52.6%",
            subtext="Motor Vehicle Insurance CPI (2019–2026)",
        ),
        thumbnail_concepts=[
            ThumbnailConcept(
                concept_name="Slot A",
                focal_visual="Hand-inked cutaway bumper illustration on warm paper #F4F1EA.",
                text_overlay="TOTALED FOR THIS?",
                curiosity_gap="Shows how a minor tap triggers a write-off.",
                why_it_works="Zero overlap with title.",
            ),
            ThumbnailConcept(
                concept_name="Slot B",
                focal_visual="Editorial courtroom gavel and ledger on warm paper #F4F1EA.",
                text_overlay="WHO YOU'RE PAYING",
                curiosity_gap="Points to hidden commercial liability spillover.",
                why_it_works="Complements title without repeating 52.6%.",
            ),
            ThumbnailConcept(
                concept_name="Slot C",
                focal_visual="Archival ink divergence chart on warm paper #F4F1EA.",
                text_overlay="WHY IT STUCK",
                curiosity_gap="Explains the permanent cost floor.",
                why_it_works="Clean 3-word curiosity hook.",
            ),
        ],
        beats=beats,
    )


def test_preflight_fails_21_clipping_cut() -> None:
    """Episode 1 R3 historical bug: 21 editorial_clipping beats must fail the <=8 cap."""
    ch = _macro_channel()
    beats: list[Beat] = []
    # 50 beats: 21 clippings (42%, under 45% share cap!), 15 heroes, 10 charts, 4 custom scenes
    idx = 1
    for i in range(21):
        beats.append(_make_beat(idx, ShotType.EDITORIAL_CLIPPING))
        idx += 1
        if i < 15:
            beats.append(_make_beat(idx, ShotType.MEDIA_OR_3D_HERO))
            idx += 1
        if i < 10:
            beats.append(_make_beat(idx, ShotType.DATA_CHART))
            idx += 1
    for j in range(4):
        beats.append(_make_beat(idx, ShotType.MEDIA_OR_3D_HERO, custom_component=f"Scene{j}"))
        idx += 1

    sb = Storyboard(
        run_id="r3_clippings",
        title="Why Premiums Climbed 52.6%",
        topic="Auto Insurance",
        channel_profile=ch,
        thumbnail_spec=ThumbnailSpec(headline="THE HIDDEN BILL", stat_badge="+52.6%", subtext="CPI 2019–2026"),
        beats=beats,
    )
    with pytest.raises(HardLintError) as exc_info:
        lint_storyboard_hard(sb, facts=None, fail_fast=True, check_provenance=False)
    msg = str(exc_info.value).lower()
    assert "editorial_clipping" in msg
    assert "21" in msg and "8" in msg


def test_preflight_fails_4_stat_cards_in_5_beat_cluster() -> None:
    """Episode 1 R1 historical bug: 4 stat_callout beats inside a 5-beat window must FAIL."""
    sb = _clean_ep1_storyboard()
    beats = list(sb.beats)
    # Create a 4-in-5 stat_callout cluster at indices 10..14
    for pos in (10, 11, 13, 14):
        beats[pos] = _make_beat(pos + 1, ShotType.STAT_CALLOUT)
    clustered = sb.model_copy(update={"beats": beats})

    with pytest.raises(HardLintError) as exc_info:
        lint_storyboard_hard(clustered, facts=None, fail_fast=True, check_provenance=False)
    msg = str(exc_info.value).lower()
    assert "stat_callout" in msg or "stat card" in msg
    assert "window" in msg or "cluster" in msg


def test_preflight_fails_below_custom_scene_floor() -> None:
    """Episode with fewer distinct custom scenes than visual_grammar.custom_scenes_per_episode floor fails."""
    sb = _clean_ep1_storyboard()
    # Strip all custom scenes down to 1 (channel YAML macro_signal requires "2-4" -> floor 2)
    stripped_beats = [
        b.model_copy(update={"visual_component": VisualComponentType.MEDIA_OR_3D_HERO, "data_payload": {}})
        if b.data_payload.get("custom_component") and b.data_payload.get("custom_component") != "AdasRepairBreakdown"
        else b
        for b in sb.beats
    ]
    low_custom = sb.model_copy(update={"beats": stripped_beats})

    with pytest.raises(HardLintError) as exc_info:
        lint_storyboard_hard(low_custom, facts=None, fail_fast=True, check_provenance=False)
    msg = str(exc_info.value).lower()
    assert "custom" in msg and "2" in msg


def test_preflight_fails_title_and_thumbnail_duplication() -> None:
    """Episode 1 historical bug: title & thumbnail_concepts repeating the same figure or >60% words must FAIL."""
    sb = _clean_ep1_storyboard()

    # 1. Same percentage figure repeated in title and thumbnail text_overlay
    dup_num_sb = sb.model_copy(
        update={
            "thumbnail_concepts": [
                ThumbnailConcept(
                    concept_name="Duplicate Stat",
                    focal_visual="Editorial policy notice on warm paper #F4F1EA.",
                    text_overlay="RATES UP 52.6%",
                    curiosity_gap="Test",
                    why_it_works="Test",
                )
            ]
        }
    )
    with pytest.raises(HardLintError) as exc_num:
        lint_storyboard_hard(dup_num_sb, facts=None, fail_fast=True, check_provenance=False)
    assert "52.6" in str(exc_num.value)

    # 2. >60% content-word overlap with title
    dup_words_sb = sb.model_copy(
        update={
            "thumbnail_concepts": [
                ThumbnailConcept(
                    concept_name="Duplicate Words",
                    focal_visual="Editorial policy notice on warm paper #F4F1EA.",
                    text_overlay="CAR INSURANCE SURGED",
                    curiosity_gap="Test",
                    why_it_works="Test",
                )
            ]
        }
    )
    with pytest.raises(HardLintError) as exc_words:
        lint_storyboard_hard(dup_words_sb, facts=None, fail_fast=True, check_provenance=False)
    assert "overlap" in str(exc_words.value).lower()


def test_preflight_passes_clean_episode1_structure() -> None:
    """Episode 1's clean final structure (<=8 active clippings, spread stat cards, 4 custom scenes, clean thumbs, quoted live dossier) PASSES."""
    sb = _clean_ep1_storyboard()
    facts = FactGraph(
        topic=sb.topic,
        hook_thesis="Motor Vehicle Insurance CPI climbed 52.6% from 2019 to 2026.",
        research_mode="live_grounded",
        facts=[
            FactItem(
                id="f_bls",
                claim="Motor Vehicle Insurance CPI rose +52.6% from 2019 to 2026",
                value="+52.6%",
                unit="%",
                source_name="U.S. Bureau of Labor Statistics (BLS)",
                source_url="https://data.bls.gov/timeseries/CUSR0000SETE",
                verified_by_code=True,
            ),
            FactItem(
                id="f_aaa",
                claim="Front radar sensor damage adds $1,540 in ADAS repair costs.",
                value="1540",
                unit="USD",
                source_name="AAA Newsroom",
                source_url="https://newsroom.aaa.com/2023/12/fixing-advanced-vehicle-systems/",
                verified_by_code=False,
                evidence_quote="AAA found front radar sensor damage adds $1,540 in ADAS repair and calibration costs.",
            ),
        ],
        mechanisms=[
            MechanismNode(
                id="mech_2",
                title="Total Loss Frequency Peak",
                summary="Total loss frequency hit 23.1%.",
                named_entities=["CCC Intelligent Solutions"],
                key_stat="23.1% total loss frequency",
                source_name="CCC Intelligent Solutions",
                source_url="https://ir.cccis.com/news-releases/ccc-crash-course-2026",
                evidence_quote="Total loss frequency reached a historic high of 23.1%.",
            )
        ],
        verified_numbers={"primary_pct": "+52.6%"},
    )
    errs = lint_storyboard_hard(sb, facts=facts, fail_fast=False, check_provenance=True)
    assert errs == []
