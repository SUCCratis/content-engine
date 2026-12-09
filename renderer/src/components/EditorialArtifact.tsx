import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor } from "../types";

/**
 * Anti-template escape hatch #1: frames a real image/filing clipping from episodes/<slug>/assets/
 * in warm-paper editorial styling with optional cue-triggered highlighter callout box.
 */
export const EditorialArtifact: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stage1Frame = cueLocalFrame(beat, 1, 0.3);
  const driftScale = interpolate(frame, [0, beat.duration_frames], [1.0, 1.035], {
    extrapolateRight: "clamp",
  });
  const hlPop =
    frame >= stage1Frame
      ? spring({ frame: frame - stage1Frame, fps, config: { damping: 16, stiffness: 120 } })
      : 0;

  const assetFile: string = beat.data_payload?.asset_file || "";
  const caption: string = beat.data_payload?.caption || beat.sublabel;
  const hlBox = beat.data_payload?.highlight_box as
    | { xPct: number; yPct: number; wPct: number; hPct: number; label?: string; tone?: string }
    | undefined;
  const hlColor = semanticColor(theme, hlBox?.tone || "danger");

  return (
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between", paddingTop: 14, paddingBottom: 14 }}>
      <div>
        <div style={{ fontFamily: FONTS.serif, fontSize: 50, fontWeight: 700, color: theme.ink, lineHeight: 1.08 }}>
          {beat.headline}
        </div>
        <div style={{ fontFamily: FONTS.sans, fontSize: 21, color: theme.muted, marginTop: 6 }}>
          {caption}
        </div>
      </div>

      <div
        style={{
          position: "relative",
          flex: 1,
          marginTop: 22,
          border: `1.5px solid ${theme.ink}`,
          backgroundColor: theme.surface,
          overflow: "hidden",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {assetFile ? (
          <Img
            src={staticFile(assetFile)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${driftScale})`,
            }}
          />
        ) : (
          <div style={{ fontFamily: FONTS.mono, fontSize: 22, color: theme.muted }}>
            Editorial artifact frame
          </div>
        )}

        {hlBox && hlPop > 0.02 && (
          <div
            style={{
              position: "absolute",
              left: `${hlBox.xPct}%`,
              top: `${hlBox.yPct}%`,
              width: `${hlBox.wPct}%`,
              height: `${hlBox.hPct}%`,
              border: `4px solid ${hlColor}`,
              backgroundColor: `${hlColor}22`,
              opacity: hlPop,
              transform: `scale(${0.95 + 0.05 * hlPop})`,
            }}
          >
            {hlBox.label && (
              <div
                style={{
                  position: "absolute",
                  top: -36,
                  left: 0,
                  backgroundColor: hlColor,
                  color: "#FFFFFF",
                  padding: "4px 12px",
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 700,
                }}
              >
                {hlBox.label}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
