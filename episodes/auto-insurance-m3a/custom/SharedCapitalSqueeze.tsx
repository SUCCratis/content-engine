import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { CustomSceneProps } from "../types";

// One shared capital pool drains through commercial auto claims while the personal auto price
// gauge rises in step with it, reaching the top on the cue ("can't allow thin margins anywhere else").
export const SharedCapitalSqueeze: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const cue = cueLocalFrame(beat, 1, 0.6);
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 820;

  // One eased progress value drives both the draining pool and the rising price gauge.
  const p = interpolate(frame, [6, cue + 10], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const level = 0.85 - 0.5 * p;
  const drip = p;
  const jump = p;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const poolX = 520;
  const poolY = 140;
  const poolW = 420;
  const poolH = 440;
  const fillH = poolH * level;
  const gaugeH = 160 + 230 * jump;

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        {/* shared pool */}
        <rect x={poolX} y={poolY} width={poolW} height={poolH} fill="none" stroke={theme.ink} strokeWidth={5} />
        <rect x={poolX + 5} y={poolY + poolH - fillH} width={poolW - 10} height={fillH - 5} fill={theme.surface} />
        <text x={poolX + poolW / 2} y={poolY - 26} textAnchor="middle" fontFamily={fonts.sans} fontSize={34} fontWeight={700} fill={theme.ink}>
          Shared capital cushion
        </text>

        {/* commercial drain */}
        <path d={`M ${poolX} ${poolY + poolH - 40} L 300 ${poolY + poolH - 40} L 300 720`} fill="none" stroke={theme.danger} strokeWidth={14} />
        <circle cx={300} cy={600 + 100 * ((drip * 3) % 1)} r={12} fill={theme.danger} opacity={drip > 0 && drip < 1 ? 1 : 0} />
        <text x={150} y={770} fontFamily={fonts.sans} fontSize={30} fontWeight={700} fill={theme.danger}>
          Commercial auto claims
        </text>

        {/* personal auto price gauge */}
        <line x1={1120} x2={1400} y1={700} y2={700} stroke={theme.ink} strokeWidth={3} />
        <rect x={1180} y={700 - gaugeH} width={160} height={gaugeH} fill={theme.warning} />
        <path
          d={`M 1260 ${700 - gaugeH - 70} l -40 50 h 80 z`}
          fill={theme.warning}
          opacity={jump}
        />
        <text x={1260} y={750} textAnchor="middle" fontFamily={fonts.sans} fontSize={30} fontWeight={700} fill={theme.ink}>
          Personal auto prices
        </text>
      </svg>
    </div>
  );
};
