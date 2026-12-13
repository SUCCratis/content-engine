import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { computeNiceScale } from "../chartUtils";
import { FONTS } from "../fonts";
import { EditorialSourceFootnote } from "../theme";
import { Beat, ChannelTheme, cueLocalFrame, formatCleanTick, semanticColor } from "../types";

const DIGIT_WORDS: Record<number, string[]> = {
  20: ["twenty"],
  30: ["thirty"],
  40: ["forty"],
  50: ["fifty"],
  60: ["sixty"],
  70: ["seventy"],
  80: ["eighty"],
  90: ["ninety"],
};

function findBarWordTrigger(beat: Beat, value: number, maxFrame: number): number | null {
  const words = beat.words || [];
  if (!words.length) {
    return null;
  }
  const rounded = Math.round(Math.abs(value));
  const numStr = String(rounded);
  const exactFloat = Math.abs(value).toFixed(1);
  const altWords = DIGIT_WORDS[rounded] || [];

  for (const w of words) {
    const clean = (w.word || "").toLowerCase().replace(/[^a-z0-9.]/g, "");
    if (!clean) continue;
    if (clean === numStr || clean === exactFloat || altWords.includes(clean)) {
      const local = Math.round(w.start_frame - beat.start_frame);
      if (local >= 8 && local <= maxFrame) {
        return local;
      }
    }
  }
  return null;
}

