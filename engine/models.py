"""Strict Pydantic v2 data contracts with per-claim provenance and documentary shotlist types."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class VisualComponentType(str, Enum):
    """Print Editorial Remotion visual primitives + escape hatches."""

    EDITORIAL_HOOK = "EditorialHook"
    STAT_CALLOUT = "StatCallout"
    MULTI_SERIES_CHART = "MultiSeriesChart"
    RANKED_BAR_BREAKDOWN = "RankedBarBreakdown"
    SPLIT_LEDGER_COMPARISON = "SplitLedgerComparison"
    EDITORIAL_CLIPPING = "EditorialClipping"
    MEDIA_OR_3D_HERO = "MediaOr3DHero"
    EDITORIAL_ARTIFACT = "EditorialArtifact"
    CUSTOM_SCENE = "CustomScene"


class ShotType(str, Enum):
    """Fine-grained 4-7s documentary shotlist archetypes."""

    DATA_CHART = "data_chart"
    STAT_CALLOUT = "stat_callout"
    EDITORIAL_CLIPPING = "editorial_clipping"
    MEDIA_OR_3D_HERO = "media_or_3d_hero"


class SfxCue(str, Enum):
    """Restrained procedural SFX cues stored under renderer/public/sfx/."""

    WHOOSH = "whoosh"
    POP = "pop"
    TICK = "tick"
    RISER = "riser"
    IMPACT = "impact"
    PAPER_SLIDE = "paper_slide"
    SOFT_CLICK = "soft_click"
    THUD = "thud"


class ChannelTheme(BaseModel):
    """Semantic editorial brand tokens applied dynamically by the Remotion renderer."""

    preset: Literal["print_editorial", "terminal_dark"] = "print_editorial"
    bg: str = "#F4F1EA"
    surface: str = "#EAE4D7"
    ink: str = "#1A1918"
    muted: str = "#6B665E"
    rule: str = "#CFC8B8"
    positive: str = "#1B6B46"
    danger: str = "#C62E24"
    warning: str = "#B87314"
    highlight: str = "#1D4ED8"
    font_serif: str = "Newsreader"
    font_sans: str = "DM Sans"
    font_mono: str = "IBM Plex Mono"
    paper_grain: bool = True


class ChannelAudio(BaseModel):
    """Narration voice, cue lead-in, and real music ducking config for a channel."""

    edge_voice: str = "en-US-AndrewNeural"
    elevenlabs_voice_id: str = "pNInz6obpgDQGcFmaJgB"
    # ElevenLabs voice_settings: lower stability = more varied delivery; style > 0 adds expression.
    elevenlabs_stability: float = 0.45
    elevenlabs_similarity: float = 0.78
    elevenlabs_style: float = 0.0
    elevenlabs_model: str = "eleven_multilingual_v2"
    # Optional crisper model for key beats: the opener, the last beat, and beats marked `Voice: key`.
    elevenlabs_key_model: str = ""
    gemini_voice: str = "Charon"
    gemini_style: str = ""
    rate: str = "+2%"
    music_track_path: str = ""
    music_duck_volume: float = 0.06
    music_pause_volume: float = 0.16
    sfx_intensity: float = 0.15
    cue_lead_ms: int = -150
    # "beat": one take per beat (cached per beat). "passage": consecutive beats of a chapter voiced as one
    # take of up to passage_max_chars, so intonation runs across sentences; switching re-voices everything.
    voice_by: Literal["beat", "passage"] = "beat"
    passage_max_chars: int = 600


class ChannelRouting(BaseModel):
    """Semantic matching rules and RPM guardrails for routing trends."""

    min_rpm: float = 10.0
    similarity_threshold: float = 0.22
    anchor_topics: list[str] = Field(default_factory=list)
    blocked_topics: list[str] = Field(default_factory=list)


class ChannelVisualGrammar(BaseModel):
    """How a channel's episodes are allowed to look, beat to beat (fed to the writer, checked by the linter)."""

    heroes_per_chapter: str = "1-3"  # illustration / Blender / custom-scene beats per chapter
    custom_scenes_per_episode: str = "2-4"  # bespoke animated diagrams the writer plans (CustomComponent)
    max_shot_share: float = 0.45  # no shot type may fill more than this share of the beats
    max_editorial_clippings: int = 8  # strict cap on active editorial_clipping cards per episode (YPP guard)
    illustration_style: str = ""  # image-model style line for `engine art`; empty = from the theme preset


class ChannelViewerReview(BaseModel):
    """Who the `engine watch` reviewer role-plays, and which channels set the bar."""

    niche: str = "general-interest"
    reference_channels: list[str] = Field(default_factory=list)


class ChannelBookends(BaseModel):
    """Intro sting, end card and runtime floor. Music only: neither adds narration (no TTS spend)."""

    intro_seconds: float = 0.0  # title sting; 0 = none
    # hook: after the beats marked act=hook; first_chapter: after the whole cold open; start: before everything
    intro_after: Literal["hook", "first_chapter", "start"] = "hook"
    outro_seconds: float = 0.0  # end card; YouTube end-screen elements need 5-20 s of it; 0 = none
    outro_line: str = ""  # small line on the end card (e.g. where the sources are)
    min_runtime_seconds: float = 0.0  # runtime floor checked at the audio stage and by post-render QA; 0 = none


