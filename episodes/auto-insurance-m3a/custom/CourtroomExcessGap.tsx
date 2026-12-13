import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// A claim bar fills, outside funding flows into a calendar (cases dragging on for years, settled
// or not), and the legal layers stack on top of the claim as the narrator names "defense fees and
// higher settlement demands".
export const CourtroomExcessGap: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = Math.max(20, cueLocalFrame(beat, 1, 0.55)); // a cue on the first word would give interpolate() a zero-width range
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 820;
  const base = 700;

  const claimH = interpolate(frame, [4, Math.max(10, cue * 0.5)], [0, 230], clamp);
  const flow = interpolate(frame, [cue * 0.35, cue * 0.85], [0, 1], clamp);
  const layer1 = spring({ frame: frame - cue, fps, config: { damping: 15, stiffness: 120 } });
  const layer2 = spring({ frame: frame - cue - Math.round(0.6 * fps), fps, config: { damping: 15, stiffness: 120 } });
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const barX = 980;
  const barW = 300;
  const claimTop = base - claimH;
  const l1H = 170 * layer1;
  const l2H = 170 * layer2;

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <line x1={200} x2={1420} y1={base} y2={base} stroke={theme.ink} strokeWidth={3} />

        {/* outside funding -> gavel */}
        <text x={230} y={250} fontFamily={fonts.sans} fontSize={32} fontWeight={700} fill={theme.warning}>
          Outside funding
        </text>
        <path
          d={`M 260 290 C 420 290, 470 420, 600 430`}
          fill="none"
          stroke={theme.warning}
          strokeWidth={10}
          strokeDasharray="520"
          strokeDashoffset={520 * (1 - flow)}
          strokeLinecap="round"
        />
        {/* calendar: the case drags on year after year; days fill in as the funding arrives */}
        <g transform="translate(700 450)" opacity={0.25 + 0.75 * flow}>
          <rect x={-100} y={-90} width={200} height={180} fill={theme.bg} stroke={theme.ink} strokeWidth={6} />
          <rect x={-100} y={-90} width={200} height={46} fill={theme.ink} />
          <rect x={-60} y={-108} width={14} height={34} rx={5} fill={theme.ink} />
          <rect x={46} y={-108} width={14} height={34} rx={5} fill={theme.ink} />
          {Array.from({ length: 9 }, (_, k) => (
            <rect
              key={k}
              x={-76 + (k % 3) * 56}
              y={-24 + Math.floor(k / 3) * 40}
              width={40}
              height={28}
              fill={theme.warning}
              opacity={flow > (k + 1) / 10 ? 0.9 : 0.18}
            />
          ))}
        </g>
        <text x={700} y={600} textAnchor="middle" fontFamily={fonts.sans} fontSize={30} fontWeight={700} fill={theme.ink} opacity={flow}>
          Years in the system
        </text>
        <path
          d={`M 790 470 L ${barX - 20} ${base - 260}`}
          stroke={theme.danger}
          strokeWidth={6}
          strokeDasharray="10 10"
          opacity={layer1}
        />

        {/* claim + legal layers */}
        <rect x={barX} y={claimTop} width={barW} height={claimH} fill={theme.ink} />
        <text x={barX + barW / 2} y={base + 46} textAnchor="middle" fontFamily={fonts.sans} fontSize={32} fontWeight={700} fill={theme.ink}>
          The claim
        </text>
        <rect x={barX} y={claimTop - l1H} width={barW} height={l1H} fill={theme.danger} opacity={0.75} />
        <rect x={barX} y={claimTop - l1H - l2H} width={barW} height={l2H} fill={theme.danger} />
        <text x={barX + barW + 24} y={claimTop - l1H / 2 + 10} fontFamily={fonts.sans} fontSize={30} fontWeight={700} fill={theme.danger} opacity={layer1}>
          Defense fees
        </text>
        <text x={barX + barW + 24} y={claimTop - l1H - l2H / 2 + 10} fontFamily={fonts.sans} fontSize={30} fontWeight={700} fill={theme.danger} opacity={layer2}>
          Higher settlements
        </text>
      </svg>
    </div>
  );
};
