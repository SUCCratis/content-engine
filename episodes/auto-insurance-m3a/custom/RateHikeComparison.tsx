import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial 3-column animated comparison chart synced to spoken cues:
// 2023 (+14.4%), 2024 (+12.8%), April 2024 12-month CPI peak (+22.6%).
export const RateHikeComparison: React.FC<CustomSceneProps> = ({ beat, theme, fonts, wordLocalFrame }) => {
  const frame = useCurrentFrame();
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const fadeIn = interpolate(frame, [0, 12], [0, 1], clamp);
  const axisDraw = interpolate(frame, [6, 32], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const t2023 = wordLocalFrame(beat, "14.4", 0.34, 6);
  const t2024 = wordLocalFrame(beat, "12.8", 0.55, 6);
  const tPeak = wordLocalFrame(beat, "22.6", 0.74, 6);

  const bars = [
    {
      label: "2023 Annual",
      sub: "Personal Auto Rates",
      source: "Risk & Insurance / AM Best",
      val: 14.4,
      display: "+14.4%",
      color: ochre,
      fill: "#EFE2CB",
      delay: t2023,
    },
    {
      label: "2024 Annual",
      sub: "Personal Auto Rates",
      source: "Risk & Insurance / AM Best",
      val: 12.8,
      display: "+12.8%",
      color: ochre,
      fill: "#EFE2CB",
      delay: t2024,
    },
    {
      label: "April 2024 Peak",
      sub: "12-Month CPI Surge",
      source: "BLS CUUR0000SETE",
      val: 22.6,
      display: "+22.6%",
      color: terracotta,
      fill: "#F2DDD9",
      delay: tPeak,
    },
  ];

  const W = 1520;
  const H = 620;
  const padL = 110;
  const padR = 60;
  const padT = 64;
  const padB = 118;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const maxY = 25;
  const yFor = (v: number) => padT + plotH - (v / maxY) * plotH;
  const ticks = [0, 5, 10, 15, 20, 25];
  const colW = 240;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: "68px 96px 64px 96px",
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        opacity: fadeIn,
      }}
    >
      <div
        style={{
          fontFamily: fonts.mono,
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 1.4,
          color: theme.muted,
          marginBottom: 10,
        }}
      >
        PERSONAL AUTO RATE INCREASES · 2023–2024
      </div>
      <div
        style={{
          fontFamily: fonts.serif,
          fontSize: 56,
          fontWeight: 700,
          letterSpacing: -1.2,
          color: theme.ink,
          lineHeight: 1.05,
        }}
      >
        Back-to-Back Double-Digit Hikes & the April 2024 Peak
      </div>
      <div style={{ width: "100%", height: 2, backgroundColor: theme.ink, marginTop: 18, marginBottom: 18 }} />

      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: "auto", overflow: "visible" }}>
        <defs>
          <pattern id="rhcCrimsonHatch" width="9" height="9" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="9" stroke={terracotta} strokeWidth="1" opacity="0.22" />
          </pattern>
        </defs>

        {/* Horizontal gridlines + Y-axis labels */}
        {ticks.map((tk) => {
          const y = yFor(tk);
          return (
            <g key={tk} opacity={axisDraw}>
              <line
                x1={padL}
                x2={padL + plotW * axisDraw}
                y1={y}
                y2={y}
                stroke={tk === 0 ? theme.ink : theme.rule}
                strokeWidth={tk === 0 ? 2 : 1}
                strokeDasharray={tk === 0 ? undefined : "4 6"}
              />
              <text
                x={padL - 18}
                y={y + 7}
                textAnchor="end"
                fontFamily={fonts.mono}
                fontSize={22}
                fontWeight={600}
                fill={theme.muted}
              >
                {tk === 0 ? "0%" : `+${tk}%`}
              </text>
            </g>
          );
        })}

        {/* Spoken-cue animated columns */}
        {bars.map((b, i) => {
          const t = interpolate(frame, [b.delay, b.delay + 24], [0, 1], {
            ...clamp,
            easing: Easing.out(Easing.cubic),
          });
          const labelIn = interpolate(frame, [b.delay - 4, b.delay + 12], [0, 1], clamp);
          const cx = padL + ((i + 0.5) / bars.length) * plotW;
          const fullH = (b.val / maxY) * plotH;
          const h = fullH * t;
          const y = padT + plotH - h;
          const isPeak = i === 2;
          return (
            <g key={b.label}>
              {h > 0.5 && (
                <>
                  <rect
                    x={cx - colW / 2}
                    y={y}
                    width={colW}
                    height={h}
                    fill={b.fill}
                    stroke={b.color}
                    strokeWidth={1.6}
                  />
                  {isPeak && (
                    <rect x={cx - colW / 2} y={y} width={colW} height={h} fill="url(#rhcCrimsonHatch)" />
                  )}
                  <rect x={cx - colW / 2} y={y} width={colW} height={Math.min(8, h)} fill={b.color} />
                </>
              )}

              {/* Value label above bar */}
              <text
                x={cx}
                y={y - 18}
                textAnchor="middle"
                fontFamily={fonts.sans}
                fontSize={isPeak ? 54 : 46}
                fontWeight={800}
                fill={b.color}
                opacity={t}
              >
                {b.display}
              </text>

              {/* X-axis category labels */}
              <text
                x={cx}
                y={padT + plotH + 40}
                textAnchor="middle"
                fontFamily={fonts.serif}
                fontSize={30}
                fontWeight={700}
                fill={theme.ink}
                opacity={labelIn}
              >
                {b.label}
              </text>
              <text
                x={cx}
                y={padT + plotH + 68}
                textAnchor="middle"
                fontFamily={fonts.sans}
                fontSize={20}
                fontWeight={600}
                fill={theme.muted}
                opacity={labelIn}
              >
                {b.sub}
              </text>
              <text
                x={cx}
                y={padT + plotH + 94}
                textAnchor="middle"
                fontFamily={fonts.mono}
                fontSize={16}
                fontWeight={600}
                fill={theme.muted}
                opacity={labelIn}
              >
                {b.source}
              </text>
            </g>
          );
        })}
      </svg>

      <div
        style={{
          marginTop: 12,
          fontFamily: fonts.mono,
          fontSize: 17,
          fontWeight: 600,
          color: theme.muted,
        }}
      >
        Sources: Risk & Insurance / AM Best (2023–2024 annual rate hikes); U.S. BLS CUUR0000SETE (April 2024 12-month peak)
      </div>
    </div>
  );
};
