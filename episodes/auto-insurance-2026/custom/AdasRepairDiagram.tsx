import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

/**
 * Episode-local bespoke Print Editorial mechanism diagram:
 * Visualizes why a low-speed bumper tap jumped from $650 (plastic cover) to $4,200+ (ADAS sensors + calibration).
 */
export const AdasRepairDiagram: React.FC<CustomSceneProps> = ({
  beat,
  theme,
  fonts,
  cueLocalFrame,
  semanticColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stage1 = cueLocalFrame(beat, 1, 0.15); // 2015 plastic bumper ($650)
  const stage2 = cueLocalFrame(beat, 2, 0.45); // Embedded radar/ultrasonic/camera hardware
  const stage3 = cueLocalFrame(beat, 3, 0.72); // Calibration + $4,200 total shock

  const baseIn = spring({ frame: Math.max(0, frame - Math.min(stage1, 6)), fps, config: { damping: 16 } });
  const sensorsIn =
    frame >= stage2
      ? spring({ frame: frame - stage2, fps, config: { damping: 14, stiffness: 120 } })
      : 0;
  const totalIn =
    frame >= stage3
      ? spring({ frame: frame - stage3, fps, config: { damping: 14, stiffness: 130 } })
      : 0;

  const danger = semanticColor(theme, "danger");
  const warning = semanticColor(theme, "warning");
  const positive = semanticColor(theme, "positive");

  const counterVal = Math.round(
    interpolate(totalIn, [0, 1], [650, 4200], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );

  const lineItems = [
    { label: "Painted Bumper Cover", cost: "$650", tone: "neutral", active: baseIn > 0.05 },
    { label: "Forward Radar Module", cost: "$1,450", tone: "warning", active: sensorsIn > 0.1 },
    { label: "4× Ultrasonic Sensors + Harness", cost: "$1,180", tone: "warning", active: sensorsIn > 0.2 },
    { label: "Mandatory ADAS Calibration", cost: "$920", tone: "danger", active: totalIn > 0.05 },
  ];

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between", paddingTop: 14, paddingBottom: 14 }}>
      {/* Editorial Title */}
      <div>
        <div
          style={{
            fontFamily: fonts.serif,
            fontSize: 54,
            fontWeight: 700,
            color: theme.ink,
            lineHeight: 1.06,
            letterSpacing: -1,
          }}
        >
          {beat.headline || "Inside a $4,200 minor bumper repair"}
        </div>
        <div style={{ fontFamily: fonts.sans, fontSize: 22, color: theme.muted, marginTop: 8 }}>
          {beat.sublabel || "Embedded ADAS hardware turned simple body work into sensor calibration"}
        </div>
      </div>

      {/* Asymmetric Print Schematic (Left SVG Front Bumper + Right Cost Ledger) */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1.15fr 1fr",
          gap: 64,
          flex: 1,
          alignItems: "center",
          marginTop: 22,
        }}
      >
        {/* Left: Clean Print Editorial SVG Front Bumper Schematic */}
        <div style={{ borderRight: `1.5px solid ${theme.rule}`, paddingRight: 44 }}>
          <svg width={760} height={420} viewBox="0 0 760 420" style={{ display: "block", margin: "0 auto" }}>
            {/* Top baseline label */}
            <text x={380} y={28} textAnchor="middle" fill={theme.muted} fontFamily={fonts.mono} fontSize={17} fontWeight={700}>
              FRONT BUMPER HARDWARE SCHEMATIC (TOP-DOWN)
            </text>

            {/* Bumper Outer Shell (appears at stage 1) */}
            <g opacity={baseIn}>
              <path
                d="M 90 250 Q 110 130 380 124 Q 650 130 670 250 L 635 280 Q 380 245 125 280 Z"
                fill={theme.surface}
                stroke={theme.ink}
                strokeWidth={3}
              />
              <path
                d="M 150 245 Q 380 212 610 245"
                fill="none"
                stroke={theme.rule}
                strokeWidth={2}
                strokeDasharray="6 6"
              />
              <text x={380} y={316} textAnchor="middle" fill={theme.muted} fontFamily={fonts.sans} fontSize={18} fontWeight={600}>
                2015 Baseline: Plastic Cover ($650)
              </text>
            </g>

            {/* Stage 2: Forward Radar + Ultrasonic Sensors */}
            {sensorsIn > 0.02 && (
              <g opacity={sensorsIn}>
                {/* Radar cone */}
                <path
                  d="M 380 148 L 285 52 L 475 52 Z"
                  fill={`${danger}1E`}
                  stroke={danger}
                  strokeWidth={1.5}
                  strokeDasharray="5 5"
                />
                {/* Center radar module */}
                <rect x={346} y={134} width={68} height={36} fill={danger} />
                <text x={380} y={157} textAnchor="middle" fill="#FFFFFF" fontFamily={fonts.mono} fontSize={14} fontWeight={700}>
                  RADAR
                </text>

                {/* 4 Ultrasonic sensors along bumper arc */}
                {[
                  { cx: 175, cy: 196 },
                  { cx: 268, cy: 158 },
                  { cx: 492, cy: 158 },
                  { cx: 585, cy: 196 },
                ].map((pt, idx) => (
                  <g key={idx}>
                    <circle cx={pt.cx} cy={pt.cy} r={11} fill={warning} stroke={theme.bg} strokeWidth={3} />
                    <circle cx={pt.cx} cy={pt.cy} r={22} fill="none" stroke={warning} strokeWidth={1.5} opacity={0.5} />
                  </g>
                ))}

                {/* Callout labels */}
                <text x={120} y={108} textAnchor="middle" fill={warning} fontFamily={fonts.mono} fontSize={16} fontWeight={700}>
                  ULTRASONIC (4×)
                </text>
                <line x1={150} y1={118} x2={172} y2={182} stroke={warning} strokeWidth={2} />

                <text x={635} y={108} textAnchor="middle" fill={warning} fontFamily={fonts.mono} fontSize={16} fontWeight={700}>
                  CAMERA HARNESS
                </text>
                <line x1={610} y1={118} x2={588} y2={182} stroke={warning} strokeWidth={2} />
              </g>
            )}

            {/* Stage 3: Calibration Target Banner */}
            {totalIn > 0.02 && (
              <g opacity={totalIn}>
                <rect x={210} y={346} width={340} height={44} fill={danger} />
                <text x={380} y={374} textAnchor="middle" fill="#FFFFFF" fontFamily={fonts.mono} fontSize={18} fontWeight={700}>
                  REQUIRES SHOP ADAS CALIBRATION
                </text>
              </g>
            )}
          </svg>
        </div>

        {/* Right: Staged Print Cost Breakdown Ledger */}
        <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: `2px solid ${theme.ink}`, paddingBottom: 14 }}>
            <span style={{ fontFamily: fonts.mono, fontSize: 19, fontWeight: 700, color: theme.muted, letterSpacing: 1.5 }}>
              MINOR FRONT-END REPAIR
            </span>
            <span
              style={{
                fontFamily: fonts.mono,
                fontSize: 54,
                fontWeight: 700,
                color: totalIn > 0.1 ? danger : positive,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              ${(totalIn > 0.05 ? counterVal : 650).toLocaleString()}
            </span>
          </div>

          {lineItems.map((item, idx) => (
            <div
              key={idx}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "baseline",
                paddingBottom: 14,
                borderBottom: `1px solid ${theme.rule}`,
                opacity: item.active ? 1 : 0.18,
              }}
            >
              <span style={{ fontFamily: fonts.sans, fontSize: 23, fontWeight: item.active ? 600 : 400, color: theme.ink }}>
                {item.label}
              </span>
              <span
                style={{
                  fontFamily: fonts.mono,
                  fontSize: 25,
                  fontWeight: 700,
                  color: semanticColor(theme, item.tone),
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {item.cost}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
