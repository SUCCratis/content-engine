import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { ChannelTheme } from "../types";

const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };

/**
 * Intro sting after the hook: solid opaque warm paper throughout (zero ghosting/bleed-through),
 * framed editorial masthead border, animated crimson rule, channel title, and episode headline.
 */
export const IntroSting: React.FC<{ theme: ChannelTheme; channelName: string; title: string }> = ({
  theme,
  channelName,
  title,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // Only foreground content fades in/out; the paper backdrop stays 100% opaque so nothing bleeds through.
  const enter = interpolate(frame, [0, 12], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const leave = interpolate(frame, [Math.max(12, durationInFrames - 10), durationInFrames], [1, 0], clamp);
  const contentOpacity = Math.min(enter, leave);

  const frameIn = interpolate(frame, [2, 20], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const rule = interpolate(frame, [8, 32], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const titleIn = interpolate(frame, [16, 34], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        justifyContent: "center",
        alignItems: "center",
        padding: "76px 96px",
        boxSizing: "border-box",
      }}
    >
      {/* Archival double-rule editorial frame */}
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          border: `2px solid ${theme.ink}`,
          padding: 12,
          boxSizing: "border-box",
          opacity: frameIn * leave,
          display: "flex",
        }}
      >
        <div
          style={{
            flex: 1,
            border: `1px solid ${theme.rule}`,
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            alignItems: "center",
            padding: "48px 96px",
            boxSizing: "border-box",
            opacity: contentOpacity,
          }}
        >
          {/* Editorial Signal Motif + Kicker */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 14,
              marginBottom: 24,
              opacity: enter,
            }}
          >
            <div style={{ width: 34, height: 2, backgroundColor: theme.danger }} />
            <div
              style={{
                width: 10,
                height: 10,
                backgroundColor: theme.danger,
                transform: "rotate(45deg)",
              }}
            />
            <div style={{ width: 34, height: 2, backgroundColor: theme.danger }} />
          </div>

          {/* Monumental Channel Masthead */}
          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 138,
              fontWeight: 700,
              letterSpacing: -3.2,
              color: theme.ink,
              lineHeight: 0.98,
              transform: `translateY(${(1 - enter) * 18}px)`,
            }}
          >
            {channelName}
          </div>

          {/* Animated Crimson Editorial Rule */}
          <div
            style={{
              width: 720 * rule,
              height: 4,
              backgroundColor: theme.danger,
              margin: "30px 0 34px 0",
            }}
          />

          {/* Crisp Episode Feature Title */}
          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 40,
              fontWeight: 600,
              fontStyle: "italic",
              letterSpacing: -0.4,
              color: theme.ink,
              opacity: titleIn,
              transform: `translateY(${(1 - titleIn) * 10}px)`,
              maxWidth: 1260,
              textAlign: "center",
              lineHeight: 1.24,
            }}
          >
            {title}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * End card: balanced print-editorial closing slate with archival framing and clear space in the
 * lower/right region for YouTube end-screen elements (subscribe / next video).
 */
export const OutroCard: React.FC<{ theme: ChannelTheme; channelName: string; line: string }> = ({
  theme,
  channelName,
  line,
}) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 16], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const ruleIn = interpolate(frame, [6, 30], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const lineIn = interpolate(frame, [14, 34], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        padding: "76px 96px",
        boxSizing: "border-box",
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          border: `2px solid ${theme.ink}`,
          padding: 12,
          boxSizing: "border-box",
          display: "flex",
          opacity: enter,
        }}
      >
        <div
          style={{
            flex: 1,
            border: `1px solid ${theme.rule}`,
            padding: "64px 80px",
            boxSizing: "border-box",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          {/* Top-left masthead lockup (leaves lower/right clear for YouTube end-screen cards) */}
          <div style={{ maxWidth: 1080 }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                marginBottom: 20,
              }}
            >
              <div style={{ width: 28, height: 2, backgroundColor: theme.danger }} />
              <div
                style={{
                  width: 9,
                  height: 9,
                  backgroundColor: theme.danger,
                  transform: "rotate(45deg)",
                }}
              />
              <div style={{ width: 28, height: 2, backgroundColor: theme.danger }} />
            </div>

            <div
              style={{
                fontFamily: FONTS.serif,
                fontSize: 92,
                fontWeight: 700,
                letterSpacing: -2.2,
                color: theme.ink,
                lineHeight: 1.02,
                transform: `translateY(${(1 - enter) * 14}px)`,
              }}
            >
              {channelName}
            </div>

            <div
              style={{
                width: 420 * ruleIn,
                height: 4,
                backgroundColor: theme.danger,
                margin: "24px 0 26px 0",
              }}
            />

            {line ? (
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 34,
                  fontWeight: 500,
                  fontStyle: "italic",
                  color: theme.ink,
                  maxWidth: 960,
                  lineHeight: 1.3,
                  opacity: lineIn,
                  transform: `translateY(${(1 - lineIn) * 8}px)`,
                }}
              >
                {line}
              </div>
            ) : null}
          </div>

          {/* Subtle bottom-left editorial colophon hairline (stays clear of YouTube end-screen slots) */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 18,
              maxWidth: 520,
              paddingTop: 18,
              borderTop: `1px solid ${theme.rule}`,
              opacity: lineIn,
            }}
          >
            <div style={{ width: 28, height: 3, backgroundColor: theme.ink }} />
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 18,
                fontWeight: 600,
                letterSpacing: 1.1,
                textTransform: "uppercase",
                color: theme.muted,
              }}
            >
              Primary-source data · Verified series
            </span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
