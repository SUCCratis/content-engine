import React from "react";
import {
  Img,
  interpolate,
  OffthreadVideo,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, cueLocalFrame } from "../types";

/**
 * MediaOr3DHero (`media_or_3d_hero` beats):
 * - Supports dropped-in editorial photos, illustrations, or Blender MP4 clips (<OffthreadVideo> muted by default).
 * - Clean full-bleed or framed presentation with minimal kinetic editorial title overlay and ZERO global slide chrome.
 * - When asset is not yet in assets/: renders a clean Warm Paper production slate with beat ID, headline,
 *   visual direction, and expected drop-in filename.
 */
export const MediaOr3DHero: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cue1 = cueLocalFrame(beat, 1, 0.34);
  const driftScale = interpolate(frame, [0, beat.duration_frames], [1.0, 1.038], {
    extrapolateRight: "clamp",
  });
  const titleIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const cuePop =
    frame >= cue1
      ? spring({ frame: frame - cue1, fps, config: { damping: 16, stiffness: 130 } })
      : 0;

  const assetFile: string = beat.data_payload?.asset_file || "";
  const assetKind: string = beat.data_payload?.asset_kind || "image";
  const unmuteVideo: boolean = Boolean(beat.data_payload?.unmute_video);
  const expectedPath: string =
    beat.data_payload?.expected_asset_path || `assets/${beat.id}.png or .mp4`;
  const direction: string = beat.visual_direction || beat.data_payload?.caption || "";

  if (assetFile) {
    return (
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          overflow: "hidden",
          backgroundColor: theme.bg,
        }}
      >
        {assetKind === "video" ? (
          <OffthreadVideo
            src={staticFile(assetFile)}
            muted={!unmuteVideo}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
            }}
          />
        ) : (
          <Img
            src={staticFile(assetFile)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${driftScale})`,
            }}
          />
        )}

        {/* Minimal High-Contrast Editorial Title Strip (Warm Paper Card) */}
        <div
          style={{
            position: "absolute",
            left: 88,
            bottom: 72,
            maxWidth: 1120,
            backgroundColor: `${theme.bg}EB`,
            borderLeft: `6px solid ${theme.danger}`,
            padding: "22px 32px",
            boxShadow: "0 12px 32px rgba(26, 25, 24, 0.16)",
            opacity: titleIn,
            transform: `translateY(${(1 - titleIn) * 16}px)`,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 48,
              fontWeight: 700,
              color: theme.ink,
              lineHeight: 1.08,
            }}
          >
            {beat.headline}
          </div>
          {cuePop > 0.05 && beat.cues?.[0]?.trigger_phrase && (
            <div
              style={{
                marginTop: 10,
                fontFamily: FONTS.mono,
                fontSize: 22,
                fontWeight: 700,
                color: theme.danger,
                textTransform: "uppercase",
                letterSpacing: 1,
                opacity: cuePop,
              }}
            >
              {beat.cues[0].trigger_phrase}
            </div>
          )}
        </div>
      </div>
    );
  }

  // Clean Warm Paper Missing-Asset Production Slate (pure narrative/hero beat: zero boilerplate footer)
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        padding: "72px 96px",
        boxSizing: "border-box",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          backgroundColor: theme.surface,
          border: `2px solid ${theme.ink}`,
          padding: "56px 68px",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          opacity: titleIn,
        }}
      >
        {/* Top Slate Bar */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              backgroundColor: theme.danger,
              color: "#FFFFFF",
              padding: "9px 20px",
              fontFamily: FONTS.mono,
              fontSize: 21,
              fontWeight: 700,
              letterSpacing: 1.5,
            }}
          >
            MEDIA / 3D HERO · ASSET PENDING
          </div>
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 24,
              fontWeight: 700,
              color: theme.ink,
            }}
          >
            {beat.id}
          </div>
        </div>

        {/* Headline + Visual Direction */}
        <div style={{ maxWidth: 1460 }}>
          <div
            style={{
              fontFamily: FONTS.serif,
              fontSize: 64,
              fontWeight: 700,
              color: theme.ink,
              lineHeight: 1.08,
              letterSpacing: -1.2,
              marginBottom: 24,
            }}
          >
            {beat.headline}
          </div>
          <div
            style={{
              height: 2,
              width: "100%",
              backgroundColor: theme.rule,
              marginBottom: 24,
            }}
          />
          <div
            style={{
              fontFamily: FONTS.sans,
              fontSize: 28,
              fontWeight: 500,
              lineHeight: 1.4,
              color: theme.ink,
            }}
          >
            {direction || "Drop in a real photo, editorial illustration, or Blender 3D hero clip."}
          </div>
        </div>

        {/* Bottom Expected Drop-In Path */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            paddingTop: 20,
            borderTop: `1.5px dashed ${theme.ink}`,
          }}
        >
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 24,
              fontWeight: 700,
              color: theme.danger,
            }}
          >
            Expected drop-in: {expectedPath}
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 20,
              fontWeight: 600,
              color: theme.muted,
            }}
          >
            1920 × 1080 · Warm Paper {theme.bg}
          </span>
        </div>
      </div>
    </div>
  );
};
