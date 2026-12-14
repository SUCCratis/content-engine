import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial balance-sheet schematic: commercial auto claims draining a shared
// policyholder surplus pool while personal auto pricing discipline tightens upward.
export const SharedCapitalSqueeze: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const cue = cueLocalFrame(beat, 1, 0.6);
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 880;

  const charcoal = "#3C3935";
  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const p = interpolate(frame, [6, cue + 10], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const level = 0.84 - 0.46 * p;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const poolX = 560;
  const poolY = 230;
  const poolW = 420;
  const poolH = 420;
  const fillH = poolH * level;
  const gaugeBase = 650;
  const gaugeH = 140 + 240 * p;

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <defs>
          <pattern id="scsSurplusHatch" width="10" height="10" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="10" stroke={charcoal} strokeWidth="1" opacity="0.14" />
          </pattern>
          <pattern id="scsOchreHatch" width="8" height="8" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="8" stroke={ochre} strokeWidth="1" opacity="0.22" />
          </pattern>
        </defs>

        {/* Editorial header */}
        <text x={140} y={84} fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1.4} fill={theme.muted}>
          INSURER BALANCE-SHEET MECHANICS
        </text>
        <text x={140} y={138} fontFamily={fonts.serif} fontSize={50} fontWeight={700} fill={theme.ink}>
          One Shared Capital Cushion Across Both Lines
        </text>
        <line x1={140} x2={1460} y1={162} y2={162} stroke={theme.ink} strokeWidth={1.5} />

        {/* Central Shared Policyholder Surplus Reservoir (double-ruled ledger box) */}
        <rect x={poolX - 6} y={poolY - 6} width={poolW + 12} height={poolH + 12} fill="none" stroke={theme.rule} strokeWidth={1} />
        <rect x={poolX} y={poolY} width={poolW} height={poolH} fill={theme.bg} stroke={charcoal} strokeWidth={1.8} />

        {/* Graduated scale ticks inside reservoir */}
        {[0.25, 0.5, 0.75].map((r) => (
          <g key={r}>
            <line x1={poolX} x2={poolX + 16} y1={poolY + poolH * r} y2={poolY + poolH * r} stroke={theme.muted} strokeWidth={1.2} />
            <line x1={poolX + poolW - 16} x2={poolX + poolW} y1={poolY + poolH * r} y2={poolY + poolH * r} stroke={theme.muted} strokeWidth={1.2} />
            <line x1={poolX + 20} x2={poolX + poolW - 20} y1={poolY + poolH * r} y2={poolY + poolH * r} stroke={theme.rule} strokeWidth={1} strokeDasharray="3 6" />
          </g>
        ))}

        {/* Surplus fill level */}
        <rect x={poolX + 2} y={poolY + poolH - fillH} width={poolW - 4} height={fillH - 2} fill={theme.surface} />
        <rect x={poolX + 2} y={poolY + poolH - fillH} width={poolW - 4} height={fillH - 2} fill="url(#scsSurplusHatch)" />
        <line x1={poolX} x2={poolX + poolW} y1={poolY + poolH - fillH} y2={poolY + poolH - fillH} stroke={charcoal} strokeWidth={2.5} />

        <text x={poolX + poolW / 2} y={poolY - 22} textAnchor="middle" fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1} fill={charcoal}>
          POLICYHOLDER SURPLUS
        </text>
        <text x={poolX + poolW / 2} y={poolY + poolH + 42} textAnchor="middle" fontFamily={fonts.serif} fontSize={28} fontWeight={700} fill={theme.ink}>
          Shared Carrier Capital
        </text>
        <text x={poolX + poolW / 2} y={poolY + poolH + 70} textAnchor="middle" fontFamily={fonts.mono} fontSize={17} fontWeight={600} fill={theme.muted}>
          BACKS BOTH COMMERCIAL & PERSONAL CLAIMS
        </text>

        {/* Left Outflow: Commercial Auto Claims Drain (refined ruled conduit, not chunky pipe) */}
        <path
          d={`M ${poolX} ${poolY + poolH - 54} L 280 ${poolY + poolH - 54} L 280 688`}
          fill="none"
          stroke={terracotta}
          strokeWidth={3}
        />
        <path
          d={`M ${poolX} ${poolY + poolH - 54} L 280 ${poolY + poolH - 54} L 280 688`}
          fill="none"
          stroke={terracotta}
          strokeWidth={1.2}
          strokeDasharray="6 10"
          strokeDashoffset={-p * 140}
        />
        <polygon points="272,684 280,698 288,684" fill={terracotta} />

        {/* Outflow callout card */}
        <g transform="translate(102 712)">
          <rect x={0} y={0} width={360} height={86} fill="#F2DDD9" stroke={terracotta} strokeWidth={1.2} />
          <rect x={0} y={0} width={6} height={86} fill={terracotta} />
          <text x={20} y={32} fontFamily={fonts.mono} fontSize={16} fontWeight={700} letterSpacing={0.9} fill={terracotta}>
            MULTI-YEAR DRAIN
          </text>
          <text x={20} y={64} fontFamily={fonts.serif} fontSize={26} fontWeight={700} fill={theme.ink}>
            Commercial Auto Claims
          </text>
        </g>

        {/* Connecting rule from pool to personal pricing gauge */}
        <line x1={poolX + poolW + 14} x2={1152} y1={poolY + poolH - fillH} y2={gaugeBase - gaugeH} stroke={ochre} strokeWidth={1.5} strokeDasharray="5 5" opacity={0.85} />

        {/* Right Gauge: Personal Auto Margin / Rate Floor */}
        <line x1={1130} x2={1430} y1={gaugeBase} y2={gaugeBase} stroke={theme.ink} strokeWidth={2} />
        {[260, 390, 520].map((gy) => (
          <line key={gy} x1={1130} x2={1430} y1={gy} y2={gy} stroke={theme.rule} strokeWidth={1} strokeDasharray="3 6" />
        ))}
        <rect x={1195} y={gaugeBase - gaugeH} width={170} height={gaugeH} fill="#EFE2CB" stroke={ochre} strokeWidth={1.5} />
        <rect x={1195} y={gaugeBase - gaugeH} width={170} height={gaugeH} fill="url(#scsOchreHatch)" />
        <rect x={1195} y={gaugeBase - gaugeH} width={170} height={7} fill={ochre} />

        {/* Subtle upward indicator arrow */}
        <line x1={1280} x2={1280} y1={gaugeBase - gaugeH - 18} y2={gaugeBase - gaugeH - 64} stroke={ochre} strokeWidth={2.5} opacity={p} />
        <path d={`M 1270 ${gaugeBase - gaugeH - 52} L 1280 ${gaugeBase - gaugeH - 68} L 1290 ${gaugeBase - gaugeH - 52}`} fill="none" stroke={ochre} strokeWidth={2.5} opacity={p} />

        <text x={1280} y={gaugeBase + 42} textAnchor="middle" fontFamily={fonts.serif} fontSize={28} fontWeight={700} fill={theme.ink}>
          Personal Auto Rates
        </text>
        <text x={1280} y={gaugeBase + 70} textAnchor="middle" fontFamily={fonts.mono} fontSize={17} fontWeight={700} fill={ochre}>
          TIGHTER MARGIN FLOOR
        </text>
      </svg>
    </div>
  );
};
