import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

interface ParsedRange {
  lowText: string;
  highText: string;
  lowNum: number;
  highNum: number;
}

function parseStatRange(stat: string): ParsedRange | null {
  const m = (stat || "")
    .trim()
    .match(/^([$€£]?)(\d[\d,]*(?:\.\d+)?)([TBMK%]?)\s*[–—-]\s*([$€£]?)(\d[\d,]*(?:\.\d+)?)([TBMK%]?)$/);
  if (!m) return null;
  const [, c1, n1, s1, c2, n2, s2] = m;
  const lowNum = parseFloat(n1.replace(/,/g, ""));
  const highNum = parseFloat(n2.replace(/,/g, ""));
  if (!Number.isFinite(lowNum) || !Number.isFinite(highNum) || highNum <= lowNum) return null;
  return {
    lowText: `${c1}${n1}${s1}`,
    highText: `${c2 || c1}${n2}${s2 || s1}`,
    lowNum,
    highNum,
  };
}

interface MiniSeriesData {
  title: string;
  subtitle?: string;
  labels: string[];
  values: number[];
  unit: string;
}

function formatMiniVal(v: number, unit: string): string {
  const neg = v < 0;
  const abs = Math.abs(v);
  const sign = neg ? "−" : "";
  if (unit === "$B") {
    return `${sign}$${abs.toFixed(1)}B`;
  }
  if (unit === "$" || unit === "USD") {
    return `${sign}$${Math.round(abs).toLocaleString("en-US")}`;
  }
  if (unit === "%") {
    return `${v > 0 ? "+" : sign}${abs.toFixed(1)}%`;
  }
  return `${sign}${abs}${unit}`;
}

