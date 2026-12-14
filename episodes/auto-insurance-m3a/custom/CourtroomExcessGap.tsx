import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial schematic: how outside litigation funding extends claim duration and stacks
// defense fees + higher settlement demands onto the base claim cost.
export const CourtroomExcessGap: React.FC<CustomSceneProps> = ({ beat, theme, fonts, cueLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = Math.max(20, cueLocalFrame(beat, 1, 0.55));
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const W = 1600;
  const H = 880;
  const base = 710;

  const charcoal = "#3C3935";
  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const claimH = interpolate(frame, [4, Math.max(12, cue * 0.5)], [0, 210], {
    ...clamp,
    easing: Easing.out(Easing.cubic),
  });
  const flow = interpolate(frame, [cue * 0.32, cue * 0.85], [0, 1], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const layer1 = spring({ frame: frame - cue, fps, config: { damping: 16, stiffness: 120 } });
  const layer2 = spring({ frame: frame - cue - Math.round(0.55 * fps), fps, config: { damping: 16, stiffness: 120 } });
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp);

  const barX = 950;
  const barW = 300;
  const claimTop = base - claimH;
  const l1H = 148 * Math.min(1, layer1);
  const l2H = 148 * Math.min(1, layer2);

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", opacity: fadeIn }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "92%", height: "auto" }}>
        <defs>
          <pattern id="cegSlateHatch" width="9" height="9" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="9" stroke={charcoal} strokeWidth="1" opacity="0.18" />
          </pattern>
          <pattern id="cegCrimsonHatch" width="8" height="8" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="8" stroke={terracotta} strokeWidth="1" opacity="0.22" />
          </pattern>
        </defs>

        {/* Editorial header */}
        <text x={140} y={84} fontFamily={fonts.mono} fontSize={20} fontWeight={700} letterSpacing={1.4} fill={theme.muted}>
          LITIGATION COST MULTIPLIER
        </text>
        <text x={140} y={138} fontFamily={fonts.serif} fontSize={50} fontWeight={700} fill={theme.ink}>
          How Prolonged Suits Compound Claim Costs
        </text>
        <line x1={140} x2={1460} y1={162} y2={162} stroke={theme.ink} strokeWidth={1.5} />

        {/* Subtle reference rules */}
        {[260, 410, 560].map((gy) => (
          <line key={gy} x1={900} x2={1460} y1={gy} y2={gy} stroke={theme.rule} strokeWidth={1} strokeDasharray="3 6" />
        ))}
        <line x1={140} x2={1460} y1={base} y2={base} stroke={theme.ink} strokeWidth={2} />

        {/* Step 01: Outside Litigation Funding ledger box */}
        <g transform="translate(140 245)">
          <rect x={0} y={0} width={270} height={116} fill={theme.surface} stroke={theme.ink} strokeWidth={1.2} />
          <rect x={0} y={0} width={6} height={116} fill={ochre} />
          <text x={22} y={32} fontFamily={fonts.mono} fontSize={16} fontWeight={700} letterSpacing={1} fill={ochre}>
            01 · CAPITAL INPUT
          </text>
          <text x={22} y={68} fontFamily={fonts.serif} fontSize={28} fontWeight={700} fill={theme.ink}>
            Outside Funding
          </text>
          <text x={22} y={96} fontFamily={fonts.sans} fontSize={18} fontWeight={500} fill={theme.muted}>
            Finances longer holdouts
          </text>
        </g>

        {/* Fine curved conduit from funding -> docket calendar */}
        <path
          d="M 410 303 C 470 303, 470 430, 520 430"
          fill="none"
          stroke={ochre}
          strokeWidth={2.5}
          strokeDasharray="320"
          strokeDashoffset={320 * (1 - flow)}
        />
        <polygon
          points="514,423 526,430 514,437"
          fill={ochre}
          opacity={flow > 0.9 ? 1 : 0}
        />

        {/* Step 02: Archival Court Docket Calendar (thin 1.5px rules, parchment fill) */}
        <g transform="translate(530 315)" opacity={0.35 + 0.65 * flow}>
          <rect x={0} y={0} width={270} height={240} fill={theme.surface} stroke={theme.ink} strokeWidth={1.5} />
          <rect x={0} y={0} width={270} height={42} fill={charcoal} />
          <text x={135} y={27} textAnchor="middle" fontFamily={fonts.mono} fontSize={17} fontWeight={700} letterSpacing={1.1} fill={theme.bg}>
            02 · DOCKET DURATION
          </text>
          {/* 3x3 quarter ledger grid */}
          {Array.from({ length: 9 }, (_, k) => {
            const col = k % 3;
            const row = Math.floor(k / 3);
            const active = flow > (k + 1) / 10;
            return (
              <g key={k}>
                <rect
                  x={22 + col * 78}
                  y={60 + row * 52}
                  width={68}
                  height={40}
                  fill={active ? "#EFE0C3" : theme.bg}
                  stroke={active ? ochre : theme.rule}
                  strokeWidth={1.2}
                />
                <text
                  x={56 + col * 78}
                  y={86 + row * 52}
                  textAnchor="middle"
                  fontFamily={fonts.mono}
                  fontSize={16}
                  fontWeight={700}
                  fill={active ? ochre : theme.muted}
                >
                  {`Q${(k % 4) + 1}`}
                </text>
              </g>
            );
          })}
          <text x={135} y={272} textAnchor="middle" fontFamily={fonts.serif} fontSize={26} fontWeight={700} fill={theme.ink}>
            Years in the System
          </text>
        </g>

        {/* Fine dashed transfer arrow into stacked legal costs */}
        <line
          x1={800}
          x2={barX - 18}
          y1={435}
          y2={base - 290}
          stroke={terracotta}
          strokeWidth={2}
          strokeDasharray="6 6"
          opacity={Math.min(1, layer1)}
        />
        <circle cx={barX - 16} cy={base - 292} r={4.5} fill={terracotta} opacity={Math.min(1, layer1)} />

        {/* Step 03: Claim + Legal Cost Stack (ruled editorial layers, zero solid black slab) */}
        <rect x={barX} y={claimTop} width={barW} height={claimH} fill={theme.surface} stroke={charcoal} strokeWidth={1.5} />
        <rect x={barX} y={claimTop} width={barW} height={claimH} fill="url(#cegSlateHatch)" />
        <rect x={barX} y={claimTop} width={8} height={claimH} fill={charcoal} />
        <text x={barX + barW / 2} y={claimTop + claimH / 2 + 7} textAnchor="middle" fontFamily={fonts.sans} fontSize={24} fontWeight={700} fill={theme.ink} opacity={claimH > 80 ? 1 : 0}>
          Underlying Claim
        </text>
        <text x={barX + barW / 2} y={base + 42} textAnchor="middle" fontFamily={fonts.serif} fontSize={28} fontWeight={700} fill={theme.ink}>
          Total Payout Cost
        </text>

        {/* Layer 1: Multi-year defense fees */}
        {l1H > 2 && (
          <g opacity={Math.min(1, layer1)}>
            <rect x={barX} y={claimTop - l1H} width={barW} height={l1H} fill="#EFE2CB" stroke={ochre} strokeWidth={1.5} />
            <rect x={barX} y={claimTop - l1H} width={8} height={l1H} fill={ochre} />
            <line x1={barX + barW} x2={barX + barW + 22} y1={claimTop - l1H / 2} y2={claimTop - l1H / 2} stroke={ochre} strokeWidth={1.5} />
            <text x={barX + barW + 30} y={claimTop - l1H / 2 - 4} fontFamily={fonts.mono} fontSize={16} fontWeight={700} fill={ochre}>
              + LEGAL OVERHEAD
            </text>
            <text x={barX + barW + 30} y={claimTop - l1H / 2 + 22} fontFamily={fonts.serif} fontSize={26} fontWeight={700} fill={theme.ink}>
              Defense Fees
            </text>
          </g>
        )}

        {/* Layer 2: Higher settlement demands */}
        {l2H > 2 && (
          <g opacity={Math.min(1, layer2)}>
            <rect x={barX} y={claimTop - l1H - l2H} width={barW} height={l2H} fill="#F2DDD9" stroke={terracotta} strokeWidth={1.5} />
            <rect x={barX} y={claimTop - l1H - l2H} width={barW} height={l2H} fill="url(#cegCrimsonHatch)" />
            <rect x={barX} y={claimTop - l1H - l2H} width={8} height={l2H} fill={terracotta} />
            <line x1={barX + barW} x2={barX + barW + 22} y1={claimTop - l1H - l2H / 2} y2={claimTop - l1H - l2H / 2} stroke={terracotta} strokeWidth={1.5} />
            <text x={barX + barW + 30} y={claimTop - l1H - l2H / 2 - 4} fontFamily={fonts.mono} fontSize={16} fontWeight={700} fill={terracotta}>
              + VERDICT PRESSURE
            </text>
            <text x={barX + barW + 30} y={claimTop - l1H - l2H / 2 + 22} fontFamily={fonts.serif} fontSize={26} fontWeight={700} fill={theme.ink}>
              Higher Settlements
            </text>
          </g>
        )}
      </svg>
    </div>
  );
};
