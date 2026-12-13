import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Three cost blocks slide in one after another (repairs, courtrooms, capital) and stack up.
// The renewal-price line waits above them, then lowers onto the top of the stack once the last
// block has landed, so it never passes through a block that is still sliding in.
export const ThreeCostFloorsStack: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = cueLocalFrame(beat, 1, 0.8);
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 820;
  const base = 720;
  const blockH = 130;

  const blocks = [
    { label: "Repair complexity", color: theme.warning },
    { label: "Legal costs", color: theme.danger },
    { label: "Insurer capital", color: theme.ink },
  ];
  // Spread the three arrivals across the sentence, the last one landing on the cue.
  const times = [Math.round(cue * 0.3), Math.round(cue * 0.62), cue];
  const ins = times.map((t) => spring({ frame: frame - t, fps, config: { damping: 16, stiffness: 120 } }));
  const stackTop = base - blockH * blocks.length;
  const settleStart = cue + 12;
  const lineY = interpolate(frame, [settleStart, settleStart + 40], [120, stackTop - 8], {
    ...clamp,
    easing: Easing.out(Easing.cubic),
  });
  const restY = lineY;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <line x1={260} x2={1340} y1={base} y2={base} stroke={theme.ink} strokeWidth={3} />
        {blocks.map((b, i) => (
          <g key={b.label} transform={`translate(${(1 - ins[i]) * -900} 0)`} opacity={ins[i]}>
            <rect x={460} y={base - blockH * (i + 1)} width={680} height={blockH - 8} fill={b.color} />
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
        <line x1={300} x2={1300} y1={restY} y2={restY} stroke={theme.danger} strokeWidth={8} />
        <text x={1310} y={restY - 18} textAnchor="end" fontFamily={fonts.sans} fontSize={34} fontWeight={700} fill={theme.danger}>
          Renewal price
        </text>
      </svg>
    </div>
  );
};
