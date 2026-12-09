import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

export const SplitLedgerComparison: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stage1Frame = cueLocalFrame(beat, 1, 0.14);
  const stage2Frame = cueLocalFrame(beat, 2, 0.52);
  const stage3Frame = cueLocalFrame(beat, 3, 0.78);

  const leftIn = spring({
    frame: Math.max(0, frame - Math.min(stage1Frame, 6)),
    fps,
    config: { damping: 16, stiffness: 120 },
  });

  const rightActive = frame >= stage2Frame;
  const rightIn = rightActive
    ? spring({
        frame: frame - stage2Frame,
        fps,
        config: { damping: 15, stiffness: 115 },
      })
    : 0;

  const counterProgress = rightActive
    ? interpolate(frame, [stage2Frame, stage2Frame + 24], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

  const deltaIn =
    frame >= stage3Frame
      ? spring({
          frame: frame - stage3Frame,
          fps,
          config: { damping: 14, stiffness: 140 },
        })
      : rightActive && (beat.cues || []).length < 3
        ? spring({
            frame: Math.max(0, frame - (stage2Frame + 14)),
            fps,
            config: { damping: 14, stiffness: 130 },
          })
        : 0;

  const leftDim = rightActive ? interpolate(rightIn, [0, 1], [1, 0.52]) : 1;

  const leftEyebrow = beat.data_payload?.left_eyebrow || "BASELINE";
  const leftValue = beat.data_payload?.left_value || "";
  const leftUnit = beat.data_payload?.left_unit || "";
  const leftRows: Array<{ label: string; value: string }> = beat.data_payload?.left_rows || [];

  const rightEyebrow = beat.data_payload?.right_eyebrow || "CURRENT";
  const fromNum = Number(beat.data_payload?.right_from_num ?? 100);
  const toNum = Number(beat.data_payload?.right_to_num ?? 150);
  const decimals = Number(beat.data_payload?.decimals ?? 0);
  const rightPrefix = beat.data_payload?.right_prefix ?? "";
  const rightUnit = beat.data_payload?.right_unit ?? "";
  const rightColor = semanticColor(theme, beat.data_payload?.right_tone || "danger");
  const deltaBadge = beat.data_payload?.delta_badge || "";
  const rightRows: Array<{ label: string; value: string }> = beat.data_payload?.right_rows || [];

  const rawCurrent = fromNum + (toNum - fromNum) * counterProgress;
  const formattedCurrent =
    decimals > 0
      ? rawCurrent.toLocaleString(undefined, {
          minimumFractionDigits: decimals,
          maximumFractionDigits: decimals,
        })
      : Math.round(rawCurrent).toLocaleString();

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between", padding: "68px 96px 60px 96px", boxSizing: "border-box" }}>
      <div>
        <div
          style={{
            fontFamily: FONTS.serif,
            fontSize: 56,
            fontWeight: 700,
            color: theme.ink,
            lineHeight: 1.06,
            letterSpacing: -1,
          }}
        >
          {beat.headline}
        </div>
        <div style={{ fontFamily: FONTS.sans, fontSize: 22, color: theme.muted, marginTop: 8 }}>
          {beat.sublabel}
        </div>
      </div>

      {/* Asymmetric Two-Column Print Ledger separated by a Hairline Rule */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 2px 1fr",
          gap: 56,
          flex: 1,
          alignItems: "center",
          marginTop: 24,
        }}
      >
        {/* Left Baseline Column */}
        <div
          style={{
            opacity: leftIn * leftDim,
            transform: `translateY(${(1 - leftIn) * 20}px)`,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 20,
              fontWeight: 700,
              letterSpacing: 2,
              color: theme.muted,
              paddingBottom: 12,
              borderBottom: `2px solid ${theme.ink}`,
            }}
          >
            {leftEyebrow}
          </div>

          <div
            style={{
              marginTop: 28,
              fontFamily: FONTS.mono,
              fontSize: 96,
              fontWeight: 700,
              color: theme.ink,
              letterSpacing: -3,
              fontVariantNumeric: "tabular-nums",
              lineHeight: 1,
            }}
          >
            {leftValue}
            <span style={{ fontSize: 32, color: theme.muted, fontWeight: 500 }}>{leftUnit}</span>
          </div>

          <div style={{ marginTop: 36, display: "flex", flexDirection: "column", gap: 16 }}>
            {leftRows.map((row, idx) => (
              <div
                key={idx}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  paddingBottom: 12,
                  borderBottom: `1px solid ${theme.rule}`,
                  fontSize: 22,
                }}
              >
                <span style={{ color: theme.muted, fontWeight: 500 }}>{row.label}</span>
                <span style={{ fontFamily: FONTS.mono, fontWeight: 700, color: theme.ink }}>
                  {row.value}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Center Hairline Divider */}
        <div style={{ width: 2, height: "78%", backgroundColor: theme.rule }} />

        {/* Right Transition Column — appears cleanly on Cue 2 (zero faint pre-reveal ghost) */}
        <div style={{ minHeight: 320 }}>
          {rightActive && (
            <div
              style={{
                opacity: rightIn,
                transform: `translateY(${(1 - rightIn) * 18}px)`,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  letterSpacing: 2,
                  color: rightColor,
                  paddingBottom: 12,
                  borderBottom: `2px solid ${rightColor}`,
                }}
              >
                {rightEyebrow}
              </div>
              <div
                style={{
                  marginTop: 28,
                  fontFamily: FONTS.mono,
                  fontSize: 102,
                  fontWeight: 700,
                  color: rightColor,
                  letterSpacing: -3,
                  fontVariantNumeric: "tabular-nums",
                  lineHeight: 1,
                }}
              >
                {rightPrefix}
                {formattedCurrent}
                <span style={{ fontSize: 32, color: theme.muted, fontWeight: 500 }}>{rightUnit}</span>
              </div>

              {deltaBadge && deltaIn > 0.02 && (
                <div
                  style={{
                    display: "inline-block",
                    marginTop: 18,
                    padding: "6px 16px",
                    backgroundColor: rightColor,
                    color: "#FFFFFF",
                    fontFamily: FONTS.mono,
                    fontSize: 22,
                    fontWeight: 700,
                    opacity: deltaIn,
                    transform: `translateY(${(1 - deltaIn) * 10}px)`,
                  }}
                >
                  {deltaBadge}
                </div>
              )}

              <div style={{ marginTop: 28, display: "flex", flexDirection: "column", gap: 16 }}>
                {rightRows.map((row, idx) => (
                  <div
                    key={idx}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      paddingBottom: 12,
                      borderBottom: `1px solid ${theme.rule}`,
                      fontSize: 22,
                    }}
                  >
                    <span style={{ color: theme.muted, fontWeight: 500 }}>{row.label}</span>
                    <span style={{ fontFamily: FONTS.mono, fontWeight: 700, color: theme.ink }}>
                      {row.value}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