/** Editorial multi-year context chart (signed loss/profit bars or ascending severity trend). */
const MiniSeriesPanel: React.FC<{
  series: MiniSeriesData;
  progress: number;
  accent: string;
  theme: ChannelTheme;
  compact?: boolean;
}> = ({ series, progress, accent, theme, compact = false }) => {
  const { labels, values, unit, title, subtitle } = series;
  const hasNeg = values.some((v) => v < 0);
  const W = compact ? 640 : 620;
  const H = compact ? 185 : 250;

  if (hasNeg) {
    // Signed profit/loss vertical bar chart (e.g. commercial auto underwriting results)
    const maxAbs = Math.max(...values.map((v) => Math.abs(v)), 1);
    const hasPos = values.some((v) => v > 0);
    const padL = 24;
    const padR = 24;
    const padT = 32;
    const padB = 46;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const zeroY = hasPos ? padT + plotH * 0.42 : padT + 14;
    const maxDown = padT + plotH - zeroY;
    const maxUp = zeroY - padT;
    const barW = Math.min(84, (plotW / Math.max(1, values.length)) * 0.52);

    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 700,
            letterSpacing: 1.0,
            textTransform: "uppercase",
            color: theme.muted,
          }}
        >
          {title}
        </div>
        <svg width={W} height={H} style={{ display: "block", overflow: "visible" }}>
          <line x1={padL} x2={padL + plotW} y1={zeroY} y2={zeroY} stroke={theme.ink} strokeWidth={1.8} />
          {values.map((v, i) => {
            const t = Math.max(0, Math.min(1, progress * values.length - i * 0.45));
            const cx = padL + ((i + 0.5) / values.length) * plotW;
            const isNeg = v < 0;
            const h = (Math.abs(v) / maxAbs) * (isNeg ? maxDown - 26 : maxUp - 26) * t;
            const y = isNeg ? zeroY : zeroY - h;
            const barColor = isNeg ? (i === values.length - 1 ? theme.warning : accent) : theme.positive;
            return (
              <g key={i}>
                <rect x={cx - barW / 2} y={y} width={barW} height={Math.max(4, h)} fill={barColor} opacity={0.9} />
                <rect
                  x={cx - barW / 2}
                  y={y}
                  width={barW}
                  height={Math.max(4, h)}
                  fill="none"
                  stroke={theme.ink}
                  strokeWidth={1}
                  opacity={0.45}
                />
                <text
                  x={cx}
                  y={isNeg ? zeroY + Math.max(4, h) + 22 : zeroY - Math.max(4, h) - 10}
                  textAnchor="middle"
                  fill={barColor}
                  fontFamily={FONTS.mono}
                  fontSize={19}
                  fontWeight={700}
                  opacity={t}
                >
                  {formatMiniVal(v, unit)}
                </text>
                <text
                  x={cx}
                  y={isNeg ? zeroY - 10 : zeroY + 22}
                  textAnchor="middle"
                  fill={theme.ink}
                  fontFamily={FONTS.mono}
                  fontSize={18}
                  fontWeight={700}
                >
                  {labels[i]}
                </text>
              </g>
            );
          })}
        </svg>
        {subtitle ? (
          <div style={{ fontFamily: FONTS.sans, fontSize: 17, fontWeight: 500, color: theme.muted }}>
            {subtitle}
          </div>
        ) : null}
      </div>
    );
  }

  // Ascending severity / cost trend line (works cleanly for 2+ verified data points)
  const padL = 44;
  const padR = 54;
  const padT = 38;
  const padB = 38;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const minV = Math.min(...values);
  const maxV = Math.max(...values);
  const lo = Math.max(0, minV - (maxV - minV) * 1.4);
  const hi = maxV + (maxV - minV) * 0.45;
  const span = Math.max(1, hi - lo);
  const pts = values.map((v, i) => ({
    x: padL + (i / Math.max(1, values.length - 1)) * plotW,
    y: padT + plotH - ((v - lo) / span) * plotH,
    v,
    label: labels[i] || "",
  }));
  const pathD = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const areaD = `${pathD} L ${pts[pts.length - 1].x.toFixed(1)} ${(padT + plotH).toFixed(1)} L ${pts[0].x.toFixed(1)} ${(padT + plotH).toFixed(1)} Z`;
  const clipW = padL + progress * plotW + 24;
  const pctDelta = values.length >= 2 && values[0] > 0 ? ((values[values.length - 1] - values[0]) / values[0]) * 100 : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 700,
            letterSpacing: 1.0,
            textTransform: "uppercase",
            color: theme.muted,
          }}
        >
          {title}
        </span>
        {pctDelta !== null && (
          <span style={{ fontFamily: FONTS.mono, fontSize: 18, fontWeight: 700, color: accent }}>
            {`${pctDelta >= 0 ? "+" : ""}${pctDelta.toFixed(1)}% YoY`}
          </span>
        )}
      </div>
      <svg width={W} height={H} style={{ display: "block", overflow: "visible" }}>
        <defs>
          <clipPath id="miniTrendClip">
            <rect x={0} y={0} width={clipW} height={H} />
          </clipPath>
        </defs>
        {[0.25, 0.5, 0.75].map((r) => (
          <line
            key={r}
            x1={padL}
            x2={padL + plotW}
            y1={padT + plotH * r}
            y2={padT + plotH * r}
            stroke={theme.rule}
            strokeWidth={1}
            strokeDasharray="3 5"
          />
        ))}
        <line x1={padL} x2={padL + plotW} y1={padT + plotH} y2={padT + plotH} stroke={theme.ink} strokeWidth={1.8} />
        <path d={areaD} fill={`${accent}1A`} clipPath="url(#miniTrendClip)" />
        <path
          d={pathD}
          fill="none"
          stroke={accent}
          strokeWidth={4}
          strokeLinecap="round"
          strokeLinejoin="round"
          clipPath="url(#miniTrendClip)"
        />
        {pts.map((p, i) => {
          const vis = progress >= i / Math.max(1, pts.length - 1) - 0.05;
          const isLast = i === pts.length - 1;
          return (
            <g key={i} opacity={vis ? 1 : 0}>
              <circle cx={p.x} cy={p.y} r={isLast ? 7.5 : 5.5} fill={isLast ? accent : theme.ink} stroke={theme.bg} strokeWidth={2.5} />
              <text
                x={p.x}
                y={p.y - 14}
                textAnchor="middle"
                fill={isLast ? accent : theme.ink}
                fontFamily={FONTS.mono}
                fontSize={isLast ? 20 : 18}
                fontWeight={700}
              >
                {formatMiniVal(p.v, unit)}
              </text>
              <text
                x={p.x}
                y={H - 8}
                textAnchor="middle"
                fill={isLast ? theme.ink : theme.muted}
                fontFamily={FONTS.mono}
                fontSize={18}
                fontWeight={isLast ? 700 : 600}
              >
                {p.label}
              </text>
            </g>
          );
        })}
      </svg>
      {subtitle ? (
        <div style={{ fontFamily: FONTS.sans, fontSize: 17, fontWeight: 500, color: theme.muted }}>
          {subtitle}
        </div>
      ) : null}
    </div>
  );
};

