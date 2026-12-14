export type VisualComponentType =
  | "EditorialHook"
  | "StatCallout"
  | "MultiSeriesChart"
  | "RankedBarBreakdown"
  | "SplitLedgerComparison"
  | "EditorialClipping"
  | "MediaOr3DHero"
  | "EditorialArtifact"
  | "CustomScene";

export type ShotType =
  | "data_chart"
  | "stat_callout"
  | "editorial_clipping"
  | "media_or_3d_hero";

export type SfxCue =
  | "whoosh"
  | "pop"
  | "tick"
  | "riser"
  | "impact"
  | "paper_slide"
  | "soft_click"
  | "thud";

export type SemanticTone =
  | "positive"
  | "danger"
  | "warning"
  | "neutral"
  | "muted"
  | "highlight";

export interface ChannelTheme {
  preset: "print_editorial" | "terminal_dark";
  bg: string;
  surface: string;
  ink: string;
  muted: string;
  rule: string;
  positive: string;
  danger: string;
  warning: string;
  highlight: string;
  font_serif: string;
  font_sans: string;
  font_mono: string;
  paper_grain: boolean;
}

export interface ChannelAudio {
  edge_voice: string;
  elevenlabs_voice_id: string;
  rate: string;
  music_track_path: string;
  music_duck_volume: number;
  music_pause_volume: number;
  sfx_intensity: number;
  cue_lead_ms: number;
}

export interface ChannelProfile {
  slug: string;
  name: string;
  tagline: string;
  editorial_lens: string;
  tone: string;
  target_audience: string;
  theme: ChannelTheme;
  audio: ChannelAudio;
  bookends?: { intro_seconds: number; outro_seconds: number; outro_line: string; min_runtime_seconds: number };
}

export interface WordTiming {
  word: string;
  start_ms: number;
  end_ms: number;
  start_frame: number;
  end_frame: number;
}

export interface CueSpec {
  id: string;
  stage: number;
  trigger_phrase: string;
  sentence_index?: number | null;
  word_index_hint?: number | null;
  lead_ms: number;
  action: string;
  sfx_cue?: SfxCue | null;
  resolved_frame?: number | null;
  matched_word?: string | null;
  match_status: "pending" | "matched" | "fallback";
}

export interface Beat {
  id: string;
  act: "hook" | "act1" | "act2" | "act3" | "payoff";
  chapter_label: string;
  shot_type?: ShotType;
  narration: string;
  visual_component: VisualComponentType;
  headline: string;
  sublabel: string;
  source_line: string;
  source_name?: string;
  source_url?: string;
  dataset_or_date?: string;
  visual_direction?: string;
  data_payload: Record<string, any>;
  cues: CueSpec[];
  pause_after_ms: number;
  start_frame: number;
  duration_frames: number;
  words: WordTiming[];
}

export interface ThumbnailSpec {
  headline: string;
  stat_badge: string;
  subtext: string;
  source_line: string;
  chart_labels: string[];
  chart_values: number[];
  start_label: string;
  end_label: string;
  semantic_tone: "danger" | "positive" | "warning";
}

export type StoryboardProps = {
  run_id: string;
  title: string;
  topic: string;
  channel_profile: ChannelProfile;
  fps: number;
  total_frames: number;
  audio_file: string;
  speech_intervals: Array<[number, number]>;
  thumbnail_spec: ThumbnailSpec;
  beats: Beat[];
  // Channel bookends, set by the audio stage (0 frames = none)
  intro_start_frame?: number;
  intro_frames?: number;
  outro_start_frame?: number;
  outro_frames?: number;
};

export interface CustomSceneProps {
  beat: Beat;
  theme: ChannelTheme;
  fonts: { serif: string; sans: string; mono: string };
  cueLocalFrame: (beat: Beat, stage: number, fallbackRatio: number) => number;
  wordLocalFrame: (
    beat: Beat,
    needle: string,
    fallbackRatio: number,
    leadFrames?: number,
    occurrence?: number
  ) => number;
  semanticColor: (theme: ChannelTheme, tone?: string) => string;
}

export function semanticColor(theme: ChannelTheme, tone?: string): string {
  switch (tone) {
    case "positive":
      return theme.positive;
    case "danger":
      return theme.danger;
    case "warning":
      return theme.warning;
    case "highlight":
      return theme.highlight;
    case "muted":
      return theme.muted;
    default:
      return theme.ink;
  }
}

export function cueLocalFrame(beat: Beat, stage: number, fallbackRatio: number): number {
  const found = (beat.cues || []).find((c) => c.stage === stage);
  if (found && typeof found.resolved_frame === "number") {
    return Math.max(0, found.resolved_frame - beat.start_frame);
  }
  return Math.round(beat.duration_frames * fallbackRatio);
}

export function wordLocalFrame(
  beat: Beat,
  needle: string,
  fallbackRatio: number,
  leadFrames = 6,
  occurrence = 0
): number {
  const clean = (s: string) => s.toLowerCase().replace(/^[^a-z0-9]+|[^a-z0-9]+$/g, "");
  const target = clean(needle);
  if (target && Array.isArray(beat.words) && beat.words.length > 0) {
    let seen = 0;
    for (const w of beat.words) {
      const token = clean(w.word || "");
      if (token === target || (target.length >= 3 && token.includes(target))) {
        if (seen === occurrence) {
          return Math.max(0, w.start_frame - beat.start_frame - leadFrames);
        }
        seen += 1;
      }
    }
  }
  return Math.round(beat.duration_frames * fallbackRatio);
}

export function formatCleanTick(val: number, unit: string): string {
  const cleanUnit = (unit || "").trim();
  const isWhole = Math.abs(val - Math.round(val)) < 1e-5;
  if (cleanUnit === "$") {
    return `$${Math.round(val).toLocaleString()}`;
  }
  if (cleanUnit === "$B") {
    return `$${isWhole ? Math.round(val) : val.toFixed(1)}B`;
  }
  if (cleanUnit === "%") {
    return `${isWhole ? Math.round(val) : val.toFixed(1)}%`;
  }
  const numStr = isWhole ? Math.round(val).toLocaleString() : val.toFixed(1);
  if (!cleanUnit) {
    return numStr;
  }
  return `${numStr} ${cleanUnit}`;
}
