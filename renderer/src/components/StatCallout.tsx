import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

/**
 * Bold, high-contrast Print Editorial typography slam built for 4–6 second stat_callout beats.
 * - Framed context card from frame 0 (eliminates blank cream void)
 * - The figure lands within ~0.6s (or on its cue if sooner): no loading meter or placeholder text
 * - The beat's own headline throughout (never swaps in the chapter title)
 * - Clean tabular sans-serif numerals (no slashed zeroes or decimal kerning gaps)
 */
export const StatCallout: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cue1 = cueLocalFrame(beat, 1, 0.3);
  const maxWait = Math.round(0.6 * fps);
  const punchFrame = Math.max(6, Math.min(cue1, maxWait, beat.duration_frames - 24));

  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const ruleWidth = interpolate(frame, [0, 14], [12, 100], {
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
    beat.data_payload?.context_label || dateSpan || "";
  const heroColor = semanticColor(theme, beat.data_payload?.reveal_tone || "danger");

  const activeHeadline = beat.headline;
  const headlineOpacity = headIn;

  const compareLeft = beat.data_payload?.compare_left as
    | { label: string; stat: string; tone?: string }
    | undefined;
  const compareRight = beat.data_payload?.compare_right as
    | { label: string; stat: string; tone?: string }
    | undefined;
  const ledger = (beat.data_payload?.ledger || []) as {
    stat: string;
    label: string;
    date?: string;
    source?: string;
  }[];

  if (ledger.length > 0 && !(compareLeft && compareRight)) {
    // Short list: the previous figure sits muted above, the new one slides in below.
    // Each row names its own source (the rows come from different sources) and its label never
    // repeats the row's own number (the figure is already shown large on the right).
    const rows = [
      ...ledger,
      {
        stat: heroStat,
        label: (beat.data_payload?.row_label as string) || activeHeadline,
        date: dateSpan,
        source: (beat.data_payload?.row_source as string) || "",
      },
    ];
    const rowIn = (i: number) =>
      i < ledger.length
        ? spring({ frame: frame + 4 - i * 4, fps, config: { damping: 20, stiffness: 120 } })
        : statPop;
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
        <div style={{ width: `${ruleWidth}%`, height: 2.5, backgroundColor: theme.ink, marginBottom: 8 }} />
        {rows.map((r, i) => {
          const isNew = i === rows.length - 1;
          const k = rowIn(i);
          // Before the punch the new row is laid out but invisible (statPop is 0), so the rows above
          // never shift when it appears.
          return (
            <div
              key={i}
              style={{
                display: "grid",
                gridTemplateColumns: "190px 1fr auto",
                alignItems: "baseline",
                gap: 36,
                padding: isNew ? "30px 0 26px 0" : "18px 0",
                borderBottom: `1.5px solid ${theme.rule}`,
                opacity: k,
                transform: `translateY(${(1 - k) * (isNew ? 22 : 10)}px)`,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: isNew ? 26 : 22,
                  fontWeight: 700,
                  letterSpacing: 1.2,
                  textTransform: "uppercase",
                  color: theme.muted,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {r.date || ""}
              </span>
              <span style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <span
                  style={{
                    fontFamily: FONTS.serif,
                    fontSize: isNew ? 56 : 34,
                    fontWeight: isNew ? 700 : 500,
                    lineHeight: 1.08,
                    letterSpacing: isNew ? -1.1 : -0.4,
                    color: isNew ? theme.ink : theme.muted,
                  }}
                >
                  {r.label}
                </span>
                {r.source ? (
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: isNew ? 22 : 19,
                      fontWeight: 500,
                      letterSpacing: 0.4,
                      color: theme.muted,
                    }}
                  >
                    {r.source}
                  </span>
                ) : null}
              </span>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: isNew ? (r.stat.length > 8 ? 112 : 136) : 46,
                  fontWeight: 800,
                  letterSpacing: isNew ? -3 : -1,
                  color: isNew ? heroColor : theme.muted,
                  fontVariantNumeric: "tabular-nums",
                  lineHeight: 1,
                  textAlign: "right",
                }}
              >
                {r.stat}
              </span>
            </div>
          );
        })}
      </div>
    );
  }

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
          {/* Framed Context Label (visible from frame 0) */}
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
            ) : null}
          </div>
        </div>
      )}
    </div>
  );
};