/** Unsigned 1%–99% share figure (e.g. "23.1%", NOT a signed "+54.0%" delta). */
function parseUnsignedSharePct(stat: string): number | null {
  const s = (stat || "").trim();
  if (/^[+\-−]/.test(s)) return null;
  const m = s.match(/^(\d+(?:\.\d+)?)%$/);
  if (!m) return null;
  const v = parseFloat(m[1]);
  return Number.isFinite(v) && v >= 1 && v <= 99 ? v : null;
}

/** Crisp 10x10 editorial proportion grid visualizing a 1–99% share. */
const ShareWaffleGrid: React.FC<{
  pct: number;
  progress: number;
  accent: string;
  theme: ChannelTheme;
  compact?: boolean;
}> = ({ pct, progress, accent, theme, compact = false }) => {
  const filledUnits = pct * Math.max(0, Math.min(1, progress));
  const cols = compact ? 20 : 10;
  const rows = compact ? 5 : 10;
  const tile = compact ? 22 : 24;
  const gap = compact ? 7 : 6;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: `repeat(${cols}, ${tile}px)`,
          gridTemplateRows: `repeat(${rows}, ${tile}px)`,
          gap,
        }}
      >
        {Array.from({ length: 100 }).map((_, idx) => {
          const fill = Math.max(0, Math.min(1, filledUnits - idx));
          return (
            <div
              key={idx}
              style={{
                width: tile,
                height: tile,
                backgroundColor: theme.rule,
                borderRadius: 2,
                overflow: "hidden",
                position: "relative",
              }}
            >
              {fill > 0.01 && (
                <div
                  style={{
                    position: "absolute",
                    left: 0,
                    top: 0,
                    bottom: 0,
                    width: `${fill * 100}%`,
                    backgroundColor: accent,
                  }}
                />
              )}
            </div>
          );
        })}
      </div>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          fontFamily: FONTS.mono,
          fontSize: 17,
          fontWeight: 600,
          color: theme.muted,
          letterSpacing: 0.4,
        }}
      >
        <span>
          <strong style={{ color: accent }}>{pct.toFixed(1)}</strong> OF EVERY 100
        </span>
        <span>SHARE OF TOTAL</span>
      </div>
    </div>
  );
};