class ChannelProfile(BaseModel):
    """Declarative Channel Character loaded from channels/*.yaml."""

    slug: str
    name: str
    monogram: str = ""  # optional 1-3 char avatar initials override (derived from `name` if empty)
    tagline: str
    editorial_lens: str
    tone: str
    target_audience: str
    routing: ChannelRouting
    theme: ChannelTheme = Field(default_factory=ChannelTheme)
    audio: ChannelAudio = Field(default_factory=ChannelAudio)
    viewer_review: ChannelViewerReview = Field(default_factory=ChannelViewerReview)
    visual_grammar: ChannelVisualGrammar = Field(default_factory=ChannelVisualGrammar)
    bookends: ChannelBookends = Field(default_factory=ChannelBookends)


class RawSignal(BaseModel):
    """Unscored signal collected from a live public trend source."""

    signal_id: str
    source: str
    title: str
    summary: str = ""
    url: str = ""
    raw_velocity: float = 1.0
    outlier_ratio: float = 1.0
    data_verifiability: float = 0.7
    saturation_score: float = 0.5
    tags: list[str] = Field(default_factory=list)
    collected_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class Opportunity(BaseModel):
    """Scored content opportunity evaluated on traction and view-to-pay ratio."""

    id: str
    source: str
    title: str
    angle: str
    summary: str = ""
    url: str = ""
    velocity_score: float
    outlier_ratio: float
    estimated_rpm: float
    data_verifiability: float
    saturation_score: float
    composite_score: float
    tags: list[str] = Field(default_factory=list)
    collected_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class RoutingDecision(BaseModel):
    """Outcome of routing an Opportunity against active Channel Characters."""

    opportunity_id: str
    opportunity_title: str
    status: Literal["matched_channel", "incubated", "rejected"]
    channel_slug: str | None = None
    similarity: float = 0.0
    cluster_id: str | None = None
    reason: str = ""


class MetricValue(BaseModel):
    """Strict 4-field metric separation with mandatory per-metric provenance."""

    value: float
    display_unit: str = ""
    display_text: str
    spoken_text: str
    axis_subtitle: str = ""
    source_name: str = ""
    source_url: str = ""
    dataset_or_date: str = ""


class FactItem(BaseModel):
    """Single verifiable numeric or documentary claim with per-claim provenance."""

    id: str
    claim: str
    value: float | str
    unit: str = ""
    source_name: str
    source_url: str = ""
    dataset_or_date: str = ""
    verified_by_code: bool = False
    evidence_quote: str = ""


class CitedSource(BaseModel):
    """Retrieved external web/industry source from live Search Grounding."""

    id: str
    title: str
    publisher: str
    url: str
    date: str = ""
    key_findings: list[str] = Field(default_factory=list)


class MechanismNode(BaseModel):
    """Concrete causal mechanism grounded in a specific cited source or dataset."""

    id: str
    title: str
    summary: str
    named_entities: list[str] = Field(default_factory=list)
    key_stat: str = ""
    source_name: str
    source_url: str
    dataset_or_date: str = ""
    evidence_quote: str = ""


class ChartSeries(BaseModel):
    """Structured dataset series with per-series provenance and computed CAGR/delta."""

    id: str
    title: str
    series_id: str = ""
    provider: str = ""
    x_label: str = ""
    y_label: str = ""
    unit: str = ""
    labels: list[str]
    values: list[float]
    secondary_label: str | None = None
    secondary_unit: str = ""
    secondary_values: list[float] | None = None
    threshold_label: str | None = None
    threshold_index: int | None = None
    shared_axis: bool = False
    rebased_to_100: bool = False
    axis_subtitle: str = ""
    total_pct_change: float | None = None
    cagr_pct: float | None = None
    source_name: str = ""
    source_url: str = ""
    dataset_or_date: str = ""


class FactGraph(BaseModel):
    """Format-agnostic, live-grounded research dossier with strict per-claim provenance."""

    topic: str
    hook_thesis: str
    research_mode: str = "demo"
    facts: list[FactItem]
    series: list[ChartSeries] = Field(default_factory=list)
    metrics: dict[str, MetricValue] = Field(default_factory=dict)
    mechanisms: list[MechanismNode] = Field(default_factory=list)
    cited_sources: list[CitedSource] = Field(default_factory=list)
    causal_mechanisms: list[str] = Field(default_factory=list)
    rejected_ungrounded_claims: list[str] = Field(default_factory=list)
    verified_numbers: dict[str, str] = Field(default_factory=dict)
    sources: list[dict[str, str]] = Field(default_factory=list)


class WordTiming(BaseModel):
    """Word-level audio timestamp aligned to video frames."""

    word: str
    start_ms: int
    end_ms: int
    start_frame: int = 0
    end_frame: int = 0