/**
 * Balanced, full-frame Print Editorial horizontal bar breakdown:
 * - Clean nice() X-axis scale (0%, 20%, 40%, 60%) animated smoothly from frame 0
 * - Tabular proportional DM Sans numerals (zero slashed zeroes or decimal gaps)
 * - Bar timing matched to spoken word timestamps so no bar freezes for 10 seconds
 * - Explicit date span and per-beat source attribution only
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

  const cue1 = cueLocalFrame(beat, 1, 0.72);
  const heroTrigger = Math.min(beat.duration_frames - 24, Math.max(24, cue1));
  const hasMultiCues = (beat.cues || []).length >= items.length;

  // Match baseline bar entrance to its spoken word in beat.words so it never freezes for 10s
  const triggerFrames = items.map((item, idx) => {
    if (hasMultiCues) {
      return cueLocalFrame(beat, idx + 1, (idx + 1) / (items.length + 1));
    }
    if (idx === items.length - 1) {
      return heroTrigger;
    }
    const maxBeforeHero = Math.max(20, heroTrigger - 14);
    const spokenTrigger = findBarWordTrigger(beat, item.value, maxBeforeHero);
    if (spokenTrigger !== null) {
      return spokenTrigger;
    }
    return Math.max(18, Math.min(maxBeforeHero, Math.round(heroTrigger * ((idx + 1) / items.length))));
  });

  const barHeight = items.length <= 2 ? 68 : items.length === 3 ? 54 : 44;
  const barGap = items.length <= 2 ? 56 : items.length === 3 ? 42 : 30;
  const isVertical = beat.data_payload?.orientation === "vertical";
  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const scaleIn = interpolate(frame, [0, 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  if (isVertical) {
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
              fontVariantNumeric: "tabular-nums",
            }}
          >
            {subtitle}
          </div>
        </div>

        {/* Vertical Column Plot Area (bars rise upward so the top category towers above the stack) */}
        <div
          style={{
            position: "relative",
            flex: 1,
            display: "flex",
            flexDirection: "column",
            marginTop: 34,
            marginBottom: 18,
          }}
        >
          {/* Plot region with Y-axis ticks on left */}
          <div
            style={{
              position: "relative",
              flex: 1,
              marginLeft: 96,
              marginRight: 24,
              display: "flex",
              alignItems: "flex-end",
            }}
          >
            {/* Horizontal Nice() Gridlines + Left Y-Axis Labels */}
            {ticks.map((tv, ti) => {
              const bottomPct = (tv / axisMax) * 100;
              return (
                <React.Fragment key={tv}>
                  <div
                    style={{
                      position: "absolute",
                      left: 0,
                      right: 0,
                      bottom: `${bottomPct}%`,
                      height: ti === 0 ? 2.5 : 1.2,
                      backgroundColor: ti === 0 ? theme.ink : theme.rule,
                      opacity: (ti === 0 ? 1 : 0.78) * scaleIn,
                      transform: `scaleX(${scaleIn})`,
                      transformOrigin: "left center",
                    }}
                  />
                  <div
                    style={{
                      position: "absolute",
                      left: -92,
                      width: 78,
                      bottom: `calc(${bottomPct}% - 13px)`,
                      textAlign: "right",
                      fontFamily: FONTS.sans,
                      fontSize: 21,
                      fontWeight: 600,
                      color: theme.ink,
                      fontVariantNumeric: "tabular-nums",
                      opacity: scaleIn,
                    }}
                  >
                    {formatCleanTick(tv, unit)}
                  </div>
                </React.Fragment>
              );
            })}

            {/* Vertical Columns */}
            <div
              style={{
                position: "relative",
                zIndex: 5,
                width: "100%",
                height: "100%",
                display: "grid",
                gridTemplateColumns: `repeat(${items.length}, 1fr)`,
                gap: 44,
                padding: "0 28px",
                boxSizing: "border-box",
                alignItems: "end",
              }}
            >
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
                const heightPct = Math.min(100, (Math.abs(item.value) / axisMax) * 100) * clampedGrowth;
                const displayed = interpolate(clampedGrowth, [0, 1], [0, item.value]);
                const formatted =
                  unit === "%"
                    ? `${displayed >= 0 ? "+" : ""}${displayed.toFixed(1)}%`
                    : `${displayed.toFixed(1)} ${unit}`;

                return (
                  <div
                    key={idx}
                    style={{
                      height: "100%",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "flex-end",
                      alignItems: "center",
                    }}
                  >
                    {revealed && (
                      <div
                        style={{
                          marginBottom: 12,
                          fontFamily: FONTS.sans,
                          fontSize: isHero ? 42 : 34,
                          fontWeight: 800,
                          color: barColor,
                          fontVariantNumeric: "tabular-nums",
                          whiteSpace: "nowrap",
                          opacity: clampedGrowth,
                        }}
                      >
                        {formatted}
                      </div>
                    )}
                    <div
                      style={{
                        width: isHero ? "74%" : "68%",
                        height: `${heightPct}%`,
                        backgroundColor: barColor,
                        borderRadius: "4px 4px 0 0",
                        boxShadow: isHero ? "0 -6px 24px rgba(198, 46, 36, 0.16)" : undefined,
                      }}
                    />
                  </div>
                );
              })}
            </div>
          </div>

          {/* X-Axis Category Labels aligned under each column */}
          <div
            style={{
              marginLeft: 96,
              marginRight: 24,
              padding: "16px 28px 0 28px",
              display: "grid",
              gridTemplateColumns: `repeat(${items.length}, 1fr)`,
              gap: 44,
              boxSizing: "border-box",
            }}
          >
            {items.map((item, idx) => {
              const isHero = idx === items.length - 1;
              return (
                <div
                  key={idx}
                  style={{
                    textAlign: "center",
                    fontFamily: FONTS.sans,
                    fontSize: 22,
                    fontWeight: isHero ? 800 : 600,
                    lineHeight: 1.22,
                    color: isHero ? theme.danger : theme.ink,
                    opacity: scaleIn,
                  }}
                >
                  {item.label}
                </div>
              );
            })}
          </div>
        </div>

        {/* Per-Beat Source Attribution Only */}
        <EditorialSourceFootnote beat={beat} theme={theme} />
      </div>
    );
  }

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
            fontVariantNumeric: "tabular-nums",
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
        {/* Clean Aligned Vertical Scale Gridlines animated smoothly over frames 0..18 */}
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
                opacity: (ti === 0 ? 1 : 0.75) * scaleIn,
                transform: `scaleY(${scaleIn})`,
                transformOrigin: "bottom center",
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
                        fontFamily: FONTS.sans,
                        fontSize: items.length <= 2 ? 38 : 34,
                        fontWeight: 800,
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
            transform: `scaleX(${scaleIn})`,
            transformOrigin: "left center",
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
                fontFamily: FONTS.sans,
                fontSize: 22,
                fontWeight: 600,
                color: theme.ink,
                fontVariantNumeric: "tabular-nums",
                opacity: scaleIn,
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
