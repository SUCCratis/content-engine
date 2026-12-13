import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { FONTS } from "./fonts";
import { ChannelTheme, SemanticTone, semanticColor } from "./types";

// AI-drawn art (no text) full-bleed, with the thumbnail words typeset here so every
// number is exactly the one from the dossier and the type is the channel's own.
export type ThumbnailArtProps = {
  theme: ChannelTheme;
  art_src: string; // path under renderer/public
  text: string; // 2-5 words, e.g. "RATES UP 52.6%"
  tone?: SemanticTone;
  text_side?: "left" | "right";
  badge?: string; // optional short tag above the words, e.g. "+52.6% SINCE 2019"
};

const NUMBER = /([+\-−]?\$?\d[\d,.]*\s?%?)/;

export const ThumbnailArtComposition: React.FC<ThumbnailArtProps> = ({
  theme,
  art_src,
  text,
  tone = "danger",
  text_side = "left",
  badge = "",
}) => {
  const accent = semanticColor(theme, tone);
  const clean = (text || "").trim().toUpperCase();
  const len = clean.length;
  const size = len <= 10 ? 150 : len <= 16 ? 124 : len <= 24 ? 100 : 84;
  // Put the figure (if any) in the accent colour; everything else in ink.
  const parts = clean.split(NUMBER).filter((p) => p.length > 0);

  return (
    <AbsoluteFill style={{ backgroundColor: theme.bg }}>
      {art_src ? (
        <Img
          src={staticFile(art_src)}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
      ) : null}
      {/* Soft paper wash behind the words so they stay readable over any art. */}
      <AbsoluteFill
        style={{
          background:
            text_side === "left"
              ? `linear-gradient(90deg, ${theme.bg}F2 0%, ${theme.bg}D9 38%, ${theme.bg}00 62%)`
              : `linear-gradient(270deg, ${theme.bg}F2 0%, ${theme.bg}D9 38%, ${theme.bg}00 62%)`,
        }}
      />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: text_side === "left" ? "flex-start" : "flex-end",
          padding: "0 64px",
        }}
      >
        <div style={{ maxWidth: 640, textAlign: text_side }}>
          {badge ? (
            <div
              style={{
                display: "inline-block",
                backgroundColor: accent,
                color: theme.bg,
                fontFamily: FONTS.sans,
                fontWeight: 800,
                fontSize: 46,
                letterSpacing: -0.3,
                padding: "8px 22px 10px 22px",
                marginBottom: 26,
              }}
            >
              {badge.trim().toUpperCase()}
            </div>
          ) : null}
          <div
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 800,
              fontSize: size,
              lineHeight: 0.95,
              letterSpacing: -2,
              color: theme.ink,
            }}
          >
            {parts.map((p, i) => (
              <span key={i} style={{ color: NUMBER.test(p) ? accent : theme.ink }}>
                {p}
              </span>
            ))}
          </div>
          <div
            style={{
              marginTop: 22,
              height: 10,
              width: 180,
              backgroundColor: accent,
              marginLeft: text_side === "left" ? 0 : "auto",
            }}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
