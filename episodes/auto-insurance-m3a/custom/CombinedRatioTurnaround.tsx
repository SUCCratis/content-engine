import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial chart showing U.S. Personal Auto Combined Ratio recovery (2022-2024)
// from S&P Global Market Intelligence (Insurance Journal, Aug 2024) — columns synced to spoken numbers.
export const CombinedRatioTurnaround: React.FC<CustomSceneProps> = ({ beat, theme, fonts, wordLocalFrame }) => {
  const frame = useCurrentFrame();
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const fadeIn = interpolate(frame, [0, 12], [0, 1], clamp);
  const axisDraw = interpolate(frame, [6, 34], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const breakEvenDraw = interpolate(frame, [24, 52], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const legendIn = interpolate(frame, [42, 66], [0, 1], clamp);

  const terracotta = "#B83A2D";
  const ochre = "#B87314";
  const forest = theme.positive;

  const t2022 = wordLocalFrame(beat, "112.2", 0.60, 6);
  const t2023 = wordLocalFrame(beat, "104.9", 0.73, 6);
  const t2024 = wordLocalFrame(beat, "98.4", 0.91, 6);

  const data = [
    { year: "2022", val: 112.2, tag: "UNDERWRITING LOSS", color: terracotta, fill: "#F2DDD9", delay: t2022 },
    { year: "2023", val: 104.9, tag: "LOSS NARROWING", color: ochre, fill: "#EFE2CB", delay: t2023 },
    { year: "2024", val: 98.4, tag: "BACK IN PROFIT", color: forest, fill: "#DCEAE2", delay: t2024 },
  ];

  const W = 1520;
  const H = 590;
  const padL = 120;
  const padR = 230;
  const padT = 56;
  const padB = 96;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const minY = 90;
  const maxY = 118;
  const yFor = (v: number) => padT + plotH - ((v - minY) / (maxY - minY)) * plotH;
  const ticks = [90, 95, 100, 105, 110, 115];
  const colW = 210;
  const y100 = yFor(100);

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
        THE OTHER SIDE OF THE LEDGER · PERSONAL AUTO COMBINED RATIO
      </div>
      <div
        style={{
          fontFamily: fonts.serif,
          fontSize: 54,
          fontWeight: 700,
          letterSpacing: -1.1,
          color: theme.ink,
          lineHeight: 1.06,
        }}
      >
        Rate Hikes Pushed Carriers Back Into Profit by 2024
      </div>
      <div style={{ width: "100%", height: 2, backgroundColor: theme.ink, marginTop: 18, marginBottom: 16 }} />

      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: "auto", overflow: "visible" }}>
        {/* Gridlines & break-even rule draw cleanly on lead-in */}
        {ticks.map((tk) => {
          const y = yFor(tk);
          const isBreakEven = tk === 100;
          const lineProg = isBreakEven ? breakEvenDraw : axisDraw;
          return (
            <g key={tk} opacity={lineProg}>
              <line
                x1={padL}
                x2={padL + plotW * lineProg}
                y1={y}
                y2={y}
                stroke={isBreakEven ? theme.ink : theme.rule}
                strokeWidth={isBreakEven ? 2.2 : 1}
                strokeDasharray={isBreakEven ? "10 7" : "3 6"}
              />
              <text
                x={padL - 18}
                y={y + 7}
                textAnchor="end"
                fontFamily={fonts.mono}
                fontSize={22}
                fontWeight={isBreakEven ? 700 : 600}
                fill={isBreakEven ? theme.ink : theme.muted}
              >
                {tk.toFixed(0)}
              </text>
            </g>
          );
        })}

        {/* Break-even callout on right gutter */}
        <g opacity={legendIn}>
          <text x={padL + plotW + 18} y={y100 - 16} fontFamily={fonts.mono} fontSize={18} fontWeight={700} fill={terracotta}>
            ▲ ABOVE 100 = LOSS
          </text>
          <text x={padL + plotW + 18} y={y100 + 8} fontFamily={fonts.mono} fontSize={17} fontWeight={700} fill={theme.ink}>
            100 · BREAK-EVEN
          </text>
          <text x={padL + plotW + 18} y={y100 + 34} fontFamily={fonts.mono} fontSize={18} fontWeight={700} fill={forest}>
            ▼ BELOW 100 = PROFIT
          </text>
        </g>

        {/* Bottom baseline */}
        <line x1={padL} x2={padL + plotW * axisDraw} y1={padT + plotH} y2={padT + plotH} stroke={theme.ink} strokeWidth={1.8} />

        {/* Columns synced to spoken cues (112.2, 104.9, 98.4) */}
        {data.map((d, i) => {
          const t = interpolate(frame, [d.delay, d.delay + 24], [0, 1], {
            ...clamp,
            easing: Easing.out(Easing.cubic),
          });
          const labelIn = interpolate(frame, [d.delay - 4, d.delay + 12], [0, 1], clamp);
          const cx = padL + ((i + 0.5) / data.length) * plotW;
          const targetY = yFor(d.val);
          const fullH = padT + plotH - targetY;
          const h = fullH * t;
          const y = padT + plotH - h;
          return (
            <g key={d.year}>
              {h > 0.5 && (
                <>
                  <rect
                    x={cx - colW / 2}
                    y={y}
                    width={colW}
                    height={h}
                    fill={d.fill}
                    stroke={d.color}
                    strokeWidth={1.6}
                  />
                  <rect x={cx - colW / 2} y={y} width={colW} height={Math.min(8, h)} fill={d.color} />
                </>
              )}
              <text
                x={cx}
                y={d.val < 100 ? y + 58 : y - 16}
                textAnchor="middle"
                fontFamily={fonts.sans}
                fontSize={48}
                fontWeight={800}
                fill={d.color}
                opacity={t}
              >
                {d.val.toFixed(1)}
              </text>
              <text
                x={cx}
                y={padT + plotH + 40}
                textAnchor="middle"
                fontFamily={fonts.serif}
                fontSize={32}
                fontWeight={700}
                fill={theme.ink}
                opacity={labelIn}
              >
                {d.year}
              </text>
              <text
                x={cx}
                y={padT + plotH + 68}
                textAnchor="middle"
                fontFamily={fonts.mono}
                fontSize={16}
                fontWeight={700}
                fill={d.color}
                opacity={labelIn}
              >
                {d.tag}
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
        Source: S&P Global Market Intelligence (2024 U.S. P&C Insurance Market Report, via Insurance Journal, Aug 2024)
      </div>
    </div>
  );
};
