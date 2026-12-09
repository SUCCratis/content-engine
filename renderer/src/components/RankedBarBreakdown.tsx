import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { computeNiceScale } from "../chartUtils";
import { FONTS } from "../fonts";
import { EditorialSourceFootnote } from "../theme";
import { Beat, ChannelTheme, cueLocalFrame, formatCleanTick, semanticColor } from "../types";

/**
 * Balanced, full-frame Print Editorial horizontal bar breakdown:
 * - Clean nice() X-axis scale (0%, 20%, 40%, 60%)
 * - Proportionally centered across the frame (never stranded skinny in top-left)
 * - Explicit date span (e.g., 2019–2026)
 * - Zero faint pre-reveal ghost text; tight cue-synced hero bar punch
 */
export const RankedBarBreakdown: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const items: Array<{ label: string; value: number; tone?: string }> =
    beat.data_payload?.items || [
      { label: "Overall Consumer Prices (CPI)", value: 30.0, tone: "muted" },
      { label: "Motor Vehicle Insurance", value: 52.6, tone: "danger" },
    ];
  const unit: string = beat.data_payload?.unit || "%";
  const dateSpan: string = beat.data_payload?.date_span || "";
  const subtitle: string =
    beat.data_payload?.axis_subtitle ||
    beat.sublabel ||
    (dateSpan ? `Cumulative change (${dateSpan})` : "Cumulative change");

  const rawMax = Math.max(...items.map((it) => Math.abs(it.value)), 1);
  const nice = computeNiceScale(0, rawMax * 1.08, 4);
  const axisMax = Math.max(1, nice.max);
  const ticks = nice.ticks;

  const cue1 = cueLocalFrame(beat, 1, 0.36);
  const hasMultiCues = (beat.cues || []).length >= items.length;

  // Compute crisp, non-lagging trigger frame for each bar
  const triggerFrames = items.map((_, idx) => {
    if (hasMultiCues) {
      return cueLocalFrame(beat, idx + 1, (idx + 1) / (items.length + 1));
    }
    // Single-cue beat: baseline bars enter swiftly at beat start, hero final bar punches right on cue1
    if (idx === items.length - 1) {
      return Math.min(beat.duration_frames - 24, Math.max(12, cue1));
    }
    return 6 + idx * 8;
  });

  const barHeight = items.length <= 2 ? 66 : items.length === 3 ? 54 : 44;
  const barGap = items.length <= 2 ? 56 : items.length === 3 ? 42 : 30;
  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: "64px 96px 52px 96px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        boxSizing: "border-box",
      }}
    >
      {/* Editorial Headline + Explicit Date Span */}
      <div
        style={{
          paddingBottom: 16,
          borderBottom: `2px solid ${theme.ink}`,
          opacity: headIn,
        }}
      >
        <div
          style={{
            fontFamily: FONTS.serif,
            fontSize: 60,
            fontWeight: 700,
            color: theme.ink,
            lineHeight: 1.06,
            letterSpacing: -1.2,
          }}
        >
          {beat.headline}
        </div>
        <div
          style={{
            fontFamily: FONTS.sans,
            fontSize: 25,
            fontWeight: 500,
            color: theme.muted,
            marginTop: 8,
          }}
        >
          {subtitle}
        </div>
      </div>

      {/* Proportionally Centered Full-Width Bar Plot Area */}
      <div
        style={{
          position: "relative",
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          marginTop: 28,
          marginBottom: 24,
          marginRight: 168,
          paddingBottom: 48,
        }}
      >
        {/* Clean Aligned Vertical Scale Gridlines */}
        {ticks.map((tv, ti) => {
          const leftPct = (tv / axisMax) * 100;
          return (
            <div
              key={tv}
              style={{
                position: "absolute",
                left: `${leftPct}%`,
                top: 16,
                bottom: 44,
                width: ti === 0 ? 2.5 : 1.2,
                backgroundColor: ti === 0 ? theme.ink : theme.rule,
                opacity: ti === 0 ? 1 : 0.75,
              }}
            />
          );
        })}

        {/* Bars */}
        <div style={{ display: "flex", flexDirection: "column", gap: barGap, zIndex: 5 }}>
          {items.map((item, idx) => {
            const trigger = triggerFrames[idx];
            const revealed = frame >= trigger;
            const growth = revealed
              ? spring({
                  frame: frame - trigger,
                  fps,
                  config: { damping: 16, stiffness: 120 },
                })
              : 0;
            const clampedGrowth = Math.min(1, Math.max(0, growth));
            const barColor = semanticColor(theme, item.tone || "neutral");
            const isHero = idx === items.length - 1;

            const widthPct = Math.min(100, (Math.abs(item.value) / axisMax) * 100) * clampedGrowth;
            const displayed = interpolate(clampedGrowth, [0, 1], [0, item.value]);
            const formatted =
              unit === "%"
                ? `${displayed >= 0 ? "+" : ""}${displayed.toFixed(1)}%`
                : `${displayed.toFixed(1)} ${unit}`;

            return (
              <div
                key={idx}
                style={{
                  paddingLeft: 18,
                  opacity: revealed ? 1 : 0,
                  transform: `translateY(${(1 - clampedGrowth) * 10}px)`,
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: items.length <= 2 ? 30 : 26,
                    fontWeight: isHero ? 700 : 600,
                    color: theme.ink,
                    marginBottom: 12,
                  }}
                >
                  {item.label}
                </div>

                <div style={{ display: "flex", alignItems: "center", width: "100%" }}>
                  <div
                    style={{
                      width: `${widthPct}%`,
                      height: barHeight,
                      backgroundColor: barColor,
                      borderRadius: "0 3px 3px 0",
                    }}
                  />
                  {revealed && (
                    <span
                      style={{
                        marginLeft: 18,
                        fontFamily: FONTS.mono,
                        fontSize: items.length <= 2 ? 36 : 32,
                        fontWeight: 700,
                        color: barColor,
                        fontVariantNumeric: "tabular-nums",
                        whiteSpace: "nowrap",
                      }}
                    >
                      {formatted}
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Bottom X-Axis Scale Hairline + Nice Rounded Ticks */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 44,
            height: 2,
            backgroundColor: theme.ink,
          }}
        />
        {ticks.map((tv, ti) => {
          const leftPct = (tv / axisMax) * 100;
          return (
            <div
              key={tv}
              style={{
                position: "absolute",
                left: `${leftPct}%`,
                bottom: 6,
                transform: ti === 0 ? "none" : "translateX(-50%)",
                fontFamily: FONTS.mono,
                fontSize: 21,
                fontWeight: 600,
                color: theme.ink,
              }}
            >
              {formatCleanTick(tv, unit)}
            </div>
          );
        })}
      </div>

      {/* Per-Beat Source Attribution Only */}
      <EditorialSourceFootnote beat={beat} theme={theme} />
    </div>
  );
};
