import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { ChannelTheme } from "../types";

const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };

/**
 * Intro sting after the hook: channel name set in type, a rule drawn under it, the episode title.
 * Music only (the narration track is silent here). Covers the beat beneath it, on warm paper.
 */
export const IntroSting: React.FC<{ theme: ChannelTheme; channelName: string; title: string }> = ({
  theme,
  channelName,
  title,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const enter = interpolate(frame, [0, 10], [0, 1], clamp);
  const leave = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], clamp);
  const rule = interpolate(frame, [6, 30], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const titleIn = interpolate(frame, [16, 32], [0, 1], clamp);
  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        opacity: Math.min(enter, leave),
        justifyContent: "center",
        alignItems: "center",
        flexDirection: "column",
      }}
    >
      <div
        style={{
          fontFamily: FONTS.serif,
          fontSize: 132,
          fontWeight: 700,
          letterSpacing: -3,
          color: theme.ink,
          transform: `translateY(${(1 - enter) * 14}px)`,
        }}
      >
        {channelName}
      </div>
      <div style={{ width: 620 * rule, height: 4, backgroundColor: theme.danger, margin: "26px 0 30px 0" }} />
      <div
        style={{
          fontFamily: FONTS.sans,
          fontSize: 34,
          fontWeight: 600,
          letterSpacing: 0.4,
          color: theme.muted,
          opacity: titleIn,
          maxWidth: 1300,
          textAlign: "center",
          lineHeight: 1.25,
        }}
      >
        {title}
      </div>
    </AbsoluteFill>
  );
};

/**
 * End card: a small line at the top left and clean paper below, where YouTube places its
 * end-screen elements (video / subscribe), so nothing drawn here sits under them.
 */
export const OutroCard: React.FC<{ theme: ChannelTheme; channelName: string; line: string }> = ({
  theme,
  channelName,
  line,
}) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 14], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: theme.bg, opacity: enter, padding: "86px 120px" }}>
      <div style={{ fontFamily: FONTS.serif, fontSize: 64, fontWeight: 700, letterSpacing: -1.2, color: theme.ink }}>
        {channelName}
      </div>
      <div style={{ width: 260, height: 3, backgroundColor: theme.danger, margin: "20px 0 22px 0" }} />
      {line ? (
        <div style={{ fontFamily: FONTS.sans, fontSize: 30, fontWeight: 500, color: theme.muted, maxWidth: 1100 }}>
          {line}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
