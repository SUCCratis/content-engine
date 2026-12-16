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
import { StillHero } from "./StillHero";
import { DirectedPrint } from "./DirectedPrint";
import printLayouts from "../printLayouts.json";

function hasSubstantialWordOverlap(headline: string, cuePhrase: string): boolean {
  const headWords = new Set(
    (headline || "")
      .toLowerCase()
      .match(/[a-z]{4,}/g) || []
  );
  const cueWords = (cuePhrase || "").toLowerCase().match(/[a-z]{4,}/g) || [];
  if (!cueWords.length) {
    return false;
  }
  const shared = cueWords.filter((w) => headWords.has(w)).length;
  return shared / cueWords.length >= 0.5;
}

/**
 * MediaOr3DHero (`media_or_3d_hero` beats):
 * - Supports dropped-in editorial photos, illustrations, or Blender MP4 clips (<OffthreadVideo> muted by default).
 * - Long video hero clips (>= 210 frames) fade the lower-third out after ~3.5s so hero visuals play unobstructed.
 * - Deduplicates repetitive cue phrases that largely echo `beat.headline`.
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
  const driftScale = interpolate(frame, [0, beat.duration_frames], [1.0, 1.045], {
    extrapolateRight: "clamp",
  });
  // Deterministic gentle horizontal editorial pan so still illustrations feel alive
  const panDir =
    beat.id.split("").reduce((acc, ch) => acc + ch.charCodeAt(0), 0) % 2 === 0 ? -1 : 1;
  const driftPanX = interpolate(frame, [0, beat.duration_frames], [0, panDir * 14], {
    extrapolateRight: "clamp",
  });
  const titleIn = spring({ frame: frame + 6, fps, config: { damping: 18, stiffness: 130 } });
  const cuePop =
    frame >= cue1
      ? spring({ frame: frame - cue1, fps, config: { damping: 16, stiffness: 130 } })
      : 0;
  const accentSweepPct =
    frame >= cue1
      ? interpolate(frame, [cue1, cue1 + 18], [0, 100], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  const assetFile: string = beat.data_payload?.asset_file || "";
  const assetKind: string = beat.data_payload?.asset_kind || "image";
  const unmuteVideo: boolean = Boolean(beat.data_payload?.unmute_video);
  const expectedPath: string =
    beat.data_payload?.expected_asset_path || `assets/${beat.id}.png or .mp4`;
  const direction: string = beat.visual_direction || beat.data_payload?.caption || "";
  const recapChips = (beat.data_payload?.recap_chips || []) as Array<{
    label: string;
    stat: string;
    tone?: string;
  }>;

  // Fade lower-third out on longer video clips (>= 210 frames) only AFTER the cue sub-label has been readable (~1.8s)
  let cardFadeOut = 1;
  if (assetKind === "video" && beat.duration_frames >= 210) {
    const minHold = Math.round(3.5 * fps);
    const afterCueHold = cue1 + Math.round(1.8 * fps);
    const fadeStart = Math.min(
      Math.max(minHold, beat.duration_frames - 26),
      Math.max(minHold, afterCueHold)
    );
    cardFadeOut = interpolate(frame, [fadeStart, fadeStart + 18], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }
  const cardOpacity = titleIn * cardFadeOut;

  const firstCuePhrase = beat.cues?.[0]?.trigger_phrase || "";
  const hasCueSubLabel =
    Boolean(firstCuePhrase) && !hasSubstantialWordOverlap(beat.headline, firstCuePhrase);

  if (assetFile && assetKind === "image" && beat.data_payload.hero_direction) {
    if (Object.hasOwn(printLayouts, beat.data_payload.hero_direction.layout)) {
      return <DirectedPrint beat={beat} theme={theme} />;
    }
    // Keep saved pre-redesign props reproducible.
    return <StillHero beat={beat} theme={theme} />;
  }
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
              transform: `translateX(${driftPanX}px) scale(${driftScale})`,
            }}
          />
        )}

        {/* Optional Dossier-Grounded Comparative Recap Chips (top-right, never covering artwork center) */}
        {recapChips.length > 0 && (
          <div
            style={{
              position: "absolute",
              top: 56,
              right: 88,
              display: "flex",
              gap: 18,
              opacity: titleIn,
            }}
          >
            {recapChips.map((chip, idx) => {
              const chipPop = spring({
                frame: Math.max(0, frame - (10 + idx * 10)),
                fps,
                config: { damping: 18, stiffness: 130 },
              });
              const accent =
                chip.tone === "warning"
                  ? theme.warning
                  : chip.tone === "positive"
                    ? theme.positive
                    : theme.danger;
              return (
                <div
                  key={idx}
                  style={{
                    backgroundColor: `${theme.bg}F0`,
                    border: `1.5px solid ${theme.rule}`,
                    borderTop: `4px solid ${accent}`,
                    padding: "14px 22px",
                    boxShadow: "0 8px 24px rgba(26, 25, 24, 0.10)",
                    opacity: chipPop,
                    transform: `translateY(${(1 - chipPop) * 10}px)`,
                  }}
                >
                  <div
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 16,
                      fontWeight: 700,
                      letterSpacing: 1,
                      textTransform: "uppercase",
                      color: theme.muted,
                      marginBottom: 4,
                    }}
                  >
                    {chip.label}
                  </div>
                  <div
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 32,
                      fontWeight: 800,
                      letterSpacing: -0.8,
                      color: accent,
                      fontVariantNumeric: "tabular-nums",
                      lineHeight: 1.05,
                    }}
                  >
                    {chip.stat}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* Minimal High-Contrast Editorial Title Strip (fixed geometry — headline never jumps when cue appears) */}
        {cardOpacity > 0.01 && (
          <div
            style={{
              position: "absolute",
              left: 88,
              bottom: 72,
              maxWidth: 1120,
              backgroundColor: `${theme.bg}EF`,
              borderLeft: `6px solid ${theme.danger}`,
              padding: hasCueSubLabel ? "22px 32px 20px 32px" : "22px 32px",
              boxShadow: "0 12px 32px rgba(26, 25, 24, 0.16)",
              opacity: cardOpacity,
              transform: `translateY(${(1 - titleIn) * 16}px)`,
              overflow: "hidden",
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
            {hasCueSubLabel && (
              <div
                style={{
                  marginTop: 10,
                  minHeight: 28,
                  display: "flex",
                  alignItems: "center",
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 21,
                    fontWeight: 700,
                    color: theme.danger,
                    textTransform: "uppercase",
                    letterSpacing: 1,
                    opacity: cuePop,
                    transform: `translateX(${(1 - cuePop) * -10}px)`,
                  }}
                >
                  {firstCuePhrase}
                </div>
              </div>
            )}
            {accentSweepPct > 0 && (
              <div
                style={{
                  position: "absolute",
                  left: 0,
                  bottom: 0,
                  width: `${accentSweepPct}%`,
                  height: 3,
                  backgroundColor: theme.danger,
                }}
              />
            )}
          </div>
        )}
      </div>
    );
  }

  // Clean Warm Paper Missing-Asset Production Slate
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
