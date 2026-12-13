import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { EditorialSourceFootnote } from "../theme";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

/**
 * EditorialClipping (`editorial_clipping` beats):
 * - When dropped-in image exists in assets/: renders tactile Warm Paper matted clipping card
 *   with stronger editorial Ken Burns pan/push-in + cue-synced crimson headline accent rule.
 * - Never stamps redundant floating red pills over custom clippings unless `force_badge === true`.
 * - When missing: renders a clean Warm Paper production slate showing beat ID, headline,
 *   visual direction, and exact expected drop-in filename.
 */
export const EditorialClipping: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cue1 = cueLocalFrame(beat, 1, 0.34);
  const headIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const driftScale = interpolate(frame, [0, beat.duration_frames], [1.0, 1.052], {
    extrapolateRight: "clamp",
  });
  const driftPanX = interpolate(frame, [0, beat.duration_frames], [0, -10], {
    extrapolateRight: "clamp",
  });
  const hlPop =
    frame >= cue1
      ? spring({ frame: frame - cue1, fps, config: { damping: 16, stiffness: 125 } })
      : 0;
  const accentRuleWidthPct =
    frame >= cue1
      ? interpolate(frame, [cue1, cue1 + 16], [0, 100], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  const assetFile: string = beat.data_payload?.asset_file || "";
  const forceBadge: boolean = Boolean(beat.data_payload?.force_badge);
  const expectedPath: string =
    beat.data_payload?.expected_asset_path || `assets/${beat.id}.png`;
  const direction: string = beat.visual_direction || beat.data_payload?.caption || "";
  const hlLabel: string = beat.data_payload?.highlight_label || "";
  const hlBox = beat.data_payload?.highlight_box as
    | { xPct: number; yPct: number; wPct: number; hPct: number; label?: string; tone?: string }
    | undefined;
  const hlBand = beat.data_payload?.highlight_band as
    | { yPct: number; hPct: number; xPct?: number; wPct?: number; label?: string; tone?: string }
    | undefined;
  const hlColor = semanticColor(theme, hlBox?.tone || hlBand?.tone || "warning");
  const sweepWidthPct =
    frame >= cue1
      ? interpolate(frame, [cue1, cue1 + 22], [0, 100], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: "64px 96px 52px 96px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        boxSizing: "border-box",
      }}
    >
      {/* Top Serif Headline + Cue-Synced Crimson Editorial Accent Rule */}
      <div
        style={{
          position: "relative",
          paddingBottom: 14,
          borderBottom: `2px solid ${theme.ink}`,
          opacity: headIn,
        }}
      >
        <div
          style={{
            fontFamily: FONTS.serif,
            fontSize: 54,
            fontWeight: 700,
            color: theme.ink,
            lineHeight: 1.08,
            letterSpacing: -1,
          }}
        >
          {beat.headline}
        </div>
        {accentRuleWidthPct > 0 && (
          <div
            style={{
              position: "absolute",
              left: 0,
              bottom: -2,
              width: `${accentRuleWidthPct}%`,
              height: 4,
              backgroundColor: theme.danger,
            }}
          />
        )}
      </div>

      {/* Tactile Print Clipping Stage OR Warm Paper Production Slate */}
      <div
        style={{
          position: "relative",
          flex: 1,
          marginTop: 28,
          marginBottom: 24,
          backgroundColor: theme.surface,
          border: `1.5px solid ${theme.rule}`,
          boxShadow: "0 14px 36px rgba(26, 25, 24, 0.08)",
          overflow: "hidden",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {assetFile ? (
          <>
            <Img
              src={staticFile(assetFile)}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
                transform: `translateX(${driftPanX}px) scale(${driftScale})`,
              }}
            />
            {hlBox && hlPop > 0.02 ? (
              <div
                style={{
                  position: "absolute",
                  left: `${hlBox.xPct}%`,
                  top: `${hlBox.yPct}%`,
                  width: `${hlBox.wPct}%`,
                  height: `${hlBox.hPct}%`,
                  border: `4px solid ${hlColor}`,
                  backgroundColor: `${hlColor}24`,
                  opacity: hlPop,
                }}
              >
                {hlBox.label && (
                  <div
                    style={{
                      position: "absolute",
                      top: -38,
                      left: 0,
                      backgroundColor: hlColor,
                      color: "#FFFFFF",
                      padding: "5px 14px",
                      fontFamily: FONTS.sans,
                      fontSize: 19,
                      fontWeight: 700,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {hlBox.label}
                  </div>
                )}
              </div>
            ) : hlBand && sweepWidthPct > 0 ? (
              <>
                {/* Cue-synced archival highlighter sweep across focal headline band */}
                <div
                  style={{
                    position: "absolute",
                    left: `${hlBand.xPct ?? 8}%`,
                    top: `${hlBand.yPct}%`,
                    width: `${((hlBand.wPct ?? 84) * sweepWidthPct) / 100}%`,
                    height: `${hlBand.hPct}%`,
                    backgroundColor: `${hlColor}2B`,
                    borderBottom: `4px solid ${hlColor}`,
                    mixBlendMode: "multiply",
                    pointerEvents: "none",
                  }}
                />
                {hlBand.label && hlPop > 0.02 && (
                  <div
                    style={{
                      position: "absolute",
                      bottom: 28,
                      left: 36,
                      right: 36,
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      backgroundColor: `${theme.bg}F2`,
                      borderLeft: `5px solid ${hlColor}`,
                      borderTop: `1px solid ${theme.rule}`,
                      borderRight: `1px solid ${theme.rule}`,
                      borderBottom: `1px solid ${theme.rule}`,
                      padding: "16px 24px",
                      opacity: hlPop,
                      transform: `translateY(${(1 - hlPop) * 10}px)`,
                      boxShadow: "0 8px 20px rgba(26, 25, 24, 0.08)",
                    }}
                  >
                    <span
                      style={{
                        fontFamily: FONTS.sans,
                        fontSize: 23,
                        fontWeight: 700,
                        color: theme.ink,
                      }}
                    >
                      {hlBand.label}
                    </span>
                    {beat.dataset_or_date ? (
                      <span
                        style={{
                          fontFamily: FONTS.mono,
                          fontSize: 19,
                          fontWeight: 700,
                          letterSpacing: 1,
                          color: hlColor,
                          textTransform: "uppercase",
                        }}
                      >
                        {beat.dataset_or_date}
                      </span>
                    ) : null}
                  </div>
                )}
              </>
            ) : forceBadge && hlLabel && hlPop > 0.02 ? (
              <div
                style={{
                  position: "absolute",
                  bottom: 32,
                  right: 32,
                  backgroundColor: theme.danger,
                  color: "#FFFFFF",
                  padding: "12px 24px",
                  fontFamily: FONTS.sans,
                  fontSize: 32,
                  fontWeight: 700,
                  fontVariantNumeric: "tabular-nums",
                  opacity: hlPop,
                  transform: `translateY(${(1 - hlPop) * 14}px)`,
                  boxShadow: "0 8px 22px rgba(26, 25, 24, 0.22)",
                }}
              >
                {hlLabel}
              </div>
            ) : null}
          </>
        ) : (
          /* Clean Warm Paper Missing-Asset Production Slate */
          <div
            style={{
              width: "100%",
              height: "100%",
              padding: "48px 64px",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              boxSizing: "border-box",
              backgroundImage: `radial-gradient(${theme.rule} 1px, transparent 1px)`,
              backgroundSize: "24px 24px",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 12,
                  backgroundColor: theme.warning,
                  color: "#FFFFFF",
                  padding: "8px 18px",
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  letterSpacing: 1.4,
                }}
              >
                EDITORIAL CLIPPING · ASSET PENDING
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  fontWeight: 700,
                  color: theme.ink,
                }}
              >
                {beat.id}
              </div>
            </div>

            <div style={{ maxWidth: 1380 }}>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 20,
                  fontWeight: 700,
                  letterSpacing: 1.2,
                  color: theme.muted,
                  textTransform: "uppercase",
                  marginBottom: 12,
                }}
              >
                Visual Direction
              </div>
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontSize: 34,
                  fontWeight: 500,
                  lineHeight: 1.32,
                  color: theme.ink,
                }}
              >
                {direction || "Drop in a cropped article, rate filing, or study clipping."}
              </div>
            </div>

            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                paddingTop: 18,
                borderTop: `1.5px dashed ${theme.ink}`,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  fontWeight: 700,
                  color: theme.danger,
                }}
              >
                Drop-in: {expectedPath}
              </span>
              {hlLabel && (
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 24,
                    fontWeight: 700,
                    color: theme.ink,
                    backgroundColor: `${theme.warning}30`,
                    padding: "6px 14px",
                    opacity: Math.max(0.5, hlPop),
                  }}
                >
                  Highlight: {hlLabel}
                </span>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Per-Beat Source Attribution Only */}
      <EditorialSourceFootnote beat={beat} theme={theme} />
    </div>
  );
};
