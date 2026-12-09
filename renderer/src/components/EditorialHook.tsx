import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

/**
 * Single-focus dramatic Print Editorial opener (distinct from SplitLedgerComparison).
 * Zero domain-specific loading text; punchline stat stays hidden until exact reveal cue fires.
 */
export const EditorialHook: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stage1Frame = cueLocalFrame(beat, 1, 0.25);
  const stage2Frame = cueLocalFrame(beat, 2, 0.68);

  const ruleWidth = interpolate(frame, [0, 16], [16, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const headIn = spring({ frame: frame + 8, fps, config: { damping: 18, stiffness: 120 } });
  const drift = interpolate(frame, [0, beat.duration_frames], [0, -6], {
    extrapolateRight: "clamp",
  });

  const ctxProgress =
    frame >= stage1Frame
      ? spring({ frame: frame - stage1Frame, fps, config: { damping: 16, stiffness: 125 } })
      : 0;

  const shockProgress =
    frame >= stage2Frame
      ? spring({ frame: frame - stage2Frame, fps, config: { damping: 14, stiffness: 140 } })
      : 0;

  const kicker = beat.data_payload?.kicker || "DATA BRIEF";
  const contextLabel =
    beat.data_payload?.context_label || beat.data_payload?.baseline_label || "";
  const contextStat =
    beat.data_payload?.context_stat || beat.data_payload?.baseline_stat || "";
  const contextColor = semanticColor(
    theme,
    beat.data_payload?.context_tone || beat.data_payload?.baseline_tone || "warning"
  );

  const revealLabel = beat.data_payload?.reveal_label || "";
  const revealStat = beat.data_payload?.reveal_stat || "";
  const revealColor = semanticColor(theme, beat.data_payload?.reveal_tone || "danger");

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        padding: "68px 96px 60px 96px",
        boxSizing: "border-box",
        transform: `translateY(${drift}px)`,
      }}
    >
      {/* Top Kicker + Full-Width Newsreader Headline */}
      <div style={{ opacity: headIn, transform: `translateY(${(1 - headIn) * 14}px)` }}>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 19,
            fontWeight: 700,
            letterSpacing: 2.2,
            color: theme.danger,
            textTransform: "uppercase",
            marginBottom: 16,
          }}
        >
          {kicker}
        </div>
        <div
          style={{
            fontFamily: FONTS.serif,
            fontSize: 84,
            fontWeight: 700,
            lineHeight: 1.04,
            letterSpacing: -1.5,
            color: theme.ink,
            maxWidth: 1520,
          }}
        >
          {beat.headline}
        </div>
        <div
          style={{
            marginTop: 18,
            fontFamily: FONTS.sans,
            fontSize: 26,
            fontWeight: 500,
            color: theme.muted,
          }}
        >
          {beat.sublabel}
        </div>
      </div>

      {/* Animated Editorial Hairline Rule */}
      <div
        style={{
          width: `${ruleWidth}%`,
          height: 2,
          backgroundColor: theme.ink,
          margin: "22px 0",
        }}
      />

      {/* Single-Focus Bottom Band: Compact Context Line (Cue 1) + Monumental Reveal Stat (Cue 2) */}
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 28,
        }}
      >
        {contextLabel && contextStat && (
          <div
            style={{
              display: "flex",
              alignItems: "baseline",
              gap: 20,
              opacity: ctxProgress * (shockProgress > 0.1 ? 0.52 : 1),
              transform: `translateY(${(1 - ctxProgress) * 16}px)`,
            }}
          >
            <span
              style={{
                fontFamily: FONTS.sans,
                fontSize: 24,
                fontWeight: 700,
                color: theme.muted,
                textTransform: "uppercase",
                letterSpacing: 1.2,
              }}
            >
              {contextLabel}:
            </span>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 42,
                fontWeight: 700,
                color: contextColor,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {contextStat}
            </span>
          </div>
        )}

        {/* Monumental Single Punchline Stat — strictly hidden until Cue 2 fires (zero orphaned grey rule!) */}
        <div
          style={{
            minHeight: 175,
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
          }}
        >
          {shockProgress > 0.01 && (
            <div
              style={{
                borderLeft: `6px solid ${revealColor}`,
                paddingLeft: 34,
                opacity: shockProgress,
                transform: `translateY(${(1 - shockProgress) * 24}px) scale(${0.96 + 0.04 * shockProgress})`,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 138,
                  fontWeight: 700,
                  color: revealColor,
                  letterSpacing: -4,
                  fontVariantNumeric: "tabular-nums",
                  lineHeight: 0.96,
                }}
              >
                {revealStat}
              </div>
              <div
                style={{
                  marginTop: 14,
                  fontFamily: FONTS.sans,
                  fontSize: 26,
                  fontWeight: 700,
                  color: theme.ink,
                  letterSpacing: 0.6,
                }}
              >
                {revealLabel}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
