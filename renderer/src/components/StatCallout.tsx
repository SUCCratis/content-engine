import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

/**
 * Bold, high-contrast Print Editorial typography slam built for 4–6 second stat_callout beats.
 * Zero global slide-deck chrome, zero orphaned floating rules, zero faint low-contrast placeholders.
 */
export const StatCallout: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cue1 = cueLocalFrame(beat, 1, 0.3);
  const punchFrame = Math.min(beat.duration_frames - 24, Math.max(8, cue1));

  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const ruleWidth = interpolate(frame, [0, 14], [12, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const statPop =
    frame >= punchFrame
      ? spring({ frame: frame - punchFrame, fps, config: { damping: 14, stiffness: 145 } })
      : spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 20, stiffness: 110 } }) * 0.15;

  const drift = interpolate(frame, [0, beat.duration_frames], [0, -5], {
    extrapolateRight: "clamp",
  });

  const heroStat: string =
    beat.data_payload?.hero_stat || beat.data_payload?.reveal_stat || "";
  const dateSpan: string = beat.data_payload?.date_span || "";
  const heroColor = semanticColor(theme, beat.data_payload?.reveal_tone || "danger");

  const compareLeft = beat.data_payload?.compare_left as
    | { label: string; stat: string; tone?: string }
    | undefined;
  const compareRight = beat.data_payload?.compare_right as
    | { label: string; stat: string; tone?: string }
    | undefined;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: "76px 96px 72px 96px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        boxSizing: "border-box",
        transform: `translateY(${drift}px)`,
      }}
    >
      {/* Clean Period Tag (only when present — zero boilerplate channel/brief labels) */}
      {dateSpan && (
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 24,
            fontWeight: 700,
            letterSpacing: 2.2,
            color: theme.muted,
            textTransform: "uppercase",
            marginBottom: 18,
            opacity: headIn,
          }}
        >
          {dateSpan}
        </div>
      )}

      {/* Full-Width Newsreader Headline */}
      <div
        style={{
          fontFamily: FONTS.serif,
          fontSize: 68,
          fontWeight: 700,
          lineHeight: 1.06,
          letterSpacing: -1.4,
          color: theme.ink,
          maxWidth: 1580,
          opacity: headIn,
          transform: `translateY(${(1 - headIn) * 14}px)`,
        }}
      >
        {beat.headline}
      </div>

      {/* Full-Width Aligned Hairline Rule */}
      <div
        style={{
          width: `${ruleWidth}%`,
          height: 2.5,
          backgroundColor: theme.ink,
          marginTop: 28,
          marginBottom: 42,
        }}
      />

      {/* Either Split Comparison OR Single Monumental Hero Figure */}
      {compareLeft && compareRight ? (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 2px 1fr",
            gap: 64,
            alignItems: "center",
          }}
        >
          <div style={{ opacity: headIn }}>
            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: 28,
                fontWeight: 700,
                color: theme.muted,
                marginBottom: 14,
              }}
            >
              {compareLeft.label}
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 124,
                fontWeight: 700,
                color: semanticColor(theme, compareLeft.tone || "muted"),
                letterSpacing: -3,
                fontVariantNumeric: "tabular-nums",
                lineHeight: 1,
              }}
            >
              {compareLeft.stat}
            </div>
          </div>

          <div style={{ width: 2, height: 180, backgroundColor: theme.rule }} />

          <div
            style={{
              opacity: Math.max(0.08, statPop),
              transform: `scale(${0.95 + 0.05 * statPop})`,
              transformOrigin: "left center",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: 28,
                fontWeight: 700,
                color: theme.ink,
                marginBottom: 14,
              }}
            >
              {compareRight.label}
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 136,
                fontWeight: 700,
                color: semanticColor(theme, compareRight.tone || "danger"),
                letterSpacing: -4,
                fontVariantNumeric: "tabular-nums",
                lineHeight: 1,
              }}
            >
              {compareRight.stat}
            </div>
          </div>
        </div>
      ) : (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 36,
            opacity: frame >= punchFrame ? statPop : 0,
            transform: `translateY(${(1 - statPop) * 20}px) scale(${0.96 + 0.04 * statPop})`,
            transformOrigin: "left center",
          }}
        >
          <div
            style={{
              width: 10,
              height: 156,
              backgroundColor: heroColor,
              flexShrink: 0,
            }}
          />
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: heroStat.length > 8 ? 132 : 172,
              fontWeight: 700,
              color: heroColor,
              letterSpacing: -4.5,
              fontVariantNumeric: "tabular-nums",
              lineHeight: 0.96,
            }}
          >
            {heroStat}
          </div>
        </div>
      )}
    </div>
  );
};
