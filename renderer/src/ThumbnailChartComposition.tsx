import React from "react";
import { AbsoluteFill } from "remotion";
import { computeNiceScale } from "./chartUtils";
import { FONTS } from "./fonts";
import { ChannelTheme, SemanticTone, semanticColor } from "./types";

export type ThumbnailChartProps = {
  theme: ChannelTheme;
  text: string; // 2-4 punchy words on left, e.g. "WHY IT STUCK"
  kicker?: string; // small mono label above headline, e.g. "2019–2026 · BLS / FRED"
  tone?: SemanticTone;
  labels: string[];
  primary_values: number[];
  secondary_values: number[];
  primary_tag: string; // short chart-tip tag, e.g. "AUTO INS."
  secondary_tag: string; // short chart-tip tag, e.g. "ALL CPI"
  primary_callout: string; // e.g. "+52.6%"
  secondary_callout: string; // e.g. "+30.0%"
  show_border?: boolean;
};

/**
 * 1280x720 Pure Print-Editorial Divergence Chart Thumbnail (Test & Compare Slot C).
 * Domain-agnostic: takes any two verified rebased series from 01_dossier.json and pairs a
 * monumental Newsreader serif hook on the left with a high-contrast Economist-style
 * divergence curve on the right, keeping clear of YouTube's bottom-right duration pill.
 */