/** Compact editorial sparkline for stats backed by a dossier time series. */
const InlineSparkline: React.FC<{
  labels: string[];
  values: number[];
  progress: number;
  accent: string;
  theme: ChannelTheme;
  isPeakAndCool: boolean;
}> = ({ labels, values, progress, accent, theme, isPeakAndCool }) => {
  const W = 560;
  const H = 210;
  const padL = 22;
  const padR = 24;
  const padT = 36;
  const padB = 34;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  const minV = Math.min(...values);
  const maxV = Math.max(...values);
  const lo = Math.min(minV, 100) - (maxV - minV) * 0.1;
  const hi = maxV + (maxV - minV) * 0.12;
  const span = Math.max(1, hi - lo);
  const xFor = (i: number) => padL + (i / Math.max(1, values.length - 1)) * plotW;
  const yFor = (v: number) => padT + plotH - ((v - lo) / span) * plotH;

  let peakIdx = 0;
  for (let i = 1; i < values.length; i++) {
    if (values[i] > values[peakIdx]) peakIdx = i;
  }

  if (!isPeakAndCool) {
    // Distinct open ascending column silhouette for monotonic growth series
    const colW = Math.min(44, (plotW / values.length) * 0.64);
    return (
      <svg width={W} height={H} style={{ display: "block", overflow: "visible" }}>
        <line
          x1={padL}
          x2={padL + plotW}
          y1={padT + plotH}
          y2={padT + plotH}
          stroke={theme.ink}
          strokeWidth={2}
        />
        {values.map((v, i) => {
          const t = Math.max(0, Math.min(1, progress * values.length - i * 0.55));
          const cx = padL + ((i + 0.5) / values.length) * plotW;
          const fullH = Math.max(10, ((v - lo) / span) * plotH);
          const barH = fullH * t;
          const isLast = i === values.length - 1;
          return (
            <g key={i}>
              <rect
                x={cx - colW / 2}
                y={padT + plotH - barH}
                width={colW}
                height={barH}
                rx={2}
                fill={isLast ? accent : i >= values.length - 3 ? `${accent}B0` : theme.rule}
              />
              {(i === 0 || isLast || i === Math.floor(values.length / 2)) && (
                <text
                  x={cx}
                  y={H - 8}
                  textAnchor="middle"
                  fill={isLast ? theme.ink : theme.muted}
                  fontFamily={FONTS.mono}
                  fontSize={16}
                  fontWeight={isLast ? 700 : 600}
                >
                  {labels[i] || ""}
                </text>
              )}
            </g>
          );
        })}
      </svg>
    );
  }

  // Peak-and-cool editorial line sparkline
  const pts = values.map((v, i) => ({ x: xFor(i), y: yFor(v), v, label: labels[i] || "" }));
  const pathD = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const areaD = `${pathD} L ${pts[pts.length - 1].x.toFixed(1)} ${(padT + plotH).toFixed(1)} L ${pts[0].x.toFixed(1)} ${(padT + plotH).toFixed(1)} Z`;
  const peakPt = pts[peakIdx];
  const endPt = pts[pts.length - 1];
  const clipW = padL + progress * plotW + 10;

  return (
    <svg width={W} height={H} style={{ display: "block", overflow: "visible" }}>
      <defs>
        <clipPath id="statSparkClip">
          <rect x={0} y={0} width={clipW} height={H} />
        </clipPath>
      </defs>
      <line
        x1={padL}
        x2={padL + plotW}
        y1={yFor(values[0])}
        y2={yFor(values[0])}
        stroke={theme.rule}
        strokeWidth={1.5}
        strokeDasharray="4 5"
      />
      <line
        x1={padL}
        x2={padL + plotW}
        y1={padT + plotH}
        y2={padT + plotH}
        stroke={theme.ink}
        strokeWidth={1.8}
      />
      <path d={areaD} fill={`${accent}1C`} clipPath="url(#statSparkClip)" />
      <path
        d={pathD}
        fill="none"
        stroke={accent}
        strokeWidth={4.5}
        strokeLinecap="round"
        strokeLinejoin="round"
        clipPath="url(#statSparkClip)"
      />
      {progress > peakIdx / Math.max(1, values.length - 1) && (
        <g>
          <line
            x1={peakPt.x}
            x2={peakPt.x}
            y1={peakPt.y}
            y2={padT + plotH}
            stroke={theme.warning}
            strokeWidth={1.8}
            strokeDasharray="4 4"
          />
          <circle cx={peakPt.x} cy={peakPt.y} r={6.5} fill={theme.warning} stroke={theme.bg} strokeWidth={2.5} />
          <text
            x={peakPt.x}
            y={peakPt.y - 14}
            textAnchor="middle"
            fill={theme.warning}
            fontFamily={FONTS.mono}
            fontSize={16}
            fontWeight={700}
          >
            {`PEAK ${peakPt.label}`}
          </text>
        </g>
      )}
      {progress > 0.96 && (
        <circle cx={endPt.x} cy={endPt.y} r={7} fill={accent} stroke={theme.bg} strokeWidth={2.5} />
      )}
      {[0, peakIdx, values.length - 1]
        .filter((v, idx, arr) => arr.indexOf(v) === idx)
        .map((i) => (
          <text
            key={i}
            x={pts[i].x}
            y={H - 8}
            textAnchor="middle"
            fill={i === values.length - 1 ? theme.ink : theme.muted}
            fontFamily={FONTS.mono}
            fontSize={16}
            fontWeight={i === values.length - 1 ? 700 : 600}
          >
            {pts[i].label}
          </text>
        ))}
    </svg>
  );
};

