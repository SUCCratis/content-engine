import React from "react";
import { AbsoluteFill } from "remotion";
import { FONTS } from "./fonts";
import { ChannelTheme } from "./types";

export type ChannelAvatarProps = {
  theme: ChannelTheme;
  monogram: string; // e.g. "MS"
  bg_color?: string; // defaults to theme.danger (#C62E24)
};

/**
 * 800x800 YouTube Channel Avatar ("Crimson Monograph Tile").
 * Designed to read unmistakably at 32px in comments and contrast sharply beneath
 * warm-paper (#F4F1EA) thumbnails in both YouTube Dark Mode and Light Mode.
 */
export const ChannelAvatarComposition: React.FC<ChannelAvatarProps> = ({
  theme,
  monogram,
  bg_color,
}) => {
  const fill = bg_color || theme.danger;
  const mark = (monogram || "").trim().toUpperCase();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: fill,
        justifyContent: "center",
        alignItems: "center",
        overflow: "hidden",
      }}
    >
      {/* Subtle archival paper texture */}
      {theme.paper_grain && (
        <svg
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            opacity: 0.055,
            pointerEvents: "none",
          }}
        >
          <filter id="avatarGrain">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch" />
          </filter>
          <rect width="100%" height="100%" filter="url(#avatarGrain)" />
        </svg>
      )}

      {/* Circular inner editorial hairline that aligns cleanly inside YouTube's circular avatar crop */}
      <div
        style={{
          position: "absolute",
          inset: 38,
          borderRadius: "50%",
          border: `3px solid ${theme.bg}`,
          opacity: 0.28,
        }}
      />

      {/* Monumental Newsreader serif monogram + crisp underscore bar */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          transform: "translateY(2px)",
        }}
      >
        <div
          style={{
            fontFamily: FONTS.serif,
            fontWeight: 800,
            fontSize: mark.length <= 1 ? 460 : mark.length === 2 ? 356 : 260,
            letterSpacing: mark.length === 2 ? -6 : -8,
            lineHeight: 0.78,
            color: theme.bg,
            paddingRight: mark.length === 2 ? 6 : 0, // cancels trailing letter-spacing for optical centering
          }}
        >
          {mark}
        </div>
        <div
          style={{
            marginTop: 14,
            width: 224,
            height: 12,
            backgroundColor: theme.bg,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export type ChannelBannerProps = {
  theme: ChannelTheme;
  channel_name: string;
  tagline: string;
  colophon?: string;
};

/**
 * 2560x1440 YouTube Channel Banner inheriting the exact Bookends.tsx archival double-rule frame.
 * All core typography stays comfortably inside YouTube's 1546x423 centered mobile safe zone
 * (x: 507..2053, y: 508..931), flanked by quiet editorial drafting detail on desktop & TV.
 */
export const ChannelBannerComposition: React.FC<ChannelBannerProps> = ({
  theme,
  channel_name,
  tagline,
  colophon = "PRIMARY-SOURCE DATA · VERIFIED SERIES",
}) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        padding: "48px 64px",
        boxSizing: "border-box",
        overflow: "hidden",
      }}
    >
      {/* Tactile paper grain */}
      {theme.paper_grain && (
        <svg
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            opacity: 0.038,
            pointerEvents: "none",
            zIndex: 40,
          }}
        >
          <filter id="bannerGrain">
            <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch" />
          </filter>
          <rect width="100%" height="100%" filter="url(#bannerGrain)" />
        </svg>
      )}

      {/* Bookends.tsx double archival border (visible across desktop and TV) */}
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          border: `2px solid ${theme.ink}`,
          padding: 14,
          boxSizing: "border-box",
          display: "flex",
        }}
      >
        <div
          style={{
            position: "relative",
            flex: 1,
            border: `1px solid ${theme.rule}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            overflow: "hidden",
          }}
        >
          {/* Quiet desktop/TV flank graphic: subtle ledger rules on left, rising divergence line on right */}
          <svg
            viewBox="0 0 2400 1312"
            style={{
              position: "absolute",
              inset: 0,
              width: "100%",
              height: "100%",
              pointerEvents: "none",
            }}
          >
            {/* Left flank archival ledger ticks (strictly outside 1546px mobile safe zone, vertically centered) */}
            <g opacity={0.34}>
              {[476, 566, 656, 746, 836].map((y, idx) => (
                <g key={y}>
                  <line x1={76} y1={y} x2={410} y2={y} stroke={theme.rule} strokeWidth={1.25} />
                  <text
                    x={76}
                    y={y - 10}
                    fill={theme.muted}
                    fontFamily={FONTS.mono}
                    fontSize={16}
                    letterSpacing={1.4}
                    opacity={0.75}
                  >
                    {`${160 - idx * 15}`}
                  </text>
                </g>
              ))}
              {/* Subtle muted baseline curve on left flank */}
              <path
                d="M 118 811 L 185 798 L 252 772 L 318 748 L 385 720"
                fill="none"
                stroke={theme.muted}
                strokeWidth={2.5}
                strokeDasharray="6 6"
                opacity={0.55}
              />
            </g>

            {/* Right flank rising signal divergence (strictly outside 1546px mobile safe zone, vertically centered) */}
            <g opacity={0.42}>
              {[476, 566, 656, 746, 836].map((y) => (
                <line key={y} x1={1990} y1={y} x2={2324} y2={y} stroke={theme.rule} strokeWidth={1.25} />
              ))}
              {/* Soft divergence area between muted baseline and crimson signal */}
              <path
                d="M 2005 788 L 2075 772 L 2145 718 L 2215 614 L 2292 514 L 2292 684 L 2215 710 L 2145 738 L 2075 764 L 2005 788 Z"
                fill={theme.danger}
                opacity={0.14}
              />
              {/* Muted baseline */}
              <path
                d="M 2005 788 L 2075 764 L 2145 738 L 2215 710 L 2292 684"
                fill="none"
                stroke={theme.muted}
                strokeWidth={2.5}
                opacity={0.7}
              />
              {/* Rising editorial crimson signal curve */}
              <path
                d="M 2005 788 L 2075 772 L 2145 718 L 2215 614 L 2292 514"
                fill="none"
                stroke={theme.danger}
                strokeWidth={4}
              />
              <circle cx={2292} cy={514} r={7.5} fill={theme.danger} />
            </g>

            {/* Quiet TV-view corner calibration marks (top & bottom, clear of desktop 423px band) */}
            <g opacity={0.55}>
              <line x1={1160} y1={96} x2={1240} y2={96} stroke={theme.rule} strokeWidth={1.5} />
              <line x1={1160} y1={1216} x2={1240} y2={1216} stroke={theme.rule} strokeWidth={1.5} />
            </g>
          </svg>

          {/* Centered Mobile Safe Zone (1546x423) */}
          <div
            style={{
              width: 1480,
              maxHeight: 400,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              textAlign: "center",
              zIndex: 10,
            }}
          >
            {/* Crimson signal diamond motif (exact Bookends.tsx signature) */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 14,
                marginBottom: 18,
              }}
            >
              <div style={{ width: 36, height: 2, backgroundColor: theme.danger }} />
              <div
                style={{
                  width: 10,
                  height: 10,
                  backgroundColor: theme.danger,
                  transform: "rotate(45deg)",
                }}
              />
              <div style={{ width: 36, height: 2, backgroundColor: theme.danger }} />
            </div>

            {/* Monumental serif channel masthead */}
            <div
              style={{
                fontFamily: FONTS.serif,
                fontSize: 132,
                fontWeight: 700,
                letterSpacing: -3.2,
                color: theme.ink,
                lineHeight: 0.96,
              }}
            >
              {channel_name}
            </div>

            {/* 4px Crimson Editorial Rule */}
            <div
              style={{
                width: 540,
                height: 4,
                backgroundColor: theme.danger,
                margin: "22px 0 22px 0",
              }}
            />

            {/* Italic serif brand promise */}
            <div
              style={{
                fontFamily: FONTS.serif,
                fontSize: 38,
                fontWeight: 500,
                fontStyle: "italic",
                letterSpacing: -0.3,
                color: theme.ink,
                lineHeight: 1.2,
              }}
            >
              {tagline}
            </div>

            {/* IBM Plex Mono micro-colophon */}
            {colophon ? (
              <div
                style={{
                  marginTop: 22,
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 600,
                  letterSpacing: 2.2,
                  textTransform: "uppercase",
                  color: theme.muted,
                }}
              >
                {colophon}
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
