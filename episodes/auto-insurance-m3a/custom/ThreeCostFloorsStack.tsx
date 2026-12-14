import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial schematic: three ruled ledger blocks slide in and stack beneath a steady
// renewal-price floor rule, using muted charcoal, ochre, and terracotta on warm paper.
export const ThreeCostFloorsStack: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = cueLocalFrame(beat, 1, 0.72);
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 880;
  const base = 710;
  const blockH = 124;

  const charcoal = "#3C3935";
  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const blocks = [
    {
      num: "01",
      label: "Repair Complexity",
      sub: "Sensors, ADAS calibration & total-loss math",
      fill: "#EFE4CE",
      accent: ochre,
    },
    {
      num: "02",
      label: "Litigation & Legal Costs",
      sub: "Higher verdicts, defense fees & longer claims",
      fill: "#F2DDD9",
      accent: terracotta,
    },
    {
      num: "03",
      label: "Insurer Capital Discipline",
      sub: "Rebuilding surplus after multi-year deficits",
      fill: theme.surface,
      accent: charcoal,
    },
  ];

  const times = [Math.max(10, Math.round(cue * 0.25)), Math.round(cue * 0.58), cue];
  const ins = times.map((t) => spring({ frame: frame - t, fps, config: { damping: 16, stiffness: 120 } }));

  const liftProgress = ins.reduce((acc, v) => acc + Math.max(0, Math.min(1, v)), 0);
  const restY = base - 16 - liftProgress * blockH;
  const locked = ins[blocks.length - 1] > 0.92;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <defs>
          <pattern id="tcfCharcoalHatch" width="9" height="9" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="9" stroke={charcoal} strokeWidth="1" opacity="0.14" />
          </pattern>
        </defs>

        {/* Editorial header */}
        <text x={140} y={84} fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1.4} fill={theme.muted}>
          STRUCTURAL COST SUMMARY
        </text>
        <text x={140} y={138} fontFamily={fonts.serif} fontSize={50} fontWeight={700} fill={theme.ink}>
          Three Structural Floors Beneath Every Renewal
        </text>
        <line x1={140} x2={1460} y1={162} y2={162} stroke={theme.ink} strokeWidth={1.5} />

        {/* Subtle vertical axis guide */}
        {[340, 464, 588].map((gy) => (
          <line key={gy} x1={220} x2={1380} y1={gy} y2={gy} stroke={theme.rule} strokeWidth={1} strokeDasharray="3 6" />
        ))}

        {/* Ground baseline */}
        <line x1={220} x2={1380} y1={base} y2={base} stroke={theme.ink} strokeWidth={2} />
        <text x={224} y={base + 34} fontFamily={fonts.mono} fontSize={19} fontWeight={700} letterSpacing={1} fill={theme.muted}>
          PRE-2019 BASELINE
        </text>

        {/* Three ruled ledger cards sliding into place */}
        {blocks.map((b, i) => {
          const y = base - blockH * (i + 1) + 4;
          const k = Math.min(1, ins[i]);
          return (
            <g key={b.label} transform={`translate(${(1 - k) * -520} 0)`} opacity={k}>
              <rect x={360} y={y} width={880} height={blockH - 12} fill={b.fill} stroke={theme.ink} strokeWidth={1.2} />
              {i === 2 && <rect x={360} y={y} width={880} height={blockH - 12} fill="url(#tcfCharcoalHatch)" />}
              <rect x={360} y={y} width={10} height={blockH - 12} fill={b.accent} />
              <text x={402} y={y + 66} fontFamily={fonts.mono} fontSize={26} fontWeight={700} fill={b.accent}>
                {b.num}
              </text>
              <line x1={454} x2={454} y1={y + 22} y2={y + blockH - 34} stroke={theme.rule} strokeWidth={1.2} />
              <text x={480} y={y + 52} fontFamily={fonts.serif} fontSize={34} fontWeight={700} fill={theme.ink}>
                {b.label}
              </text>
              <text x={480} y={y + 84} fontFamily={fonts.sans} fontSize={21} fontWeight={500} fill={theme.muted}>
                {b.sub}
              </text>
            </g>
          );
        })}

        {/* Renewal-price floor rule riding directly on top of the stack */}
        <line x1={240} x2={1360} y1={restY} y2={restY} stroke={terracotta} strokeWidth={4} />
        <circle cx={240} cy={restY} r={5} fill={terracotta} />
        <circle cx={1360} cy={restY} r={5} fill={terracotta} />
        <rect x={950} y={restY - 52} width={410} height={38} fill={theme.bg} stroke={terracotta} strokeWidth={1.2} />
        <text x={1155} y={restY - 26} textAnchor="middle" fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1.1} fill={terracotta}>
          {locked ? "NEW RENEWAL PRICE FLOOR" : "RENEWAL PRICE LEVEL"}
        </text>
      </svg>
    </div>
  );
};
