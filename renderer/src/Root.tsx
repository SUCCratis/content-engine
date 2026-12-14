import React from "react";
import { Composition } from "remotion";
import { MainComposition } from "./MainComposition";
import { ThumbnailComposition } from "./ThumbnailComposition";
import { ThumbnailArtComposition, ThumbnailArtProps } from "./ThumbnailArtComposition";
import { ThumbnailChartComposition, ThumbnailChartProps } from "./ThumbnailChartComposition";
import {
  ChannelAvatarComposition,
  ChannelAvatarProps,
  ChannelBannerComposition,
  ChannelBannerProps,
} from "./BrandAssets";
import { StoryboardProps } from "./types";

const defaultProps: StoryboardProps = {
  run_id: "preview",
  title: "Print Editorial Preview",
  topic: "US Housing Affordability",
  fps: 30,
  total_frames: 180,
  audio_file: "",
  speech_intervals: [],
  channel_profile: {
    slug: "macro_signal",
    name: "Macro Signal",
    tagline: "Follow the hidden money behind the headlines.",
    editorial_lens: "Print-editorial macroeconomics.",
    tone: "Analytical",
    target_audience: "Tier-1 adults",
    theme: {
      preset: "print_editorial",
      bg: "#F4F1EA",
      surface: "#EAE4D7",
      ink: "#1A1918",
      muted: "#6B665E",
      rule: "#CFC8B8",
      positive: "#1B6B46",
      danger: "#C62E24",
      warning: "#B87314",
      highlight: "#1D4ED8",
      font_serif: "Newsreader",
      font_sans: "DM Sans",
      font_mono: "IBM Plex Mono",
      paper_grain: true,
    },
    audio: {
      edge_voice: "en-US-AndrewNeural",
      elevenlabs_voice_id: "pNInz6obpgDQGcFmaJgB",
      rate: "+2%",
      music_track_path: "",
      music_duck_volume: 0.06,
      music_pause_volume: 0.16,
      sfx_intensity: 0.15,
      cue_lead_ms: -150,
    },
  },
  thumbnail_spec: {
    headline: "THE PAYMENT FREEZE",
    stat_badge: "+108.5% MONTHLY P&I",
    subtext: "Mortgage payments vs. household wages (2019–2025)",
    source_line: "Source: FRED MSPUS & Freddie Mac PMMS",
    chart_labels: ["2019", "2020", "2021", "2022", "2023", "2024", "2025"],
    chart_values: [1219, 1152, 1332, 1975, 2236, 2245, 2542],
    start_label: "2019: $1,219",
    end_label: "2025: $2,542",
    semantic_tone: "danger",
  },
  beats: [
    {
      id: "b1_hook",
      act: "hook",
      chapter_label: "01 / THE REAL BILL",
      narration:
        "Median U.S. home prices climbed fifty-four percent since 2019. Over those six years, monthly mortgage payments jumped one hundred eight percent.",
      visual_component: "EditorialHook",
      headline: "Sticker prices rose. Monthly payments doubled.",
      sublabel: "U.S. single-family housing affordability, 2019–2025",
      source_line: "Source: FRED MSPUS & Freddie Mac PMMS",
      data_payload: {
        kicker: "HOUSING AFFORDABILITY BRIEF",
        baseline_label: "Median Home Price (2019–2025)",
        baseline_stat: "+54.0%",
        baseline_tone: "warning",
        reveal_label: "Monthly Mortgage Payment (P&I)",
        reveal_stat: "+108.5%",
        reveal_tone: "danger",
      },
      cues: [
        {
          id: "c1_price",
          stage: 1,
          trigger_phrase: "fifty-four percent",
          lead_ms: -150,
          action: "show_baseline",
          sfx_cue: "tick",
          resolved_frame: 40,
          matched_word: "fifty-four",
          match_status: "matched",
        },
        {
          id: "c1_shock",
          stage: 2,
          trigger_phrase: "one hundred eight",
          lead_ms: -150,
          action: "reveal_shock",
          sfx_cue: "impact",
          resolved_frame: 115,
          matched_word: "one",
          match_status: "matched",
        },
      ],
      pause_after_ms: 480,
      start_frame: 0,
      duration_frames: 180,
      words: [],
    },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MainVideo"
        component={MainComposition}
        durationInFrames={defaultProps.total_frames}
        fps={defaultProps.fps}
        width={1920}
        height={1080}
        defaultProps={defaultProps}
        calculateMetadata={({ props }) => ({
          durationInFrames: Math.max(30, Number(props.total_frames) || 180),
          fps: Number(props.fps) || 30,
        })}
      />
      <Composition
        id="Thumbnail"
        component={ThumbnailComposition}
        durationInFrames={1}
        fps={30}
        width={1280}
        height={720}
        defaultProps={defaultProps}
      />
      <Composition
        id="ThumbnailArt"
        component={ThumbnailArtComposition}
        durationInFrames={1}
        fps={30}
        width={1280}
        height={720}
        defaultProps={
          {
            theme: defaultProps.channel_profile.theme,
            art_src: "",
            text: "PREVIEW 12.3%",
            tone: "danger",
            text_side: "left",
            font_family: "sans",
            show_border: true,
          } as ThumbnailArtProps
        }
      />
      <Composition
        id="ThumbnailChart"
        component={ThumbnailChartComposition}
        durationInFrames={1}
        fps={30}
        width={1280}
        height={720}
        defaultProps={
          {
            theme: defaultProps.channel_profile.theme,
            text: "WHY IT STUCK",
            kicker: "2019–2026",
            tone: "danger",
            labels: ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"],
            primary_values: [100, 95.4, 99.0, 106.8, 125.4, 147.7, 156.3, 152.6],
            secondary_values: [100, 101.3, 106.0, 114.5, 119.2, 122.7, 125.9, 130.0],
            primary_tag: "PRIMARY",
            secondary_tag: "BASELINE",
            primary_callout: "+52.6%",
            secondary_callout: "+30.0%",
            show_border: true,
          } as ThumbnailChartProps
        }
      />
      <Composition
        id="ChannelAvatar"
        component={ChannelAvatarComposition}
        durationInFrames={1}
        fps={30}
        width={800}
        height={800}
        defaultProps={
          {
            theme: defaultProps.channel_profile.theme,
            monogram: "EB",
          } as ChannelAvatarProps
        }
      />
      <Composition
        id="ChannelBanner"
        component={ChannelBannerComposition}
        durationInFrames={1}
        fps={30}
        width={2560}
        height={1440}
        defaultProps={
          {
            theme: defaultProps.channel_profile.theme,
            channel_name: "Editorial Brief",
            tagline: "Every figure on screen names its source.",
            colophon: "PRIMARY-SOURCE DATA · VERIFIED SERIES",
          } as ChannelBannerProps
        }
      />
    </>
  );
};
