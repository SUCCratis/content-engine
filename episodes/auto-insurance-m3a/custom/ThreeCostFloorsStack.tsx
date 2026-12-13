import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Three cost blocks slide in one after another (repairs, courtrooms, capital) and stack up.
// The renewal-price bar rides dynamically on top of the stack, pushed steadily higher as each
// cost block slides underneath it — showing directly how all three hold the new floor in place.
export const ThreeCostFloorsStack: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = cueLocalFrame(beat, 1, 0.72);
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 820;
  const base = 710;
  const blockH = 132;

  const blocks = [
    { label: "Repair complexity", color: theme.warning },
    { label: "Legal costs", color: theme.danger },
    { label: "Insurer capital", color: theme.ink },
  ];

  // Spread the three arrivals across the sentence, the third landing right on the cue.
  const times = [Math.max(10, Math.round(cue * 0.25)), Math.round(cue * 0.58), cue];
  const ins = times.map((t) => spring({ frame: frame - t, fps, config: { damping: 16, stiffness: 120 } }));

  // Each block's arrival smoothly lifts the renewal-price bar by one block height (zero floating gap)
  const liftProgress = ins.reduce((acc, v) => acc + Math.max(0, Math.min(1, v)), 0);
  const restY = base - 10 - liftProgress * blockH;
  const locked = ins[blocks.length - 1] > 0.92;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        {/* Ground baseline */}
        <line x1={240} x2={1360} y1={base} y2={base} stroke={theme.ink} strokeWidth={3} />
        <text x={244} y={base + 34} fontFamily={fonts.mono} fontSize={22} fontWeight={600} fill={theme.muted}>
          PRE-SURGE BASELINE
        </text>

        {/* Three cost blocks sliding in under the rising floor */}
        {blocks.map((b, i) => (
          <g key={b.label} transform={`translate(${(1 - ins[i]) * -900} 0)`} opacity={ins[i]}>
            <rect x={440} y={base - blockH * (i + 1)} width={720} height={blockH - 8} rx={3} fill={b.color} />
            <text
              x={800}
              y={base - blockH * (i + 1) + blockH / 2 + 10}
              textAnchor="middle"
              fontFamily={fonts.sans}
              fontSize={40}
              fontWeight={700}
              fill={theme.bg}
            >
              {b.label}
            </text>
          </g>
        ))}

        {/* Renewal-price bar riding directly on top of the stack */}
        <line x1={280} x2={1320} y1={restY} y2={restY} stroke={theme.danger} strokeWidth={8} strokeLinecap="round" />
        <text x={1320} y={restY - 20} textAnchor="end" fontFamily={fonts.sans} fontSize={36} fontWeight={800} fill={theme.danger}>
          {locked ? "Renewal price floor" : "Renewal price"}
        </text>
      </svg>
    </div>
  );
};