/**
 * Bold, high-contrast Print Editorial typography slam built for 4–16 second stat_callout beats.
 * Automatically adapts layout to the underlying data shape so consecutive stat cards feel varied:
 * - Ledger list (+ embedded 10x10 share proportion grid when the new figure is a 1–99% share)
 * - Calibrated Low -> High range track when heroStat is a numeric range (e.g. "$274.8B–$337B")
 * - Peak-and-Cool sparkline OR open ascending column silhouette when backed by a dossier time series
 * - Split comparison card or monumental framed card fallback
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
  const vizProgress = interpolate(
    frame,
    [punchFrame, Math.min(beat.duration_frames - 16, punchFrame + 36)],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }
  );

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
  const sparkValues = (beat.data_payload?.sparkline_values || []) as number[];
  const sparkLabels = (beat.data_payload?.sparkline_labels || []) as string[];
  const compareNote = beat.data_payload?.compare_note as
    | { label: string; stat: string; tone?: string }
    | undefined;
  const miniSeries = beat.data_payload?.mini_series as MiniSeriesData | undefined;

  const parsedRange = parseStatRange(heroStat);
  // Only show the 100-dot share waffle when explicitly flagged as a share/frequency (never on % increases)
  const sharePct =
    beat.data_payload?.stat_kind === "share" ? parseUnsignedSharePct(heroStat) : null;

  if (ledger.length > 0 && !(compareLeft && compareRight)) {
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
          return (
            <div
              key={i}
              style={{
                display: "grid",
                gridTemplateColumns: "190px 1fr auto",
                alignItems: "baseline",
                gap: 36,
                padding: isNew ? "28px 0 24px 0" : "18px 0",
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

        {/* Visual proportion grid for unsigned 1–99% share stats (e.g. 23.1% total loss frequency) */}
        {sharePct !== null && (
          <div
            style={{
              marginTop: 34,
              padding: "24px 32px",
              backgroundColor: theme.surface,
              border: `1.5px solid ${theme.rule}`,
              borderLeft: `5px solid ${heroColor}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 36,
              opacity: statPop,
              transform: `translateY(${(1 - statPop) * 14}px)`,
            }}
          >
            <ShareWaffleGrid
              pct={sharePct}
              progress={vizProgress}
              accent={heroColor}
              theme={theme}
              compact
            />
            <div style={{ maxWidth: 420, textAlign: "right" }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 18,
                  fontWeight: 700,
                  letterSpacing: 1.1,
                  textTransform: "uppercase",
                  color: theme.muted,
                  marginBottom: 8,
                }}
              >
                PROPORTION VISUALIZED
              </div>
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 34,
                  fontWeight: 700,
                  color: theme.ink,
                  lineHeight: 1.15,
                }}
              >
                {`${Math.round(sharePct)} out of 100`}
              </div>
            </div>
          </div>
        )}
        {/* Grounded multi-year mini-chart below ledger rows (e.g. commercial claim severity trend) */}
        {sharePct === null && miniSeries && miniSeries.values.length >= 2 && (
          <div
            style={{
              marginTop: 28,
              padding: "24px 32px",
              backgroundColor: theme.surface,
              border: `1.5px solid ${theme.rule}`,
              borderLeft: `5px solid ${heroColor}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 36,
              opacity: statPop,
              transform: `translateY(${(1 - statPop) * 14}px)`,
            }}
          >
            <MiniSeriesPanel
              series={miniSeries}
              progress={vizProgress}
              accent={heroColor}
              theme={theme}
              compact
            />
            <div style={{ maxWidth: 380, textAlign: "right" }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 700,
                  letterSpacing: 1.1,
                  textTransform: "uppercase",
                  color: theme.muted,
                  marginBottom: 8,
                }}
              >
                YEAR-OVER-YEAR SHIFT
              </div>
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 30,
                  fontWeight: 700,
                  color: theme.ink,
                  lineHeight: 1.18,
                }}
              >
                {`${formatMiniVal(miniSeries.values[0], miniSeries.unit)} → ${formatMiniVal(
                  miniSeries.values[miniSeries.values.length - 1],
                  miniSeries.unit
                )}`}
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  // Calibrated Range-Bar layout for X–Y numeric ranges (e.g. $274.8B–$337B)
  if (parsedRange && !(compareLeft && compareRight)) {
    const lowPct = (parsedRange.lowNum / parsedRange.highNum) * 100;
    const barFill = interpolate(
      frame,
      [punchFrame, Math.min(beat.duration_frames - 16, punchFrame + 32)],
      [0, 1],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }
    );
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
            }}
          >
            {dateSpan}
          </div>
        )}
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
          }}
        >
          {activeHeadline}
        </div>
        <div
          style={{
            width: `${ruleWidth}%`,
            height: 2.5,
            backgroundColor: theme.ink,
            marginTop: 26,
            marginBottom: 34,
          }}
        />
        <div
          style={{
            backgroundColor: theme.surface,
            border: `1.5px solid ${theme.rule}`,
            borderLeft: `6px solid ${heroColor}`,
            padding: "40px 52px 46px 52px",
            display: "flex",
            flexDirection: "column",
            gap: 34,
            opacity: headIn,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.sans,
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: 1.1,
              textTransform: "uppercase",
              color: theme.muted,
            }}
          >
            {contextLabel}
          </div>

          {/* Balanced Low vs High Range Columns (High end visually stronger so 337B reads larger than 274.8B) */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr auto 1fr",
              alignItems: "end",
              gap: 40,
              opacity: statPop,
              transform: `translateY(${(1 - statPop) * 14}px)`,
            }}
          >
            <div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 19,
                  fontWeight: 700,
                  letterSpacing: 1.2,
                  color: theme.muted,
                  textTransform: "uppercase",
                  marginBottom: 10,
                }}
              >
                LOW ESTIMATE
              </div>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 104,
                  fontWeight: 700,
                  color: theme.warning,
                  letterSpacing: -2.5,
                  fontVariantNumeric: "tabular-nums",
                  lineHeight: 0.96,
                }}
              >
                {parsedRange.lowText}
              </div>
            </div>

            <div
              style={{
                fontFamily: FONTS.serif,
                fontSize: 42,
                fontStyle: "italic",
                color: theme.muted,
                paddingBottom: 16,
              }}
            >
              to
            </div>

            <div style={{ textAlign: "right" }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 19,
                  fontWeight: 700,
                  letterSpacing: 1.2,
                  color: heroColor,
                  textTransform: "uppercase",
                  marginBottom: 10,
                }}
              >
                HIGH ESTIMATE
              </div>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 128,
                  fontWeight: 800,
                  color: heroColor,
                  letterSpacing: -3,
                  fontVariantNumeric: "tabular-nums",
                  lineHeight: 0.94,
                }}
              >
                {parsedRange.highText}
              </div>
            </div>
          </div>

          {/* Calibrated Proportional Range Track: muted $0->Low baseline, highlighted Low->High estimate band */}
          <div style={{ position: "relative", paddingTop: 18, paddingBottom: 42 }}>
            <div
              style={{
                height: 28,
                width: "100%",
                backgroundColor: `${theme.rule}55`,
                border: `1px solid ${theme.rule}`,
                borderRadius: 2,
                position: "relative",
                overflow: "visible",
              }}
            >
              {/* Muted neutral gray baseline from $0 to Low Estimate */}
              <div
                style={{
                  position: "absolute",
                  left: 0,
                  top: 0,
                  bottom: 0,
                  width: `${lowPct * barFill}%`,
                  backgroundColor: "#D6CFC1",
                  borderRight: `2px solid ${theme.ink}`,
                }}
              />
              {/* Isolated crimson/amber estimate band from Low to High */}
              <div
                style={{
                  position: "absolute",
                  left: `${lowPct * barFill}%`,
                  top: -3,
                  bottom: -3,
                  width: `${(100 - lowPct) * barFill}%`,
                  background: `linear-gradient(90deg, ${theme.warning}, ${heroColor})`,
                  border: `1.5px solid ${theme.ink}`,
                  boxShadow: `0 2px 10px ${heroColor}33`,
                }}
              />
              {/* Band bracket label above the highlighted range */}
              <div
                style={{
                  position: "absolute",
                  left: `${lowPct + (100 - lowPct) / 2}%`,
                  top: -28,
                  transform: "translateX(-50%)",
                  fontFamily: FONTS.mono,
                  fontSize: 16,
                  fontWeight: 700,
                  letterSpacing: 0.8,
                  color: heroColor,
                  whiteSpace: "nowrap",
                  opacity: barFill > 0.7 ? 1 : 0,
                }}
              >
                ESTIMATE RANGE
              </div>
            </div>
            {/* Enlarged, collision-safe Axis Ticks */}
            <div
              style={{
                position: "relative",
                marginTop: 14,
                height: 30,
                fontFamily: FONTS.mono,
                fontSize: 24,
                fontWeight: 700,
                color: theme.muted,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              <span style={{ position: "absolute", left: 0 }}>$0</span>
              <span
                style={{
                  position: "absolute",
                  left: `${Math.min(lowPct, 74)}%`,
                  transform: "translateX(-50%)",
                  color: theme.warning,
                }}
              >
                {parsedRange.lowText}
              </span>
              <span style={{ position: "absolute", right: 0, color: heroColor }}>
                {parsedRange.highText}
              </span>
            </div>
          </div>
        </div>
        {/* Grounded multi-year mini-chart below ledger rows (e.g. commercial claim severity trend) */}
        {sharePct === null && miniSeries && miniSeries.values.length >= 2 && (
          <div
            style={{
              marginTop: 28,
              padding: "24px 32px",
              backgroundColor: theme.surface,
              border: `1.5px solid ${theme.rule}`,
              borderLeft: `5px solid ${heroColor}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 36,
              opacity: statPop,
              transform: `translateY(${(1 - statPop) * 14}px)`,
            }}
          >
            <MiniSeriesPanel
              series={miniSeries}
              progress={vizProgress}
              accent={heroColor}
              theme={theme}
              compact
            />
            <div style={{ maxWidth: 380, textAlign: "right" }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 700,
                  letterSpacing: 1.1,
                  textTransform: "uppercase",
                  color: theme.muted,
                  marginBottom: 8,
                }}
              >
                YEAR-OVER-YEAR SHIFT
              </div>
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 30,
                  fontWeight: 700,
                  color: theme.ink,
                  lineHeight: 1.18,
                }}
              >
                {`${formatMiniVal(miniSeries.values[0], miniSeries.unit)} → ${formatMiniVal(
                  miniSeries.values[miniSeries.values.length - 1],
                  miniSeries.unit
                )}`}
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  // Open frameless ascending-columns spread for monotonic series (distinct from boxed sparkline cards!)
  const hasSparkline = sparkValues.length >= 3 && sparkLabels.length === sparkValues.length;
  const sparkPeakIdx = hasSparkline
    ? sparkValues.reduce((best, v, i, arr) => (v > arr[best] ? i : best), 0)
    : 0;
  const isPeakAndCool = hasSparkline && sparkPeakIdx > 0 && sparkPeakIdx < sparkValues.length - 1;

  if (hasSparkline && !isPeakAndCool && !(compareLeft && compareRight)) {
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
        {dateSpan && (
          <div
            style={{
              fontFamily: FONTS.sans,
              fontSize: 23,
              fontWeight: 700,
              letterSpacing: 1.8,
              color: theme.muted,
              textTransform: "uppercase",
              marginBottom: 14,
              opacity: headIn,
            }}
          >
            {dateSpan}
          </div>
        )}
        <div
          style={{
            fontFamily: FONTS.serif,
            fontSize: 68,
            fontWeight: 700,
            lineHeight: 1.06,
            letterSpacing: -1.4,
            color: theme.ink,
            opacity: headlineOpacity,
          }}
        >
          {activeHeadline}
        </div>
        <div
          style={{
            width: `${ruleWidth}%`,
            height: 2.5,
            backgroundColor: theme.ink,
            marginTop: 24,
            marginBottom: 42,
          }}
        />
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 560px",
            gap: 64,
            alignItems: "center",
          }}
        >
          <div
            style={{
              opacity: statPop,
              transform: `translateY(${(1 - statPop) * 16}px)`,
            }}
          >
            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: heroStat.length > 8 ? 142 : 184,
                fontWeight: 800,
                color: heroColor,
                letterSpacing: -4,
                fontVariantNumeric: "tabular-nums",
                lineHeight: 0.92,
              }}
            >
              {heroStat}
            </div>
            <div
              style={{
                marginTop: 22,
                fontFamily: FONTS.mono,
                fontSize: 21,
                fontWeight: 600,
                letterSpacing: 0.8,
                textTransform: "uppercase",
                color: theme.muted,
              }}
            >
              {contextLabel}
            </div>
          </div>
          <div style={{ opacity: headIn }}>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 17,
                fontWeight: 700,
                letterSpacing: 1.1,
                textTransform: "uppercase",
                color: theme.muted,
                marginBottom: 10,
              }}
            >
              ANNUAL CLIMB ({sparkLabels[0]}–{sparkLabels[sparkLabels.length - 1]})
            </div>
            <InlineSparkline
              labels={sparkLabels}
              values={sparkValues}
              progress={vizProgress}
              accent={heroColor}
              theme={theme}
              isPeakAndCool={false}
            />
          </div>
        </div>
        {/* Grounded multi-year mini-chart below ledger rows (e.g. commercial claim severity trend) */}
        {sharePct === null && miniSeries && miniSeries.values.length >= 2 && (
          <div
            style={{
              marginTop: 28,
              padding: "24px 32px",
              backgroundColor: theme.surface,
              border: `1.5px solid ${theme.rule}`,
              borderLeft: `5px solid ${heroColor}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 36,
              opacity: statPop,
              transform: `translateY(${(1 - statPop) * 14}px)`,
            }}
          >
            <MiniSeriesPanel
              series={miniSeries}
              progress={vizProgress}
              accent={heroColor}
              theme={theme}
              compact
            />
            <div style={{ maxWidth: 380, textAlign: "right" }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 700,
                  letterSpacing: 1.1,
                  textTransform: "uppercase",
                  color: theme.muted,
                  marginBottom: 8,
                }}
              >
                YEAR-OVER-YEAR SHIFT
              </div>
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 30,
                  fontWeight: 700,
                  color: theme.ink,
                  lineHeight: 1.18,
                }}
              >
                {`${formatMiniVal(miniSeries.values[0], miniSeries.unit)} → ${formatMiniVal(
                  miniSeries.values[miniSeries.values.length - 1],
                  miniSeries.unit
                )}`}
              </div>
            </div>
          </div>
        )}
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

      {/* Either Split Comparison OR Framed Editorial Stage Card (+ Peak-and-Cool Sparkline or Share Grid) */}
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
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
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

          {/* Monumental Hero Figure Stage (+ optional Peak-and-Cool Sparkline or Share Grid) */}
          <div
            style={{
              minHeight: 184,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 48,
            }}
          >
            <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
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
                      height: 146,
                      backgroundColor: heroColor,
                      flexShrink: 0,
                    }}
                  />
                  <div
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: heroStat.length > 8 ? 136 : 168,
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

              {compareNote && frame >= punchFrame && (
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: 14,
                    padding: "10px 18px",
                    backgroundColor: theme.bg,
                    border: `1px solid ${theme.rule}`,
                    borderLeft: `4px solid ${semanticColor(theme, compareNote.tone || "danger")}`,
                    opacity: vizProgress,
                    alignSelf: "flex-start",
                  }}
                >
                  <span
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 20,
                      fontWeight: 600,
                      color: theme.muted,
                    }}
                  >
                    {compareNote.label}
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 24,
                      fontWeight: 800,
                      color: semanticColor(theme, compareNote.tone || "danger"),
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {compareNote.stat}
                  </span>
                </div>
              )}
            </div>

            {hasSparkline && isPeakAndCool && (
              <div style={{ flexShrink: 0 }}>
                <InlineSparkline
                  labels={sparkLabels}
                  values={sparkValues}
                  progress={vizProgress}
                  accent={heroColor}
                  theme={theme}
                  isPeakAndCool
                />
              </div>
            )}

            {!hasSparkline && sharePct !== null && (
              <div style={{ flexShrink: 0, opacity: statPop }}>
                <ShareWaffleGrid
                  pct={sharePct}
                  progress={vizProgress}
                  accent={heroColor}
                  theme={theme}
                />
              </div>
            )}

            {!hasSparkline && sharePct === null && miniSeries && miniSeries.values.length >= 2 && (
              <div style={{ flexShrink: 0, opacity: statPop }}>
                <MiniSeriesPanel
                  series={miniSeries}
                  progress={vizProgress}
                  accent={heroColor}
                  theme={theme}
                />
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
