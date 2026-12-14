import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial forensic split: AM Best 2024 Commercial Auto Physical Damage (+$1.5B, 88.6 CR)
// vs. Commercial Auto Liability (-$6.4B, 113.0 CR) and top-20 carrier combined ratios.
// Every panel is synced to its spoken cue.
export const CommercialLiabilitySplit: React.FC<CustomSceneProps> = ({ beat, theme, fonts, wordLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const fadeIn = interpolate(frame, [0, 12], [0, 1], clamp);

  const terracotta = "#B83A2D";
  const forest = theme.positive;
  const ochre = "#B87314";

  const tProfit = wordLocalFrame(beat, "1.5", 0.28, 6);
  const tLoss = wordLocalFrame(beat, "6.4", 0.57, 6);
  const tSentry = wordLocalFrame(beat, "sentry", 0.80, 6);
  const tChubb = wordLocalFrame(beat, "chubb", 0.83, 6);
  const tState = wordLocalFrame(beat, "state", 0.86, 6);

  const leftIn = spring({ frame: frame - tProfit, fps, config: { damping: 18, stiffness: 135 } });
  const rightIn = spring({ frame: frame - tLoss, fps, config: { damping: 18, stiffness: 135 } });
  const panelIn = spring({ frame: frame - Math.max(0, tSentry - 14), fps, config: { damping: 18, stiffness: 130 } });

  const carriers = [
    { name: "Sentry Insurance", cr: 130.0, at: tSentry },
    { name: "Chubb", cr: 126.2, at: tChubb },
    { name: "State Farm", cr: 123.6, at: tState },
  ];

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: "68px 96px 68px 96px",
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        opacity: fadeIn,
      }}
    >
      <div
        style={{
          fontFamily: fonts.mono,
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 1.4,
          color: theme.muted,
          marginBottom: 10,
        }}
      >
        INSIDE THE 2024 COMMERCIAL AUTO DEFICIT · AM BEST
      </div>
      <div
        style={{
          fontFamily: fonts.serif,
          fontSize: 54,
          fontWeight: 700,
          letterSpacing: -1.1,
          color: theme.ink,
          lineHeight: 1.06,
        }}
      >
        Physical Damage Made Money—Liability Bled Billions
      </div>
      <div style={{ width: "100%", height: 2, backgroundColor: theme.ink, marginTop: 18, marginBottom: 30 }} />

      {/* Top two-column ledger split (clean paper on lead-in, cards spring in on spoken cues) */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 36, marginBottom: 32 }}>
        <div style={{ position: "relative", minHeight: 214 }}>
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundColor: "#E4ECE6",
              border: `1.5px solid ${forest}`,
              borderLeft: `7px solid ${forest}`,
              padding: "28px 34px",
              opacity: leftIn,
              transform: `translateY(${(1 - leftIn) * 14}px)`,
            }}
          >
            <div style={{ fontFamily: fonts.mono, fontSize: 18, fontWeight: 700, letterSpacing: 1, color: forest }}>
              COMMERCIAL PHYSICAL DAMAGE · 2024
            </div>
            <div
              style={{
                fontFamily: fonts.sans,
                fontSize: 84,
                fontWeight: 800,
                color: forest,
                letterSpacing: -2.5,
                lineHeight: 1.02,
                marginTop: 10,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              +$1.5B
            </div>
            <div style={{ fontFamily: fonts.serif, fontSize: 26, fontWeight: 600, color: theme.ink, marginTop: 10 }}>
              Underwriting profit · <strong>88.6</strong> combined ratio
            </div>
          </div>
        </div>

        <div style={{ position: "relative", minHeight: 214 }}>
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundColor: "#F2DDD9",
              border: `1.5px solid ${terracotta}`,
              borderLeft: `7px solid ${terracotta}`,
              padding: "28px 34px",
              opacity: rightIn,
              transform: `translateY(${(1 - rightIn) * 14}px)`,
            }}
          >
            <div style={{ fontFamily: fonts.mono, fontSize: 18, fontWeight: 700, letterSpacing: 1, color: terracotta }}>
              COMMERCIAL AUTO LIABILITY · 2024
            </div>
            <div
              style={{
                fontFamily: fonts.sans,
                fontSize: 84,
                fontWeight: 800,
                color: terracotta,
                letterSpacing: -2.5,
                lineHeight: 1.02,
                marginTop: 10,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              −$6.4B
            </div>
            <div style={{ fontFamily: fonts.serif, fontSize: 26, fontWeight: 600, color: theme.ink, marginTop: 10 }}>
              Underwriting loss · <strong>113.0</strong> combined ratio
            </div>
          </div>
        </div>
      </div>

      {/* Bottom panel: Major carriers >120 combined ratio in 2024 */}
      <div style={{ position: "relative", minHeight: 152 }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: theme.surface,
            border: `1.2px solid ${theme.rule}`,
            borderLeft: `6px solid ${ochre}`,
            padding: "24px 32px",
            opacity: panelIn,
            transform: `translateY(${(1 - panelIn) * 12}px)`,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "baseline",
              marginBottom: 18,
            }}
          >
            <span style={{ fontFamily: fonts.mono, fontSize: 18, fontWeight: 700, letterSpacing: 1, color: theme.muted }}>
              14 OF TOP 20 COMMERCIAL WRITERS EXCEEDED 100 IN 2024 · HIGHEST COMBINED RATIOS
            </span>
            <span style={{ fontFamily: fonts.mono, fontSize: 17, fontWeight: 700, color: terracotta }}>
              100 = BREAK-EVEN
            </span>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 44 }}>
            {carriers.map((c) => {
              const barP = interpolate(frame, [c.at, c.at + 20], [0, 1], {
                ...clamp,
                easing: Easing.out(Easing.cubic),
              });
              const pct = ((c.cr - 100) / 35) * 100;
              return (
                <div key={c.name} style={{ opacity: barP }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 8 }}>
                    <span style={{ fontFamily: fonts.serif, fontSize: 26, fontWeight: 700, color: theme.ink }}>
                      {c.name}
                    </span>
                    <span style={{ fontFamily: fonts.mono, fontSize: 30, fontWeight: 700, color: terracotta }}>
                      {c.cr.toFixed(1)}
                    </span>
                  </div>
                  <div style={{ height: 14, width: "100%", backgroundColor: `${theme.rule}80`, border: `1px solid ${theme.rule}` }}>
                    <div style={{ height: "100%", width: `${pct * barP}%`, backgroundColor: terracotta }} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <div
        style={{
          marginTop: 18,
          fontFamily: fonts.mono,
          fontSize: 17,
          fontWeight: 600,
          color: theme.muted,
        }}
      >
        Source: AM Best ("Stuck in Reverse: Commercial Auto Losses Keep Mounting", via Insurance Journal, Sept 2025)
      </div>
    </div>
  );
};
