import React from "react";
import { Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CustomSceneProps } from "../types";

// Print-editorial itemized ADAS repair cost breakdown (AAA Repair Cost Study, Dec 2023).
// Every dollar and share figure is verified in 01_dossier.json and revealed on its spoken cue.
// Ends with a ~2.5-3s editorial cutaway hold of the sensor illustration over the $684 rear-bump clause.
export const AdasRepairBreakdown: React.FC<CustomSceneProps> = ({ beat, theme, fonts, wordLocalFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
  const fadeIn = interpolate(frame, [0, 12], [0, 1], clamp);

  const terracotta = "#B83A2D";
  const ochre = "#B87314";

  const t37 = wordLocalFrame(beat, "37.6", 0.34, 6);
  const t1540 = wordLocalFrame(beat, "1,540", 0.47, 6);
  const t1067 = wordLocalFrame(beat, "1,067", 0.62, 6);
  const t684 = wordLocalFrame(beat, "684", 0.78, 6);
  const tReplaceRaw = wordLocalFrame(beat, "replace", 0.87, 4);
  const tCutaway = Math.max(t684 + 54, tReplaceRaw);

  const rows = [
    {
      item: "Front Radar & Distance Sensors",
      context: "Minor front collision · 13.2% of total repair",
      cost: 1540,
      costText: "$1,540",
      accent: terracotta,
      at: t1540,
    },
    {
      item: "Side Mirror Blind-Spot Camera",
      context: "Mirror assembly · 70.8% of total repair",
      cost: 1067,
      costText: "$1,067",
      accent: terracotta,
      at: t1067,
    },
    {
      item: "Rear Bumper Sensors & Calibration",
      context: "Minor rear bump · 40.9% of $1,698 repair",
      cost: 684,
      costText: "$684",
      accent: ochre,
      at: t684,
    },
  ];
  const maxCost = 1600;

  const badgeIn = spring({ frame: frame - t37, fps, config: { damping: 18, stiffness: 135 } });
  const cutawayIn = interpolate(frame, [tCutaway, tCutaway + 14], [0, 1], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const cutawayScale = interpolate(frame, [tCutaway, Math.max(tCutaway + 30, beat.duration_frames)], [1.0, 1.028], clamp);

  return (
    <div style={{ width: "100%", height: "100%", position: "relative", opacity: fadeIn }}>
      {/* Main itemized cost ledger */}
      <div
        style={{
          width: "100%",
          height: "100%",
          padding: "76px 96px 76px 96px",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          opacity: 1 - cutawayIn,
        }}
      >
        {/* Editorial kicker + headline + 37.6% spoken callout */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-end",
            marginBottom: 20,
          }}
        >
          <div>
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
              ITEMIZED BODY-SHOP REALITY · AAA STUDY (DEC 2023)
            </div>
            <div
              style={{
                fontFamily: fonts.serif,
                fontSize: 56,
                fontWeight: 700,
                letterSpacing: -1.1,
                color: theme.ink,
                lineHeight: 1.06,
              }}
            >
              What Hidden Sensors Add to Minor Repairs
            </div>
          </div>
          <div
            style={{
              backgroundColor: theme.surface,
              border: `1.2px solid ${theme.rule}`,
              borderLeft: `5px solid ${terracotta}`,
              padding: "14px 24px",
              textAlign: "right",
              opacity: badgeIn,
              transform: `translateY(${(1 - badgeIn) * 12}px)`,
            }}
          >
            <div
              style={{
                fontFamily: fonts.mono,
                fontSize: 16,
                fontWeight: 700,
                letterSpacing: 1,
                color: theme.muted,
              }}
            >
              AVG ADAS SHARE OF CRASH REPAIR
            </div>
            <div
              style={{
                fontFamily: fonts.sans,
                fontSize: 40,
                fontWeight: 800,
                color: terracotta,
                fontVariantNumeric: "tabular-nums",
                lineHeight: 1.05,
              }}
            >
              UP TO 37.6%
            </div>
          </div>
        </div>

        <div style={{ width: "100%", height: 2, backgroundColor: theme.ink, marginBottom: 16 }} />

        {/* Subtle ledger column header visible on lead-in */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "540px 1fr 170px",
            gap: 32,
            padding: "0 24px 12px 30px",
            fontFamily: fonts.mono,
            fontSize: 16,
            fontWeight: 700,
            letterSpacing: 1.1,
            color: theme.muted,
          }}
        >
          <span>DRIVER-ASSISTANCE COMPONENT</span>
          <span>RELATIVE REPAIR COST</span>
          <span style={{ textAlign: "right" }}>AAA ESTIMATE</span>
        </div>

        {/* Three spoken-cue ledger rows */}
        <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
          {rows.map((r) => {
            const rowIn = spring({ frame: frame - r.at, fps, config: { damping: 18, stiffness: 135 } });
            const barW = interpolate(frame, [r.at + 4, r.at + 28], [0, (r.cost / maxCost) * 100], {
              ...clamp,
              easing: Easing.out(Easing.cubic),
            });
            return (
              <div
                key={r.item}
                style={{
                  position: "relative",
                  minHeight: 126,
                  borderBottom: `1px solid ${theme.rule}70`,
                }}
              >
                <div
                  style={{
                    position: "absolute",
                    inset: 0,
                    display: "grid",
                    gridTemplateColumns: "540px 1fr 170px",
                    alignItems: "center",
                    gap: 32,
                    padding: "22px 26px",
                    backgroundColor: theme.surface,
                    border: `1.2px solid ${theme.rule}`,
                    borderLeft: `6px solid ${r.accent}`,
                    opacity: rowIn,
                    transform: `translateY(${(1 - rowIn) * 14}px)`,
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontFamily: fonts.serif,
                        fontSize: 31,
                        fontWeight: 700,
                        color: theme.ink,
                        lineHeight: 1.12,
                      }}
                    >
                      {r.item}
                    </div>
                    <div
                      style={{
                        fontFamily: fonts.mono,
                        fontSize: 18,
                        fontWeight: 600,
                        color: theme.muted,
                        marginTop: 7,
                      }}
                    >
                      {r.context}
                    </div>
                  </div>

                  <div
                    style={{
                      height: 26,
                      width: "100%",
                      backgroundColor: `${theme.rule}70`,
                      border: `1px solid ${theme.rule}`,
                      position: "relative",
                    }}
                  >
                    <div
                      style={{
                        height: "100%",
                        width: `${barW}%`,
                        backgroundColor: r.accent,
                        opacity: 0.9,
                      }}
                    />
                  </div>

                  <div
                    style={{
                      fontFamily: fonts.mono,
                      fontSize: 42,
                      fontWeight: 700,
                      color: r.accent,
                      textAlign: "right",
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {r.costText}
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Per-beat source footnote */}
        <div
          style={{
            marginTop: 26,
            fontFamily: fonts.mono,
            fontSize: 17,
            fontWeight: 600,
            color: theme.muted,
            letterSpacing: 0.4,
          }}
        >
          Source: AAA Newsroom · Cost of ADAS Repairs Study (December 2023)
        </div>
      </div>

      {/* Closing ~2.5-3s editorial cutaway hold of sensor illustration over the $684 rear-bump clause */}
      {cutawayIn > 0.001 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            opacity: cutawayIn,
            padding: "56px 88px 64px 88px",
            boxSizing: "border-box",
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          <div
            style={{
              width: "100%",
              height: "100%",
              position: "relative",
              overflow: "hidden",
              border: `1.5px solid ${theme.rule}`,
              backgroundColor: theme.bg,
            }}
          >
            <Img
              src={staticFile("episode_assets/auto-insurance-m3a/b16_aluminum_cutaway.jpg")}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
                transform: `scale(${cutawayScale})`,
              }}
            />
            <div
              style={{
                position: "absolute",
                left: 36,
                bottom: 32,
                backgroundColor: `${theme.bg}F2`,
                border: `1.5px solid ${theme.ink}`,
                borderLeft: `6px solid ${ochre}`,
                padding: "14px 24px",
                display: "flex",
                alignItems: "baseline",
                gap: 18,
              }}
            >
              <span
                style={{
                  fontFamily: fonts.mono,
                  fontSize: 38,
                  fontWeight: 700,
                  color: ochre,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                $684
              </span>
              <span
                style={{
                  fontFamily: fonts.mono,
                  fontSize: 19,
                  fontWeight: 700,
                  letterSpacing: 0.8,
                  color: theme.ink,
                }}
              >
                BUMPER SENSORS & CALIBRATION · AAA STUDY
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
