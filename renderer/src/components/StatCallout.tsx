import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

/**
 * Bold, high-contrast Print Editorial typography slam built for 4–6 second stat_callout beats.
 * - Framed context card from frame 0 (eliminates blank cream void)
 * - No pre-reveal headline spoiler when headline embeds the reveal stat
 * - Clean tabular sans-serif numerals (no slashed zeroes or decimal kerning gaps)
 */
export const StatCallout: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cue1 = cueLocalFrame(beat, 1, 0.3);
  const punchFrame = Math.min(beat.duration_frames - 24, Math.max(12, cue1));

  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const ruleWidth = interpolate(frame, [0, 14], [12, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const buildupProgress = interpolate(frame, [0, punchFrame], [0.06, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const statPop =
    frame >= punchFrame
      ? spring({ frame: frame - punchFrame, fps, config: { damping: 14, stiffness: 145 } })
      : 0;

  const drift = interpolate(frame, [0, beat.duration_frames], [0, -5], {
    extrapolateRight: "clamp",
  });

  const heroStat: string =
    beat.data_payload?.hero_stat || beat.data_payload?.reveal_stat || "";
  const dateSpan: string = beat.data_payload?.date_span || "";
  const contextLabel: string =
    beat.data_payload?.context_label || beat.chapter_label || dateSpan || "Verified Record";
  const heroColor = semanticColor(theme, beat.data_payload?.reveal_tone || "danger");

  // Prevent spoiling the reveal number in the top headline before punchFrame
  const numMatch = heroStat.match(/\d+(?:\.\d+)?/);
  const coreNum = numMatch ? numMatch[0] : "";
  const headlineSpoilsHero = Boolean(coreNum && beat.headline.includes(coreNum));
  const preRevealHeadline: string =
    beat.data_payload?.pre_reveal_headline ||
    (headlineSpoilsHero ? (beat.chapter_label || "Verified National Benchmark") : beat.headline);
  const activeHeadline =
    headlineSpoilsHero && frame < punchFrame ? preRevealHeadline : beat.headline;
  const headlineOpacity =
    headlineSpoilsHero && frame >= punchFrame
      ? Math.max(0.25, statPop)
      : headIn;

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
        padding: "72px 96px 68px 96px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        boxSizing: "border-box",
        transform: `translateY(${drift}px)`,
      }}
    >
      {/* Clean Period Tag */}
      {dateSpan && (
        <div
          style={{
            fontFamily: FONTS.sans,
            fontSize: 23,
            fontWeight: 700,
            letterSpacing: 1.8,
            color: theme.muted,
            textTransform: "uppercase",
            marginBottom: 16,
            opacity: headIn,
            fontVariantNumeric: "tabular-nums",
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
          opacity: headlineOpacity,
          transform: `translateY(${(1 - headIn) * 14}px)`,
        }}
      >
        {activeHeadline}
      </div>

      {/* Full-Width Aligned Hairline Rule */}
      <div
        style={{
          width: `${ruleWidth}%`,
          height: 2.5,
          backgroundColor: theme.ink,
          marginTop: 26,
          marginBottom: 34,
        }}
      />

      {/* Either Split Comparison OR Framed Editorial Stage Card */}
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
                fontFamily: FONTS.sans,
                fontSize: 124,
                fontWeight: 800,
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
                fontFamily: FONTS.sans,
                fontSize: 136,
                fontWeight: 800,
                color: semanticColor(theme, compareRight.tone || "danger"),
                letterSpacing: -3.5,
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
            backgroundColor: theme.surface,
            borderTop: `1.5px solid ${theme.rule}`,
            borderRight: `1.5px solid ${theme.rule}`,
            borderBottom: `1.5px solid ${theme.rule}`,
            borderLeft: `6px solid ${frame >= punchFrame ? heroColor : theme.ink}`,
            padding: "36px 48px 42px 48px",
            display: "flex",
            flexDirection: "column",
            gap: 24,
            opacity: headIn,
          }}
        >
          {/* Framed Context Label + Buildup Meter (visible from frame 0) */}
          <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 24,
                  fontWeight: 700,
                  letterSpacing: 1.1,
                  textTransform: "uppercase",
                  color: theme.muted,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {contextLabel}
              </span>
              {beat.sublabel ? (
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 21,
                    fontWeight: 500,
                    color: theme.muted,
                  }}
                >
                  {beat.sublabel}
                </span>
              ) : null}
            </div>

            <div
              style={{
                width: "100%",
                height: 3,
                backgroundColor: theme.rule,
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  width: `${buildupProgress * 100}%`,
                  height: "100%",
                  backgroundColor: frame >= punchFrame ? heroColor : theme.ink,
                }}
              />
            </div>
          </div>

          {/* Monumental Hero Figure Stage */}
          <div
            style={{
              minHeight: 184,
              display: "flex",
              alignItems: "center",
              gap: 32,
            }}
          >
            {frame >= punchFrame ? (
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 32,
                  opacity: statPop,
                  transform: `translateY(${(1 - statPop) * 16}px) scale(${0.96 + 0.04 * statPop})`,
                  transformOrigin: "left center",
                }}
              >
                <div
                  style={{
                    width: 10,
                    height: 152,
                    backgroundColor: heroColor,
                    flexShrink: 0,
                  }}
                />
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: heroStat.length > 8 ? 136 : 178,
                    fontWeight: 800,
                    color: heroColor,
                    letterSpacing: -3,
                    fontVariantNumeric: "tabular-nums",
                    lineHeight: 0.96,
                  }}
                >
                  {heroStat}
                </div>
              </div>
            ) : (
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 36,
                  fontWeight: 500,
                  color: theme.muted,
                  fontStyle: "italic",
                  letterSpacing: -0.3,
                }}
              >
                {beat.data_payload?.buildup_caption || "Verified national trend..."}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
