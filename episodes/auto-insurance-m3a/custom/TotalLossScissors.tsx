import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial schematic: falling vehicle cash value vs. rising stacked repair costs.
// Uses muted charcoal, ochre, and terracotta with fine 1px ruled borders and subtle hatching.
export const TotalLossScissors: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = Math.max(30, cueLocalFrame(beat, 1, 0.7));
  const W = 1600;
  const H = 880;
  const base = 710;
  const share = 0.72;
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };

  const charcoal = "#3C3935";
  const charcoalSoft = "#EAE4D7";
  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const valueH = interpolate(frame, [0, cue], [500, 310], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const valueTop = base - valueH;
  const lineY = base - valueH * share;

  const blocks = [
    { code: "01", label: "Shop labor", fill: "#E6DFD1", bar: "#5A554E", text: theme.ink, h: 92, at: 0 },
    { code: "02", label: "Replacement parts", fill: "#EFE4CE", bar: ochre, text: theme.ink, h: 92, at: Math.round(cue * 0.34) },
    { code: "03", label: "Sensors & calibration", fill: "#F1DDD9", bar: terracotta, text: theme.ink, h: 98, at: Math.max(0, cue - 12) },
  ];
  let top = base;
  const placed = blocks.map((b) => {
    const t = spring({ frame: frame - b.at, fps, config: { damping: 16, stiffness: 120 } });
    const y = top - b.h;
    top = y;
    return { ...b, y, t };
  });
  const crossed = frame >= cue;
  const stamp = crossed ? spring({ frame: frame - cue, fps, config: { damping: 12, stiffness: 170 } }) : 0;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const vx = 470;
  const rx = 980;
  const bw = 360;

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <defs>
          <pattern id="tlsHatch" width="10" height="10" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="10" stroke={charcoal} strokeWidth="1" opacity="0.16" />
          </pattern>
          <pattern id="tlsCrimsonHatch" width="8" height="8" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="8" stroke={terracotta} strokeWidth="1" opacity="0.22" />
          </pattern>
        </defs>

        {/* Editorial header */}
        <text x={140} y={84} fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1.4} fill={theme.muted}>
          REPAIR-VS-REPLACEMENT MECHANISM
        </text>
        <text x={140} y={138} fontFamily={fonts.serif} fontSize={50} fontWeight={700} fill={theme.ink}>
          The Total-Loss Scissors
        </text>
        <line x1={140} x2={1460} y1={162} y2={162} stroke={theme.ink} strokeWidth={1.5} />

        {/* Subtle chart gridlines */}
        {[0.25, 0.5, 0.75].map((r) => {
          const gy = base - 500 * r;
          return (
            <line
              key={r}
              x1={420}
              x2={1400}
              y1={gy}
              y2={gy}
              stroke={theme.rule}
              strokeWidth={1}
              strokeDasharray="3 6"
            />
          );
        })}

        {/* Ground baseline */}
        <line x1={420} x2={1400} y1={base} y2={base} stroke={theme.ink} strokeWidth={2} />

        {/* Car's cash value column: warm charcoal-ruled ledger block (zero royal blue) */}
        <rect x={vx} y={valueTop} width={bw} height={valueH} fill={charcoalSoft} stroke={charcoal} strokeWidth={1.5} />
        <rect x={vx} y={valueTop} width={bw} height={valueH} fill="url(#tlsHatch)" />
        <rect x={vx} y={valueTop} width={bw} height={8} fill={charcoal} />
        <text x={vx + bw / 2} y={valueTop - 20} textAnchor="middle" fontFamily={fonts.mono} fontSize={22} fontWeight={700} letterSpacing={0.8} fill={charcoal}>
          VEHICLE CASH VALUE
        </text>
        {/* Downward indicator tick */}
        <line x1={vx + bw / 2} x2={vx + bw / 2} y1={valueTop + 26} y2={valueTop + 76} stroke={charcoal} strokeWidth={1.5} opacity={0.65} />
        <path d={`M ${vx + bw / 2 - 7} ${valueTop + 66} L ${vx + bw / 2} ${valueTop + 78} L ${vx + bw / 2 + 7} ${valueTop + 66}`} fill="none" stroke={charcoal} strokeWidth={1.5} opacity={0.65} />
        <text x={vx + bw / 2} y={base + 44} textAnchor="middle" fontFamily={fonts.serif} fontSize={30} fontWeight={700} fill={theme.ink}>
          Actual Cash Value
        </text>
        <text x={vx + bw / 2} y={base + 72} textAnchor="middle" fontFamily={fonts.mono} fontSize={18} fontWeight={600} fill={theme.muted}>
          COOLING POST-2022
        </text>

        {/* Sinking Total-Loss Threshold line */}
        <line
          x1={vx - 44}
          x2={rx + bw + 44}
          y1={lineY}
          y2={lineY}
          stroke={crossed ? terracotta : charcoal}
          strokeWidth={crossed ? 2.5 : 1.8}
          strokeDasharray="10 8"
        />
        <rect
          x={140}
          y={lineY - 22}
          width={266}
          height={44}
          fill={theme.bg}
          stroke={crossed ? terracotta : theme.rule}
          strokeWidth={1.2}
        />
        <text
          x={273}
          y={lineY + 7}
          textAnchor="middle"
          fontFamily={fonts.mono}
          fontSize={20}
          fontWeight={700}
          letterSpacing={0.8}
          fill={crossed ? terracotta : charcoal}
        >
          TOTAL-LOSS THRESHOLD
        </text>

        {/* Stacked Repair Bill ledger cards */}
        {placed.map((b, i) => (
          <g key={b.label} transform={`translate(0 ${-(1 - Math.min(1, b.t)) * 180})`} opacity={Math.min(1, b.t)}>
            <rect x={rx} y={b.y} width={bw} height={b.h - 6} fill={b.fill} stroke={theme.ink} strokeWidth={1.2} />
            {i === 2 && <rect x={rx} y={b.y} width={bw} height={b.h - 6} fill="url(#tlsCrimsonHatch)" />}
            <rect x={rx} y={b.y} width={8} height={b.h - 6} fill={b.bar} />
            <text x={rx + 26} y={b.y + b.h / 2 + 5} fontFamily={fonts.mono} fontSize={18} fontWeight={700} fill={b.bar}>
              {b.code}
            </text>
            <text x={rx + 68} y={b.y + b.h / 2 + 6} fontFamily={fonts.sans} fontSize={25} fontWeight={700} fill={b.text}>
              {b.label}
            </text>
          </g>
        ))}

        <text x={rx + bw / 2} y={base + 44} textAnchor="middle" fontFamily={fonts.serif} fontSize={30} fontWeight={700} fill={theme.ink}>
          Repair Estimate
        </text>
        <text x={rx + bw / 2} y={base + 72} textAnchor="middle" fontFamily={fonts.mono} fontSize={18} fontWeight={600} fill={terracotta}>
          CLIMBING EVERY YEAR
        </text>

        {/* Archival editorial stamp */}
        <g
          transform={`translate(${rx + bw / 2} ${Math.max(230, top - 64)}) rotate(-6) scale(${0.78 + 0.22 * stamp})`}
          opacity={stamp}
        >
          <rect x={-160} y={-40} width={320} height={80} fill={theme.bg} stroke={terracotta} strokeWidth={3} />
          <rect x={-152} y={-32} width={304} height={64} fill="none" stroke={terracotta} strokeWidth={1} />
          <text x={0} y={13} textAnchor="middle" fontFamily={fonts.mono} fontSize={36} fontWeight={700} letterSpacing={3} fill={terracotta}>
            TOTAL LOSS
          </text>
        </g>
      </svg>
    </div>
  );
};
