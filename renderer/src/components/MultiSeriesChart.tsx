import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { computeNiceScale } from "../chartUtils";
import { FONTS } from "../fonts";
import { EditorialSourceFootnote } from "../theme";
import { Beat, ChannelTheme, cueLocalFrame, formatCleanTick, semanticColor } from "../types";

/**
 * Full-bleed Print Editorial time-series chart:
 * - Clean nice() rounded Y-axis ticks + honest diagonal // axis-break marker when minVal > 0
 * - Progressive continuity (`reveal_through_index` prevents spoiling future years; `start_drawn_index` focuses on new inflection)
 * - Single shared rebased axis (start = 100) with BOTH lines drawing along the exact same x-axis cursor
 * - Tabular proportional DM Sans numerals (zero slashed zeroes or decimal gaps)
 * - X-axis years bold only once the line reaches them (zero pre-bolded spoilers)
 * - Collision-padded right/inline endpoint callouts & dual-series `%` context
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

  const lastIdx = Math.max(0, values.length - 1);
  const rawRevealThrough = beat.data_payload?.reveal_through_index;
  const revealThroughIdx: number | undefined =
    typeof rawRevealThrough === "number" && Number.isFinite(rawRevealThrough)
      ? Math.max(0, Math.min(lastIdx, Math.round(rawRevealThrough)))
      : undefined;
  const rawStartDrawn = beat.data_payload?.start_drawn_index;
  const startDrawnIdx: number =
    typeof rawStartDrawn === "number" && Number.isFinite(rawStartDrawn)
      ? Math.max(0, Math.min(lastIdx, Math.round(rawStartDrawn)))
      : 0;

  const targetEndIdx = revealThroughIdx !== undefined ? revealThroughIdx : lastIdx;
  const denom = Math.max(1, labels.length - 1);
  const startFrac = Math.max(0, Math.min(0.95, startDrawnIdx / denom));
  const endFrac =
    revealThroughIdx !== undefined
      ? Math.max(startFrac + 0.05, Math.min(1, revealThroughIdx / denom))
      : 1;

  // Tight cue-synced timeline: draw smoothly from startFrac -> endFrac
  const cue1 = cueLocalFrame(beat, 1, 0.42);
  const revealEndFrame = Math.min(
    beat.duration_frames - 14,
    Math.max(24, cue1 + 22)
  );
  const lineProgress = interpolate(frame, [4, revealEndFrame], [Math.max(0.04, startFrac), endFrac], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Subtle right-side camera focus when continuing from an already-drawn baseline (startDrawnIdx > 0)
  const focusZoom =
    startDrawnIdx > 0
      ? interpolate(frame, [6, Math.max(20, revealEndFrame)], [1.0, 1.04], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1.0;

  const threshFrac = thresholdIndex / denom;
  const threshReached = lineProgress >= Math.max(0.05, threshFrac - 0.02);
  const threshStartFrame =
    endFrac > startFrac
      ? Math.round(4 + ((threshFrac - startFrac) / (endFrac - startFrac)) * (revealEndFrame - 4))
      : 4;
  const thresholdPop = threshReached
    ? spring({
        frame: Math.max(0, frame - Math.max(0, threshStartFrame)),
        fps,
        config: { damping: 16, stiffness: 130 },
      })
    : 0;

  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });

  // Clean SVG coordinate system filling the 1920x1080 editorial margin grid (1728px wide)
  const width = 1728;
  const height = 620;
  const padLeft = 112;
  const padRight = rebasedTo100 && secondaryValues ? 296 : 196;
  const padTop = 64;
  const padBottom = 72;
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
  const truncatedAxis = minVal > 0;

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
  const targetPt = points[targetEndIdx] ?? points[lastIdx];
  const secTargetPt =
    secPoints.length > 0 ? secPoints[Math.min(secPoints.length - 1, targetEndIdx)] : null;

  // Collision-safe vertical placement for endpoint callouts (min 64px separation when naming both lines)
  const minCalloutSep = secTargetPt ? 64 : 46;
  let primaryEndY = targetPt.y;
  let secEndY = secTargetPt ? secTargetPt.y : primaryEndY + 120;
  if (secTargetPt && Math.abs(primaryEndY - secEndY) < minCalloutSep) {
    const mid = (primaryEndY + secEndY) / 2;
    const half = Math.ceil(minCalloutSep / 2);
    if (primaryEndY <= secEndY) {
      primaryEndY = mid - half;
      secEndY = mid + half;
    } else {
      secEndY = mid - half;
      primaryEndY = mid + half;
    }
  }
  primaryEndY = Math.max(padTop + 26, Math.min(padTop + plotH - 18, primaryEndY));
  secEndY = Math.max(padTop + 26, Math.min(padTop + plotH - 18, secEndY));

  const shortSeriesTag = (label: string): string => {
    const cleaned = (label || "")
      .replace(/\s*\([^)]*\)/g, "")
      .replace(/\bIndex\b/gi, "")
      .replace(/\s+/g, " ")
      .trim();
    if (cleaned.length <= 24) return cleaned;
    // Keep the most distinctive trailing words if prefix is long
    const words = cleaned.split(" ");
    let out = "";
    for (let i = words.length - 1; i >= 0; i--) {
      const candidate = out ? `${words[i]} ${out}` : words[i];
      if (candidate.length > 24 && out) break;
      out = candidate;
    }
    return out || `${cleaned.slice(0, 22)}…`;
  };

  const formatEndpointLabel = (val: number, u: string) => {
    if (rebasedTo100 && secTargetPt && !u) {
      const delta = val - 100;
      const sign = delta >= 0 ? "+" : "";
      return `${val.toFixed(1)} (${sign}${delta.toFixed(1)}%)`;
    }
    return formatCleanTick(val, u);
  };

  const subtitleText =
    beat.data_payload?.axis_subtitle ||
    beat.sublabel ||
    (rebasedTo100 && dateSpan ? `Indexed to ${labels[0] || "start"} = 100 (${dateSpan})` : dateSpan);

  const badgeW = Math.max(210, thresholdLabel.length * 12 + 34);
  const badgeX = Math.max(
    padLeft,
    Math.min(padLeft + plotW - badgeW, threshPt.x - badgeW / 2)
  );

  // Synchronized clip rect width for BOTH curves along the exact same x-axis time cursor
  const revealClipWidth = padLeft + lineProgress * plotW + 10;
  const endpointReady = lineProgress >= endFrac - 0.02;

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
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {subtitleText}
            </div>
          )}
        </div>

        {/* High-contrast inline series legend */}
        <div style={{ display: "flex", alignItems: "center", gap: 22, paddingBottom: 4, flexShrink: 0 }}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              backgroundColor: `${primaryColor}14`,
              border: `1.5px solid ${primaryColor}55`,
              padding: "6px 14px",
              borderRadius: 3,
            }}
          >
            <div style={{ width: 26, height: 5, backgroundColor: primaryColor }} />
            <span style={{ fontFamily: FONTS.sans, fontSize: 21, fontWeight: 800, color: primaryColor }}>
              {primaryLabel}
            </span>
          </div>
          {secondaryLabel && secPoints.length > 0 && (
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                backgroundColor: `${theme.warning}16`,
                border: `1.5px solid ${theme.warning}60`,
                padding: "6px 14px",
                borderRadius: 3,
              }}
            >
              <div style={{ width: 26, height: 0, borderTop: `5px dashed ${theme.warning}` }} />
              <span style={{ fontFamily: FONTS.sans, fontSize: 21, fontWeight: 800, color: theme.warning }}>
                {secondaryLabel}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Centered Clean Hairline SVG Chart (clipped inside container so focusZoom never clips axes) */}
      <div
        style={{
          width: "100%",
          flex: 1,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            transform: `scale(${focusZoom})`,
            transformOrigin: "82% 48%",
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

            {/* Clean Nice() Horizontal Gridlines + Rounded Left Y-Axis Ticks (tabular proportional sans) */}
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
                    fontFamily={FONTS.sans}
                    fontSize={22}
                    fontWeight={600}
                    style={{ fontVariantNumeric: "tabular-nums" }}
                  >
                    {formatCleanTick(tickVal, unit)}
                  </text>
                </g>
              );
            })}

            {/* Honest Y-Axis Spine & // Diagonal Break Marker when minVal > 0 */}
            {truncatedAxis && (
              <g>
                <line
                  x1={padLeft}
                  x2={padLeft}
                  y1={padTop}
                  y2={padTop + plotH}
                  stroke={theme.rule}
                  strokeWidth={1.6}
                />
                {/* Background knockout behind double slashes */}
                <line
                  x1={padLeft}
                  x2={padLeft}
                  y1={padTop + plotH - 22}
                  y2={padTop + plotH - 6}
                  stroke={theme.bg}
                  strokeWidth={6}
                />
                {/* Crisp // axis-break diagonal ticks */}
                <line
                  x1={padLeft - 8}
                  x2={padLeft + 8}
                  y1={padTop + plotH - 18}
                  y2={padTop + plotH - 26}
                  stroke={theme.ink}
                  strokeWidth={2.2}
                />
                <line
                  x1={padLeft - 8}
                  x2={padLeft + 8}
                  y1={padTop + plotH - 9}
                  y2={padTop + plotH - 17}
                  stroke={theme.ink}
                  strokeWidth={2.2}
                />
                <text
                  x={padLeft + 14}
                  y={padTop + plotH - 10}
                  textAnchor="start"
                  fill={theme.muted}
                  fontFamily={FONTS.sans}
                  fontSize={17}
                  fontWeight={600}
                  style={{ fontVariantNumeric: "tabular-nums" }}
                >
                  {`Scale starts at ${formatCleanTick(minVal, unit)}`}
                </text>
              </g>
            )}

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

            {/* Threshold / Inflection Vertical Marker (appears only once time cursor reaches it). The label states the
                primary series value at that year, so the marker wears the primary line colour, never the secondary's. */}
            {thresholdLabel && thresholdPop > 0.02 && (
              <g opacity={thresholdPop}>
                <line
                  x1={threshPt.x}
                  x2={threshPt.x}
                  y1={padTop}
                  y2={padTop + plotH}
                  stroke={primaryColor}
                  strokeWidth={2.5}
                  strokeDasharray="7 6"
                />
                <rect
                  x={badgeX}
                  y={padTop - 44}
                  width={badgeW}
                  height={36}
                  rx={2}
                  fill={primaryColor}
                />
                <text
                  x={badgeX + badgeW / 2}
                  y={padTop - 20}
                  textAnchor="middle"
                  fill="#FFFFFF"
                  fontFamily={FONTS.sans}
                  fontSize={19}
                  fontWeight={700}
                  style={{ fontVariantNumeric: "tabular-nums" }}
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

            {/* X-Axis Year Labels & Key-Point Dots (only bolded once the line actually reaches the year) */}
            {points.map((p, i) => {
              const pointFrac = i / denom;
              const revealed = lineProgress >= pointFrac - 0.02;
              const isTargetEnd = i === targetEndIdx;
              const isThresh = i === thresholdIndex;
              const emphasizeYear = revealed && (isTargetEnd || isThresh);

              return (
                <g key={i}>
                  <text
                    x={p.x}
                    y={padTop + plotH + 40}
                    textAnchor="middle"
                    fill={emphasizeYear ? theme.ink : theme.muted}
                    fontFamily={FONTS.sans}
                    fontSize={22}
                    fontWeight={emphasizeYear ? 700 : 500}
                    style={{ fontVariantNumeric: "tabular-nums" }}
                  >
                    {p.label}
                  </text>

                  {revealed && (
                    <circle
                      cx={p.x}
                      cy={p.y}
                      r={isTargetEnd ? 9.5 : isThresh ? 7.5 : 5.5}
                      fill={primaryColor}
                      stroke={theme.bg}
                      strokeWidth={3}
                    />
                  )}

                  {secPoints[i] && revealed && (
                    <circle
                      cx={secPoints[i].x}
                      cy={secPoints[i].y}
                      r={isTargetEnd ? 8 : 5}
                      fill={theme.warning}
                      stroke={theme.bg}
                      strokeWidth={2.5}
                    />
                  )}
                </g>
              );
            })}

            {/* Collision-Safe Endpoint Callout(s) at targetPt (supports mid-chart stops like 2020 Dip!) */}
            {endpointReady && (
              <g>
                <line
                  x1={targetPt.x + 12}
                  x2={targetPt.x + 28}
                  y1={targetPt.y}
                  y2={primaryEndY}
                  stroke={primaryColor}
                  strokeWidth={2}
                />
                {secTargetPt && primaryLabel && (
                  <text
                    x={targetPt.x + 34}
                    y={primaryEndY - 14}
                    textAnchor="start"
                    fill={primaryColor}
                    stroke={theme.bg}
                    strokeWidth={5}
                    paintOrder="stroke"
                    fontFamily={FONTS.sans}
                    fontSize={17}
                    fontWeight={800}
                    letterSpacing={0.3}
                  >
                    {shortSeriesTag(primaryLabel)}
                  </text>
                )}
                <text
                  x={targetPt.x + 34}
                  y={primaryEndY + (secTargetPt ? 12 : 8)}
                  textAnchor="start"
                  fill={primaryColor}
                  stroke={theme.bg}
                  strokeWidth={6}
                  paintOrder="stroke"
                  fontFamily={FONTS.sans}
                  fontSize={27}
                  fontWeight={800}
                  style={{ fontVariantNumeric: "tabular-nums" }}
                >
                  {formatEndpointLabel(targetPt.v, unit)}
                </text>

                {secTargetPt && (
                  <>
                    <line
                      x1={secTargetPt.x + 12}
                      x2={secTargetPt.x + 28}
                      y1={secTargetPt.y}
                      y2={secEndY}
                      stroke={theme.warning}
                      strokeWidth={2}
                    />
                    {secondaryLabel && (
                      <text
                        x={secTargetPt.x + 34}
                        y={secEndY - 14}
                        textAnchor="start"
                        fill={theme.warning}
                        stroke={theme.bg}
                        strokeWidth={5}
                        paintOrder="stroke"
                        fontFamily={FONTS.sans}
                        fontSize={17}
                        fontWeight={800}
                        letterSpacing={0.3}
                      >
                        {shortSeriesTag(secondaryLabel)}
                      </text>
                    )}
                    <text
                      x={secTargetPt.x + 34}
                      y={secEndY + 12}
                      textAnchor="start"
                      fill={theme.warning}
                      stroke={theme.bg}
                      strokeWidth={6}
                      paintOrder="stroke"
                      fontFamily={FONTS.sans}
                      fontSize={25}
                      fontWeight={800}
                      style={{ fontVariantNumeric: "tabular-nums" }}
                    >
                      {formatEndpointLabel(secTargetPt.v, secondaryUnit)}
                    </text>
                  </>
                )}
              </g>
            )}
          </svg>
        </div>
      </div>

      {/* Per-Beat Source Attribution Only */}
      <EditorialSourceFootnote beat={beat} theme={theme} />
    </div>
  );
};
