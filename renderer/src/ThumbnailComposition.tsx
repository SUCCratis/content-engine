import React from "react";
import { AbsoluteFill } from "remotion";
import { FONTS } from "./fonts";
import { StoryboardProps, semanticColor } from "./types";

export const ThumbnailComposition: React.FC<StoryboardProps> = ({
  channel_profile,
  thumbnail_spec,
}) => {
  const theme = channel_profile.theme;
  const accent = semanticColor(theme, thumbnail_spec.semantic_tone || "danger");
  const vals =
    thumbnail_spec.chart_values && thumbnail_spec.chart_values.length >= 2
      ? thumbnail_spec.chart_values
      : [1219, 1152, 1332, 1975, 2236, 2245, 2542];

  const minV = Math.min(...vals) * 0.85;
  const maxV = Math.max(...vals) * 1.08;
  const span = Math.max(1, maxV - minV);

  const w = 520;
  const h = 380;
  const padX = 42;
  const padY = 48;

  const pts = vals.map((v, i) => {
    const x = padX + (i / Math.max(1, vals.length - 1)) * (w - padX * 2);
    const y = h - padY - ((v - minV) / span) * (h - padY * 2);
    return { x, y, v };
  });

  const linePoints = pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const areaD = `M ${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)} ` +
    pts.slice(1).map((p) => `L ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ") +
    ` L ${pts[pts.length - 1].x.toFixed(1)} ${(h - padY).toFixed(1)} L ${pts[0].x.toFixed(1)} ${(h - padY).toFixed(1)} Z`;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        color: theme.ink,
        fontFamily: FONTS.sans,
        padding: "44px 56px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
      }}
    >
      {/* Top Editorial Masthead Rule */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: `3px solid ${theme.ink}`,
          paddingBottom: 14,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{ width: 12, height: 26, backgroundColor: accent }} />
          <span
            style={{
              fontFamily: FONTS.sans,
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: 3,
              textTransform: "uppercase",
            }}
          >
            {channel_profile.name}
          </span>
        </div>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 19,
            fontWeight: 700,
            color: theme.muted,
          }}
        >
          {thumbnail_spec.source_line || "VERIFIED DATA"}
        </span>
      </div>

      {/* Main Split Editorial Layout */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 48,
          flex: 1,
        }}
      >
        {/* Left Headline + FactGraph-Locked Crimson Badge */}
        <div style={{ flex: 1 }}>
          <div
            style={{
              display: "inline-block",
              padding: "10px 20px",
              backgroundColor: accent,
              color: "#FFFFFF",
              fontFamily: FONTS.mono,
              fontSize: 30,
              fontWeight: 700,
              letterSpacing: 1,
              marginBottom: 22,
            }}
          >
            {thumbnail_spec.stat_badge}
          </div>

          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 84,
              fontWeight: 800,
              lineHeight: 0.98,
              letterSpacing: -2,
              color: theme.ink,
            }}
          >
            {thumbnail_spec.headline}
          </div>

          <div
            style={{
              marginTop: 22,
              fontFamily: FONTS.sans,
              fontSize: 26,
              fontWeight: 500,
              color: theme.muted,
              lineHeight: 1.3,
            }}
          >
            {thumbnail_spec.subtext}
          </div>
        </div>

        {/* Right Labeled Print Curve (explicit start -> end values!) */}
        <div
          style={{
            width: w,
            borderLeft: `2px solid ${theme.rule}`,
            paddingLeft: 28,
          }}
        >
          <svg width={w - 28} height={h} viewBox={`0 0 ${w} ${h}`} style={{ overflow: "visible" }}>
            <defs>
              <linearGradient id="thumbArea" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={accent} stopOpacity={0.2} />
                <stop offset="100%" stopColor={accent} stopOpacity={0.0} />
              </linearGradient>
            </defs>

            {/* Hairline baseline */}
            <line
              x1={padX}
              x2={w - padX}
              y1={h - padY}
              y2={h - padY}
              stroke={theme.ink}
              strokeWidth={2.5}
            />
            <path d={areaD} fill="url(#thumbArea)" />
            <polyline
              fill="none"
              stroke={accent}
              strokeWidth={10}
              strokeLinecap="round"
              strokeLinejoin="round"
              points={linePoints}
            />

            {/* Start point + explicit FactGraph label */}
            <circle cx={pts[0].x} cy={pts[0].y} r={9} fill={theme.ink} />
            <text
              x={pts[0].x}
              y={h - 10}
              textAnchor="start"
              fill={theme.muted}
              fontFamily={FONTS.mono}
              fontSize={22}
              fontWeight={700}
            >
              {thumbnail_spec.start_label}
            </text>

            {/* End point + explicit FactGraph label */}
            <circle
              cx={pts[pts.length - 1].x}
              cy={pts[pts.length - 1].y}
              r={13}
              fill={accent}
              stroke={theme.bg}
              strokeWidth={4}
            />
            <text
              x={pts[pts.length - 1].x}
              y={pts[pts.length - 1].y - 24}
              textAnchor="end"
              fill={accent}
              fontFamily={FONTS.mono}
              fontSize={28}
              fontWeight={700}
            >
              {thumbnail_spec.end_label}
            </text>
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};
