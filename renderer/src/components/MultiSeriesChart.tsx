import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { computeNiceScale } from "../chartUtils";
import { FONTS } from "../fonts";
import { EditorialSourceFootnote } from "../theme";
import { Beat, ChannelTheme, cueLocalFrame, formatCleanTick, semanticColor } from "../types";

/**
 * Full-bleed Print Editorial time-series chart:
 * - Clean nice() rounded Y-axis ticks (never raw decimal divisions)
 * - Single shared rebased axis (start = 100) with BOTH lines drawing along the exact same x-axis cursor
 * - Collision-padded right-gutter endpoint callouts (lines never cut through text)
 * - High-contrast mobile-legible typography & per-beat source attribution only
 */
export const MultiSeriesChart: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const labels: string[] = beat.data_payload?.labels || ["2019", "2020", "2021", "2022", "2023", "2024"];
  const values: number[] = beat.data_payload?.values || [100, 95.4, 99.0, 106.8, 125.4, 147.7];
  const unit: string = beat.data_payload?.unit ?? "";
  const primaryLabel: string = beat.data_payload?.primary_label || "Primary Series";
  const primaryColor = semanticColor(theme, beat.data_payload?.primary_tone || "danger");

  const secondaryValues: number[] | null = beat.data_payload?.secondary_values || null;
  const secondaryLabel: string = beat.data_payload?.secondary_label || "";
  const secondaryUnit: string = beat.data_payload?.secondary_unit ?? "";
  const rebasedTo100: boolean = Boolean(beat.data_payload?.rebased_to_100);
  const thresholdLabel: string = beat.data_payload?.threshold_label || "";
  const thresholdIndex: number = Math.min(
    labels.length - 1,
    Math.max(0, Number(beat.data_payload?.threshold_index ?? Math.floor(labels.length / 2)))
  );
  const dateSpan: string =
    beat.data_payload?.date_span ||
    (labels.length >= 2 ? `${labels[0]}–${labels[labels.length - 1]}` : "");

  // Tight cue-synced timeline: draw both curves synchronously along the exact same x-axis time cursor
  const cue1 = cueLocalFrame(beat, 1, 0.42);
  const revealEndFrame = Math.min(
    beat.duration_frames - 14,
    Math.max(24, cue1 + 22)
  );
  const lineProgress = interpolate(frame, [4, revealEndFrame], [0.06, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const threshFrac = thresholdIndex / Math.max(1, labels.length - 1);
  const threshReached = lineProgress >= Math.max(0.05, threshFrac - 0.02);
  const thresholdPop = threshReached
    ? spring({
        frame: Math.max(0, frame - Math.round(4 + threshFrac * (revealEndFrame - 4))),
        fps,
        config: { damping: 16, stiffness: 130 },
      })
    : 0;

  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });

  // Clean SVG coordinate system filling the 1920x1080 editorial margin grid (1728px wide)
  const width = 1728;
  const height = 620;
  const padLeft = 108;
  const padRight = 176; // Dedicated right gutter for collision-free endpoint callouts
  const padTop = 64;
  const padBottom = 64;
  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;

  // Always compute clean nice() rounded ticks on one unified scale
  const allVals = secondaryValues ? [...values, ...secondaryValues] : values;
  const rawMin = Math.min(...allVals);
  const rawMax = Math.max(...allVals);
  const padSpan = Math.max(4, (rawMax - rawMin) * 0.12);
  const nice = computeNiceScale(Math.max(0, rawMin - padSpan), rawMax + padSpan, 5);
  const minVal = nice.min;
  const maxVal = nice.max;
  const span = Math.max(1, maxVal - minVal);

  const yFor = (v: number) => padTop + plotH - ((v - minVal) / span) * plotH;

  const points = values.map((v, i) => {
    const x = padLeft + (i / Math.max(1, values.length - 1)) * plotW;
    return { x, y: yFor(v), v, label: labels[i] ?? "" };
  });

  const secPoints = secondaryValues
    ? secondaryValues.map((v, i) => {
        const x = padLeft + (i / Math.max(1, secondaryValues.length - 1)) * plotW;
        return { x, y: yFor(v), v };
      })
    : [];

  const primaryPath = points
    .map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(" ");

  const areaPath = `${primaryPath} L ${points[points.length - 1].x.toFixed(1)} ${(padTop + plotH).toFixed(1)} L ${points[0].x.toFixed(1)} ${(padTop + plotH).toFixed(1)} Z`;

  const secondaryPath = secPoints
    .map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(" ");

  const threshPt = points[thresholdIndex] ?? points[0];
  const lastIdx = points.length - 1;
  const secLastPt = secPoints.length > 0 ? secPoints[secPoints.length - 1] : null;

  // Collision-safe vertical placement for right-gutter endpoint callouts (min 44px separation)
  let primaryEndY = points[lastIdx].y;
  let secEndY = secLastPt ? secLastPt.y : primaryEndY + 120;
  if (secLastPt && Math.abs(primaryEndY - secEndY) < 44) {
    const mid = (primaryEndY + secEndY) / 2;
    if (primaryEndY <= secEndY) {
      primaryEndY = mid - 24;
      secEndY = mid + 24;
    } else {
      secEndY = mid - 24;
      primaryEndY = mid + 24;
    }
  }
  primaryEndY = Math.max(padTop + 14, Math.min(padTop + plotH - 14, primaryEndY));
  secEndY = Math.max(padTop + 14, Math.min(padTop + plotH - 14, secEndY));

  const subtitleText =
    beat.data_payload?.axis_subtitle ||
    beat.sublabel ||
    (rebasedTo100 && dateSpan ? `Indexed to ${labels[0] || "start"} = 100 (${dateSpan})` : dateSpan);

  // Keep threshold badge inside SVG horizontal bounds
  const badgeW = Math.max(210, thresholdLabel.length * 12 + 34);
  const badgeX = Math.max(
    padLeft,
    Math.min(padLeft + plotW - badgeW, threshPt.x - badgeW / 2)
  );

  // Synchronized clip rect width for BOTH curves along the exact same x-axis time cursor
  const revealClipWidth = padLeft + lineProgress * plotW + 10;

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
      {/* Top Editorial Header + Inline Legend */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-end",
          gap: 32,
          paddingBottom: 16,
          borderBottom: `2px solid ${theme.ink}`,
          opacity: headIn,
        }}
      >
        <div>
          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 58,
              fontWeight: 700,
              color: theme.ink,
              lineHeight: 1.06,
              letterSpacing: -1.2,
            }}
          >
            {beat.headline}
          </div>
          {subtitleText && (
            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: 24,
                fontWeight: 500,
                color: theme.muted,
                marginTop: 8,
              }}
            >
              {subtitleText}
            </div>
          )}
        </div>

        {/* High-contrast inline series legend (never dimmed to unreadable grey) */}
        <div style={{ display: "flex", alignItems: "center", gap: 28, paddingBottom: 4, flexShrink: 0 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{ width: 28, height: 5, backgroundColor: primaryColor }} />
            <span style={{ fontFamily: FONTS.sans, fontSize: 21, fontWeight: 700, color: theme.ink }}>
              {primaryLabel}
            </span>
          </div>
          {secondaryLabel && secPoints.length > 0 && (
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <div style={{ width: 28, height: 0, borderTop: `5px dashed ${theme.warning}` }} />
              <span style={{ fontFamily: FONTS.sans, fontSize: 21, fontWeight: 700, color: theme.warning }}>
                {secondaryLabel}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Centered Clean Hairline SVG Chart */}
      <div
        style={{
          width: "100%",
          flex: 1,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <svg width={width} height={height} style={{ display: "block", overflow: "visible" }}>
          <defs>
            <linearGradient id={`areaGrad_${beat.id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={primaryColor} stopOpacity={0.13} />
              <stop offset="100%" stopColor={primaryColor} stopOpacity={0.0} />
            </linearGradient>
            <clipPath id={`syncReveal_${beat.id}`}>
              <rect x={0} y={0} width={revealClipWidth} height={height} />
            </clipPath>
          </defs>

          {/* Clean Nice() Horizontal Gridlines + Rounded Left Y-Axis Ticks */}
          {nice.ticks.map((tickVal, idx) => {
            const gy = yFor(tickVal);
            const isBase = idx === 0;
            return (
              <g key={tickVal}>
                <line
                  x1={padLeft}
                  x2={padLeft + plotW}
                  y1={gy}
                  y2={gy}
                  stroke={isBase ? theme.ink : theme.rule}
                  strokeWidth={isBase ? 2.5 : 1.2}
                  strokeDasharray={isBase ? undefined : "4 6"}
                />
                <text
                  x={padLeft - 18}
                  y={gy + 7}
                  textAnchor="end"
                  fill={theme.ink}
                  fontFamily={FONTS.mono}
                  fontSize={22}
                  fontWeight={600}
                >
                  {formatCleanTick(tickVal, unit)}
                </text>
              </g>
            );
          })}

          {/* Rebased 100 Reference Rule */}
          {rebasedTo100 && minVal < 100 && maxVal > 100 && (
            <line
              x1={padLeft}
              x2={padLeft + plotW}
              y1={yFor(100)}
              y2={yFor(100)}
              stroke={theme.muted}
              strokeWidth={1.8}
              strokeDasharray="3 5"
            />
          )}

          {/* Threshold / Inflection Vertical Marker (appears only once time cursor reaches it) */}
          {thresholdLabel && thresholdPop > 0.02 && (
            <g opacity={thresholdPop}>
              <line
                x1={threshPt.x}
                x2={threshPt.x}
                y1={padTop}
                y2={padTop + plotH}
                stroke={theme.warning}
                strokeWidth={2.5}
                strokeDasharray="7 6"
              />
              <rect
                x={badgeX}
                y={padTop - 44}
                width={badgeW}
                height={36}
                rx={2}
                fill={theme.warning}
              />
              <text
                x={badgeX + badgeW / 2}
                y={padTop - 20}
                textAnchor="middle"
                fill="#FFFFFF"
                fontFamily={FONTS.mono}
                fontSize={19}
                fontWeight={700}
              >
                {thresholdLabel}
              </text>
            </g>
          )}

          {/* Primary Series Area + Stroke (synchronized x-axis clip) */}
          <path d={areaPath} fill={`url(#areaGrad_${beat.id})`} clipPath={`url(#syncReveal_${beat.id})`} />
          <path
            d={primaryPath}
            fill="none"
            stroke={primaryColor}
            strokeWidth={6}
            strokeLinecap="round"
            strokeLinejoin="round"
            clipPath={`url(#syncReveal_${beat.id})`}
          />

          {/* Secondary Comparative Series on SAME Shared Axis & SAME Synchronized X-Axis Cursor */}
          {secPoints.length > 0 && (
            <path
              d={secondaryPath}
              fill="none"
              stroke={theme.warning}
              strokeWidth={4.5}
              strokeDasharray="11 7"
              strokeLinecap="round"
              strokeLinejoin="round"
              clipPath={`url(#syncReveal_${beat.id})`}
            />
          )}

          {/* X-Axis Year Labels & Key-Point Dots */}
          {points.map((p, i) => {
            const pointFrac = i / Math.max(1, points.length - 1);
            const revealed = lineProgress >= pointFrac - 0.02;
            const isLast = i === lastIdx;
            const isThresh = i === thresholdIndex;

            return (
              <g key={i}>
                <text
                  x={p.x}
                  y={padTop + plotH + 40}
                  textAnchor="middle"
                  fill={isLast || isThresh ? theme.ink : theme.muted}
                  fontFamily={FONTS.mono}
                  fontSize={22}
                  fontWeight={isLast || isThresh ? 700 : 600}
                >
                  {p.label}
                </text>

                {revealed && (
                  <circle
                    cx={p.x}
                    cy={p.y}
                    r={isLast ? 9.5 : isThresh ? 7.5 : 5.5}
                    fill={primaryColor}
                    stroke={theme.bg}
                    strokeWidth={3}
                  />
                )}

                {secPoints[i] && revealed && (
                  <circle
                    cx={secPoints[i].x}
                    cy={secPoints[i].y}
                    r={isLast ? 8 : 5}
                    fill={theme.warning}
                    stroke={theme.bg}
                    strokeWidth={2.5}
                  />
                )}
              </g>
            );
          })}

          {/* Collision-Safe Right-Gutter Endpoint Callouts (never intersected by curves) */}
          {lineProgress >= 0.96 && (
            <g>
              <line
                x1={points[lastIdx].x + 12}
                x2={points[lastIdx].x + 28}
                y1={points[lastIdx].y}
                y2={primaryEndY}
                stroke={primaryColor}
                strokeWidth={2}
              />
              <text
                x={points[lastIdx].x + 34}
                y={primaryEndY + 8}
                textAnchor="start"
                fill={primaryColor}
                stroke={theme.bg}
                strokeWidth={6}
                paintOrder="stroke"
                fontFamily={FONTS.mono}
                fontSize={28}
                fontWeight={700}
              >
                {formatCleanTick(points[lastIdx].v, unit)}
              </text>

              {secLastPt && (
                <>
                  <line
                    x1={secLastPt.x + 12}
                    x2={secLastPt.x + 28}
                    y1={secLastPt.y}
                    y2={secEndY}
                    stroke={theme.warning}
                    strokeWidth={2}
                  />
                  <text
                    x={secLastPt.x + 34}
                    y={secEndY + 8}
                    textAnchor="start"
                    fill={theme.warning}
                    stroke={theme.bg}
                    strokeWidth={6}
                    paintOrder="stroke"
                    fontFamily={FONTS.mono}
                    fontSize={26}
                    fontWeight={700}
                  >
                    {formatCleanTick(secLastPt.v, secondaryUnit)}
                  </text>
                </>
              )}
            </g>
          )}
        </svg>
      </div>

      {/* Per-Beat Source Attribution Only */}
      <EditorialSourceFootnote beat={beat} theme={theme} />
    </div>
  );
};