class CueSpec(BaseModel):
    """Word-triggered animation keyframe inside a Beat."""

    id: str
    stage: int
    trigger_phrase: str
    sentence_index: int | None = None
    word_index_hint: int | None = None
    lead_ms: int = -150
    action: str = "advance"
    sfx_cue: SfxCue | None = None
    resolved_frame: int | None = None
    matched_word: str | None = None
    match_status: Literal["pending", "matched", "fallback"] = "pending"


class ChapterOutline(BaseModel):
    """Multi-chapter documentary arc entry for 6-10 minute long-form planning."""

    chapter_num: int
    title: str
    target_seconds: int
    key_question: str
    mechanisms_covered: list[str] = Field(default_factory=list)


class ThumbnailConcept(BaseModel):
    """Curiosity-gap YouTube thumbnail concept (single focal visual + 2-4 words)."""

    concept_name: str
    focal_visual: str
    text_overlay: str
    curiosity_gap: str
    why_it_works: str


class Beat(BaseModel):
    """Fine-grained 4-7s documentary shot with its own per-claim provenance."""

    id: str
    act: Literal["hook", "act1", "act2", "act3", "payoff"]
    chapter_label: str = ""
    shot_type: ShotType = ShotType.DATA_CHART
    narration: str
    visual_component: VisualComponentType
    headline: str
    sublabel: str = ""
    source_line: str = ""
    source_name: str = ""
    source_url: str = ""
    dataset_or_date: str = ""
    visual_direction: str = ""
    data_ref: str = ""
    # Narration voice override: "" (channel default), "key" (the channel's key-beat model), or a model id.
    voice: str = ""
    # "hold": no new picture for this line; the previous beat's picture stays on screen through it.
    visual: str = ""
    target_seconds: float = 6.0
    data_payload: dict[str, Any] = Field(default_factory=dict)
    cues: list[CueSpec] = Field(default_factory=list)
    pause_after_ms: int = 250
    start_frame: int = 0
    duration_frames: int = 150
    words: list[WordTiming] = Field(default_factory=list)


CriticDimensionName = Literal[
    "Click & Hook (First 15s)",
    "Writing, Info Density & Pacing",
    "Spoken Voice & Anti-AI Phrasing",
    "Visual & Primary-Source Plan / YPP Risk",
]


class CriticDimension(BaseModel):
    """One adversarial editorial evaluation dimension with PASS/FAIL + justification."""

    dimension: CriticDimensionName
    status: Literal["PASS", "FAIL"]
    justification: str


class CriticActionItem(BaseModel):
    """Concrete prioritized beat/thumbnail revision item from the adversarial critic."""

    severity: Literal["BLOCKER", "POLISH"]
    beat_id: str
    problem: str
    exact_fix: str


class CriticReport(BaseModel):
    """Deterministic hygiene pre-flight (PASS/FAIL) + adversarial LLM editorial verdict."""

    passed: bool
    score: float = 0.0
    preflight_status: Literal["PASS", "FAIL"] = "PASS"
    verdict: Literal["SHIP", "REVISE", "SCRAP", "SKIPPED"] = "SKIPPED"
    critic_model_used: str = ""
    scorecard: list[CriticDimension] = Field(default_factory=list)
    execution_queue: list[CriticActionItem] = Field(default_factory=list)
    issues_found: list[str] = Field(default_factory=list)
    repairs_applied: list[str] = Field(default_factory=list)
    antithesis_hits: list[str] = Field(default_factory=list)
    sentence_length_stdev: float = 0.0
    fact_leaks: list[str] = Field(default_factory=list)
    lint_errors: list[str] = Field(default_factory=list)


class ThumbnailSpec(BaseModel):
    """FactGraph-locked Print Editorial thumbnail specification (1280x720)."""

    headline: str
    stat_badge: str
    subtext: str
    source_line: str = ""
    chart_labels: list[str] = Field(default_factory=list)
    chart_values: list[float] = Field(default_factory=list)
    start_label: str = ""
    end_label: str = ""
    semantic_tone: Literal["danger", "positive", "warning"] = "danger"


class Storyboard(BaseModel):
    """Complete production contract with outline, shotlist, provenance, and thumbnail concepts."""

    run_id: str
    title: str
    topic: str
    channel_profile: ChannelProfile
    writer_model_used: str = ""
    chapter_outline: list[ChapterOutline] = Field(default_factory=list)
    thumbnail_concepts: list[ThumbnailConcept] = Field(default_factory=list)
    fps: int = 30
    total_frames: int = 0
    audio_file: str = ""
    speech_intervals: list[tuple[int, int]] = Field(default_factory=list)
    # Set by the audio stage from the channel's bookends: frames held for the intro sting and end card
    # (silence in the narration, music only). intro_frames / outro_frames == 0 means none.
    intro_start_frame: int = 0
    intro_frames: int = 0
    outro_start_frame: int = 0
    outro_frames: int = 0
    thumbnail_spec: ThumbnailSpec
    beats: list[Beat]
    critic_report: CriticReport | None = None