export const ThumbnailChartComposition: React.FC<ThumbnailChartProps> = ({
  theme,
  text,
  kicker = "",
  tone = "danger",
  labels,
  primary_values,
  secondary_values,
  primary_tag,
  secondary_tag,
  primary_callout,
  secondary_callout,
  show_border = true,
}) => {
  const accent = semanticColor(theme, tone);
  const clean = (text || "").trim().toUpperCase().replace(/'/g, "\u2019");
  const len = clean.length;
  const fontSize = len <= 10 ? 114 : len <= 14 ? 104 : len <= 20 ? 90 : 76;

  // Plot geometry inside right panel (730x660 SVG, 236px right gutter so +52.6% never clips)
  const svgW = 730;
  const svgH = 660;
  const padLeft = 26;
  const padRight = 236;
  const padTop = 78;
  const padBottom = 132;
  const plotW = svgW - padLeft - padRight;
  const plotH = svgH - padTop - padBottom;

  const allVals = [...primary_values, ...secondary_values];
  const rawMin = Math.min(...allVals);
  const rawMax = Math.max(...allVals);
  const padSpan = Math.max(4, (rawMax - rawMin) * 0.14);
  const nice = computeNiceScale(Math.max(0, rawMin - padSpan), rawMax + padSpan, 4);
  const span = Math.max(1, nice.max - nice.min);

  const xFor = (i: number, n: number) => padLeft + (i / Math.max(1, n - 1)) * plotW;
  const yFor = (v: number) => padTop + plotH - ((v - nice.min) / span) * plotH;

  const pPts = primary_values.map((v, i) => ({ x: xFor(i, primary_values.length), y: yFor(v), v }));
  const sPts = secondary_values.map((v, i) => ({ x: xFor(i, secondary_values.length), y: yFor(v), v }));

  const toPath = (pts: { x: number; y: number }[]) =>
    pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");

  const primaryPath = toPath(pPts);
  const secondaryPath = toPath(sPts);

  // Shaded divergence band strictly between primary and secondary curves
  const divergencePolygon =
    pPts.length > 0 && sPts.length > 0
      ? `${primaryPath} ${[...sPts]
          .reverse()
          .map((p) => `L ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
          .join(" ")} Z`
      : "";

  const pEnd = pPts[pPts.length - 1];
  const sEnd = sPts[sPts.length - 1];

  // Ensure vertical separation between the two endpoint labels
  let pLabelY = pEnd ? pEnd.y : padTop + 40;
  let sLabelY = sEnd ? sEnd.y : padTop + 200;
  const minSep = 112;
  if (Math.abs(pLabelY - sLabelY) < minSep) {
    const mid = (pLabelY + sLabelY) / 2;
    if (pLabelY <= sLabelY) {
      pLabelY = mid - minSep / 2;
      sLabelY = mid + minSep / 2;
    } else {
      sLabelY = mid - minSep / 2;
      pLabelY = mid + minSep / 2;
    }
  }
  pLabelY = Math.max(padTop + 34, Math.min(padTop + plotH - 40, pLabelY));
  sLabelY = Math.max(padTop + 34, Math.min(padTop + plotH - 20, sLabelY));

  const firstYear = labels[0] || "";
  const lastYear = labels[labels.length - 1] || "";

  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        flexDirection: "row",
        alignItems: "center",
        padding: "28px 38px 28px 54px",
        boxSizing: "border-box",
      }}
    >
      {/* Subtle warm paper grain */}
      {theme.paper_grain && (
        <svg
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            opacity: 0.036,
            pointerEvents: "none",
            zIndex: 30,
          }}
        >
          <filter id="thumbChartGrain">
            <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch" />
          </filter>
          <rect width="100%" height="100%" filter="url(#thumbChartGrain)" />
        </svg>
      )}

      {/* Left Column: Editorial Serif Headline */}
      <div
        style={{
          width: 436,
          paddingRight: 20,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          boxSizing: "border-box",
          zIndex: 10,
        }}
      >
        {kicker ? (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              marginBottom: 22,
            }}
          >
            <div
              style={{
                width: 9,
                height: 9,
                backgroundColor: accent,
                transform: "rotate(45deg)",
                flexShrink: 0,
              }}
            />
            <span
              style={{
                fontFamily: FONTS.mono,
                fontWeight: 700,
                fontSize: 22,
                letterSpacing: 1.4,
                textTransform: "uppercase",
                color: theme.muted,
              }}
            >
              {kicker}
            </span>
          </div>
        ) : null}

        <div
          style={{
            fontFamily: FONTS.serif,
            fontWeight: 800,
            fontSize,
            lineHeight: 0.93,
            letterSpacing: -3.2,
            color: theme.ink,
          }}
        >
          {clean}
        </div>

        <div
          style={{
            marginTop: 28,
            height: 7,
            width: 164,
            backgroundColor: accent,
          }}
        />
      </div>

      {/* Subtle vertical hairline divider */}
      <div
        style={{
          width: 1,
          height: "76%",
          backgroundColor: theme.rule,
          marginRight: 8,
          opacity: 0.85,
        }}
      />

      {/* Right Panel: Stark Print-Editorial Divergence Chart */}
      <div
        style={{
          flex: 1,
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 10,
        }}
      >
        <svg width={svgW} height={svgH} viewBox={`0 0 ${svgW} ${svgH}`} style={{ overflow: "visible" }}>
          {/* Horizontal archival gridlines */}
          {nice.ticks.map((t) => {
            const y = yFor(t);
            return (
              <line
                key={t}
                x1={padLeft}
                y1={y}
                x2={padLeft + plotW}
                y2={y}
                stroke={theme.rule}
                strokeWidth={1.5}
              />
            );
          })}

          {/* Baseline bottom ink rule */}
          <line
            x1={padLeft}
            y1={padTop + plotH}
            x2={padLeft + plotW}
            y2={padTop + plotH}
            stroke={theme.ink}
            strokeWidth={2.5}
          />

          {/* Divergence fill */}
          {divergencePolygon ? <path d={divergencePolygon} fill={accent} opacity={0.14} /> : null}

          {/* Secondary baseline curve (muted / ochre-graphite) */}
          <path
            d={secondaryPath}
            fill="none"
            stroke={theme.muted}
            strokeWidth={5.5}
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray="10 8"
          />

          {/* Primary surging curve (bold editorial crimson) */}
          <path
            d={primaryPath}
            fill="none"
            stroke={accent}
            strokeWidth={9}
            strokeLinecap="round"
            strokeLinejoin="round"
          />

          {/* Endpoint nodes */}
          {sEnd ? (
            <circle cx={sEnd.x} cy={sEnd.y} r={8.5} fill={theme.bg} stroke={theme.muted} strokeWidth={4.5} />
          ) : null}
          {pEnd ? (
            <circle cx={pEnd.x} cy={pEnd.y} r={11} fill={accent} stroke={theme.bg} strokeWidth={3.5} />
          ) : null}

          {/* Primary endpoint figure + compact tag */}
          {pEnd ? (
            <g>
              <text
                x={pEnd.x + 22}
                y={pLabelY + 4}
                fill={accent}
                fontFamily={FONTS.sans}
                fontWeight={800}
                fontSize={54}
                letterSpacing={-2}
              >
                {primary_callout}
              </text>
              <text
                x={pEnd.x + 24}
                y={pLabelY + 34}
                fill={theme.ink}
                fontFamily={FONTS.mono}
                fontWeight={700}
                fontSize={20}
                letterSpacing={0.8}
              >
                {primary_tag.toUpperCase()}
              </text>
            </g>
          ) : null}

          {/* Secondary endpoint figure + compact tag */}
          {sEnd ? (
            <g>
              <text
                x={sEnd.x + 22}
                y={sLabelY + 4}
                fill={theme.muted}
                fontFamily={FONTS.sans}
                fontWeight={800}
                fontSize={40}
                letterSpacing={-1.2}
              >
                {secondary_callout}
              </text>
              <text
                x={sEnd.x + 24}
                y={sLabelY + 31}
                fill={theme.muted}
                fontFamily={FONTS.mono}
                fontWeight={600}
                fontSize={19}
                letterSpacing={0.8}
              >
                {secondary_tag.toUpperCase()}
              </text>
            </g>
          ) : null}

          {/* Clean start & end year anchors (safely above YT duration badge) */}
          <text
            x={padLeft}
            y={padTop + plotH + 40}
            fill={theme.ink}
            fontFamily={FONTS.mono}
            fontWeight={700}
            fontSize={24}
          >
            {firstYear}
          </text>
          <text
            x={padLeft + plotW}
            y={padTop + plotH + 40}
            textAnchor="end"
            fill={theme.ink}
            fontFamily={FONTS.mono}
            fontWeight={700}
            fontSize={24}
          >
            {lastYear}
          </text>
        </svg>
      </div>

      {/* Archival 2px inset hairline border for YouTube Light Mode separation */}
      {show_border ? (
        <div
          style={{
            position: "absolute",
            inset: 14,
            border: `2px solid ${theme.rule}`,
            pointerEvents: "none",
            zIndex: 40,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
