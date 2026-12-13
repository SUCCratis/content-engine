import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// A car is written off once the repair bill passes a share of the car's value.
// Left: the car's value stands on the ground and shrinks. The dashed total-loss line sits at a
// fixed share of that value, so it sinks with it. Right: the repair bill stacks up block by block;
// the last block crosses the sinking line on the cue ("past the total-loss line") and the stamp lands.
// Blocks drop in from above onto the stack (never up from below, which passed through the blocks already placed).
// Shapes and labels only: no figures.
export const TotalLossScissors: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = Math.max(30, cueLocalFrame(beat, 1, 0.7));
  const W = 1600;
  const H = 860;
  const base = 720;
  const share = 0.72; // drawn proportion only; never labelled as a number
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };

  // Car's value: tall at first, shrinking until the cue.
  const valueH = interpolate(frame, [0, cue], [560, 330], clamp);
  const valueTop = base - valueH;
  const lineY = base - valueH * share;

  // Repair bill: two blocks early, the third lands right on the cue and pokes through the line.
  // Heights keep the crossing unambiguous: the first two (190) stay clearly under where the line ends up
  // (330 * 0.72 = 238), only the third crosses it, and the whole bill (290) stays below the car's value (330).
  const blocks = [
    { label: "Shop labor", color: theme.muted, h: 95, at: 0 },
    { label: "New parts", color: theme.warning, h: 95, at: Math.round(cue * 0.35) },
    { label: "Sensors & calibration", color: theme.danger, h: 100, at: Math.max(0, cue - 12) },
  ];
  let top = base;
  const placed = blocks.map((b) => {
    const t = spring({ frame: frame - b.at, fps, config: { damping: 15, stiffness: 120 } });
    const y = top - b.h;
    top = y;
    return { ...b, y, t };
  });
  const crossed = frame >= cue;
  const stamp = crossed ? spring({ frame: frame - cue, fps, config: { damping: 10, stiffness: 180 } }) : 0;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const vx = 520; // value bar x
  const rx = 1000; // repair stack x
  const bw = 340;

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        {/* ground */}
        <line x1={460} x2={1400} y1={base} y2={base} stroke={theme.ink} strokeWidth={3} />

        {/* car's value: stands on the ground, shrinks */}
        <rect x={vx} y={valueTop} width={bw} height={valueH} fill={theme.highlight} opacity={0.88} />
        <text x={vx + bw / 2} y={valueTop - 22} textAnchor="middle" fontFamily={fonts.sans} fontSize={36} fontWeight={700} fill={theme.highlight}>
          Car's value
        </text>
        <text x={vx + bw / 2} y={base + 54} textAnchor="middle" fontFamily={fonts.sans} fontSize={34} fontWeight={700} fill={theme.ink}>
          Worth
        </text>

        {/* total-loss line: tied to the car's value, sinks as the value falls. Drawn before the repair blocks,
            so the block that crosses it covers the line instead of the line striking through its label. */}
        <line
          x1={vx - 40}
          x2={rx + bw + 40}
          y1={lineY}
          y2={lineY}
          stroke={crossed ? theme.danger : theme.ink}
          strokeWidth={crossed ? 5 : 3}
          strokeDasharray="16 12"
        />
        <text x={vx - 56} y={lineY + 8} textAnchor="end" fontFamily={fonts.mono} fontSize={24} fontWeight={700} fill={crossed ? theme.danger : theme.ink}>
          TOTAL-LOSS LINE
        </text>

        {/* repair bill: stacks up */}
        {placed.map((b, i) => (
          <g key={b.label} transform={`translate(0 ${-(1 - Math.min(1, b.t)) * 240})`} opacity={Math.min(1, b.t)}>
            <rect x={rx} y={b.y} width={bw} height={b.h - 6} fill={b.color} />
            <text x={rx + bw / 2} y={b.y + b.h / 2 + 6} textAnchor="middle" fontFamily={fonts.sans} fontSize={27} fontWeight={700} fill={theme.bg}>
              {b.label}
            </text>
            {i === 0 ? (
              <text x={rx + bw / 2} y={base + 54} textAnchor="middle" fontFamily={fonts.sans} fontSize={34} fontWeight={700} fill={theme.ink}>
                Repair bill
              </text>
            ) : null}
          </g>
        ))}

        {/* stamp */}
        <g transform={`translate(${rx + bw / 2} ${Math.max(110, top - 90)}) rotate(-10) scale(${0.6 + 0.4 * stamp})`} opacity={stamp}>
          <rect x={-170} y={-50} width={340} height={100} fill={theme.bg} stroke={theme.danger} strokeWidth={8} />
          <text x={0} y={19} textAnchor="middle" fontFamily={fonts.sans} fontSize={54} fontWeight={800} fill={theme.danger}>
            TOTAL LOSS
          </text>
        </g>
      </svg>
    </div>
  );
};
