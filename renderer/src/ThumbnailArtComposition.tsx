import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { FONTS } from "./fonts";
import { ChannelTheme, SemanticTone, semanticColor } from "./types";

// AI-drawn art (no text) full-bleed, with the thumbnail words typeset here so every
// number is exactly the one from the dossier and the type is the channel's own.
export type ThumbnailArtProps = {
  theme: ChannelTheme;
  art_src: string; // path under renderer/public
  text: string; // 2-5 words or hero figure, e.g. "+52.6%" or "RATES UP 52.6%"
  tone?: SemanticTone;
  text_side?: "left" | "right";
  badge?: string; // optional compact kicker tag above the words, e.g. "CAR INSURANCE"
  subtext?: string; // optional subordinate editorial subhead below the hero text, e.g. "THE HIDDEN BILL"
};

const NUMBER = /([+\-−]?\$?\d[\d,.]*\s?%?)/;

export const ThumbnailArtComposition: React.FC<ThumbnailArtProps> = ({
  theme,
  art_src,
  text,
  tone = "danger",
  text_side = "left",
  badge = "",
  subtext = "",
}) => {
  const accent = semanticColor(theme, tone);
  const clean = (text || "").trim().toUpperCase();
  const cleanSub = (subtext || "").trim().toUpperCase();
  const len = clean.length;
  const size = len <= 7 ? 120 : len <= 10 ? 108 : len <= 16 ? 96 : len <= 24 ? 82 : 72;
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
      {/* Soft paper wash strictly on the text margin so the focal art stays crisp */}
      <AbsoluteFill
        style={{
          background:
            text_side === "left"
              ? `linear-gradient(90deg, ${theme.bg}F5 0%, ${theme.bg}E6 34%, ${theme.bg}00 48%)`
              : `linear-gradient(270deg, ${theme.bg}F5 0%, ${theme.bg}E6 34%, ${theme.bg}00 48%)`,
        }}
      />
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: text_side === "left" ? "flex-start" : "flex-end",
          padding: "0 46px",
        }}
      >
        {/* Strict 410px column keeps >=45px clearance from right-side paper sheet & paperclip */}
        <div style={{ maxWidth: 410, textAlign: text_side }}>
          {badge ? (
            <div
              style={{
                display: "inline-block",
                maxWidth: 420,
                backgroundColor: accent,
                color: theme.bg,
                fontFamily: FONTS.sans,
                fontWeight: 800,
                fontSize: 31,
                lineHeight: 1.08,
                letterSpacing: 0.6,
                padding: "9px 18px 10px 18px",
                marginBottom: 20,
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
              lineHeight: 0.94,
              letterSpacing: -4,
              color: theme.ink,
              fontVariantNumeric: "tabular-nums",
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
              marginBottom: cleanSub ? 20 : 0,
              height: 6,
              width: 148,
              backgroundColor: accent,
              marginLeft: text_side === "left" ? 0 : "auto",
            }}
          />
          {cleanSub ? (
            <div
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 44,
                lineHeight: 1.04,
                letterSpacing: -0.6,
                color: theme.ink,
                opacity: 0.9,
              }}
            >
              {cleanSub}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
