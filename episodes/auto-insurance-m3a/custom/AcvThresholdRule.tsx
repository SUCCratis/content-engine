import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial schematic prelude to TotalLossScissors:
// Explains the Actual Cash Value (ACV) vs. fixed Total-Loss Threshold rule in warm charcoal,
// ochre, and muted terracotta, synced to spoken narration with zero invented numbers.
export const AcvThresholdRule: React.FC<CustomSceneProps> = ({ beat, theme, fonts, wordLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const W = 1600;
  const H = 880;
  const base = 710;
  const valueH = 500;
  const share = 0.72;
  const valueTop = base - valueH;
  const lineY = base - valueH * share;

  const charcoal = "#3C3935";
  const charcoalSoft = "#EAE4D7";
  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const vx = 470;
  const rx = 980;
  const bw = 360;

  const tRepair = wordLocalFrame(beat, "repair", 0.34, 6);
  const tCross = wordLocalFrame(beat, "crosses", 0.45, 4);
  const tThreshold = wordLocalFrame(beat, "threshold", 0.58, 4);

  const acvIn = interpolate(frame, [4, 24], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const ruleDraw = interpolate(frame, [16, 40], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

  const baseRepairH = 260;
  const excessRepairH = 148;
  const repairBaseP = interpolate(frame, [tRepair, tRepair + 20], [0, 1], {
    ...clamp,
    easing: Easing.out(Easing.cubic),
  });
  const repairExcessP = interpolate(frame, [tCross, tCross + 24], [0, 1], {
    ...clamp,
    easing: Easing.out(Easing.cubic),
  });

  const baseHNow = baseRepairH * repairBaseP;
  const excessHNow = excessRepairH * repairExcessP;
  const totalRepairTop = base - baseHNow - excessHNow;
  const crossed = totalRepairTop <= lineY + 2;
  const stampAt = Math.max(tCross + 14, tThreshold);
  const stamp = frame >= stampAt ? spring({ frame: frame - stampAt, fps, config: { damping: 13, stiffness: 170 } }) : 0;

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <defs>
          <pattern id="acvHatch" width="10" height="10" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="10" stroke={charcoal} strokeWidth="1" opacity="0.16" />
          </pattern>
          <pattern id="acvCrimsonHatch" width="8" height="8" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="8" stroke={terracotta} strokeWidth="1" opacity="0.22" />
          </pattern>
        </defs>

        {/* Editorial header */}
        <text x={140} y={84} fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1.4} fill={theme.muted}>
          HOW INSURERS DECIDE TO WRITE OFF A CAR
        </text>
        <text x={140} y={138} fontFamily={fonts.serif} fontSize={50} fontWeight={700} fill={theme.ink}>
          The Actual Cash Value Threshold Rule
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

        {/* Left column: Pre-2022 Actual Cash Value */}
        <g opacity={acvIn}>
          <rect x={vx} y={valueTop} width={bw} height={valueH} fill={charcoalSoft} stroke={charcoal} strokeWidth={1.5} />
          <rect x={vx} y={valueTop} width={bw} height={valueH} fill="url(#acvHatch)" />
          <rect x={vx} y={valueTop} width={bw} height={8} fill={charcoal} />
          <text x={vx + bw / 2} y={valueTop - 20} textAnchor="middle" fontFamily={fonts.mono} fontSize={22} fontWeight={700} letterSpacing={0.8} fill={charcoal}>
            ACTUAL CASH VALUE
          </text>
          <text x={vx + bw / 2} y={lineY + 148} textAnchor="middle" fontFamily={fonts.serif} fontSize={28} fontWeight={700} fill={charcoal}>
            Pre-Crash
          </text>
          <text x={vx + bw / 2} y={lineY + 184} textAnchor="middle" fontFamily={fonts.serif} fontSize={28} fontWeight={700} fill={charcoal}>
            Market Value
          </text>
          <text x={vx + bw / 2} y={base + 44} textAnchor="middle" fontFamily={fonts.serif} fontSize={30} fontWeight={700} fill={theme.ink}>
            Actual Cash Value
          </text>
          <text x={vx + bw / 2} y={base + 72} textAnchor="middle" fontFamily={fonts.mono} fontSize={18} fontWeight={600} fill={theme.muted}>
            HIGH RESALE CUSHION (2022)
          </text>
        </g>

        {/* Fixed Total-Loss Threshold dashed rule */}
        <g opacity={ruleDraw}>
          <line
            x1={vx - 44}
            x2={vx - 44 + (rx + bw + 88 - vx) * ruleDraw}
            y1={lineY}
            y2={lineY}
            stroke={crossed ? terracotta : charcoal}
            strokeWidth={crossed ? 2.6 : 1.8}
            strokeDasharray="10 8"
          />
          <rect
            x={140}
            y={lineY - 24}
            width={266}
            height={48}
            fill={theme.bg}
            stroke={crossed ? terracotta : theme.rule}
            strokeWidth={1.3}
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
            FIXED THRESHOLD
          </text>
        </g>

        {/* Right column: Repair Bill rising past the threshold */}
        {baseHNow > 0.5 && (
          <g>
            <rect
              x={rx}
              y={base - baseHNow}
              width={bw}
              height={baseHNow}
              fill="#EFE4CE"
              stroke={theme.ink}
              strokeWidth={1.3}
            />
            <rect x={rx} y={base - baseHNow} width={8} height={baseHNow} fill={ochre} />
            <text
              x={rx + bw / 2}
              y={base - baseHNow / 2 + 8}
              textAnchor="middle"
              fontFamily={fonts.sans}
              fontSize={24}
              fontWeight={700}
              fill={theme.ink}
              opacity={repairBaseP}
            >
              Repair Estimate
            </text>
          </g>
        )}

        {excessHNow > 0.5 && (
          <g>
            <rect
              x={rx}
              y={base - baseHNow - excessHNow}
              width={bw}
              height={excessHNow}
              fill="#F1DDD9"
              stroke={terracotta}
              strokeWidth={1.5}
            />
            <rect
              x={rx}
              y={base - baseHNow - excessHNow}
              width={bw}
              height={excessHNow}
              fill="url(#acvCrimsonHatch)"
            />
            <rect x={rx} y={base - baseHNow - excessHNow} width={8} height={excessHNow} fill={terracotta} />
            <text
              x={rx + bw / 2}
              y={base - baseHNow - excessHNow / 2 + 8}
              textAnchor="middle"
              fontFamily={fonts.mono}
              fontSize={21}
              fontWeight={700}
              fill={terracotta}
              opacity={repairExcessP}
            >
              CROSSES THRESHOLD
            </text>
          </g>
        )}

        <text x={rx + bw / 2} y={base + 44} textAnchor="middle" fontFamily={fonts.serif} fontSize={30} fontWeight={700} fill={theme.ink}>
          Repair Bill
        </text>
        <text
          x={rx + bw / 2}
          y={base + 72}
          textAnchor="middle"
          fontFamily={fonts.mono}
          fontSize={18}
          fontWeight={600}
          fill={crossed ? terracotta : theme.muted}
        >
          {crossed ? "EXCEEDS THRESHOLD → WRITTEN OFF" : "BELOW THRESHOLD → REPAIRABLE"}
        </text>

        {/* Archival editorial stamp */}
        <g
          transform={`translate(${rx + bw / 2} ${Math.max(216, totalRepairTop - 74)}) rotate(-5) scale(${0.78 + 0.22 * stamp})`}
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
