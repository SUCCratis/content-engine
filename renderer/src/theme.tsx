import React from "react";
import { AbsoluteFill } from "remotion";
import { formatBeatSourceAttribution } from "./chartUtils";
import { FONTS } from "./fonts";
import { Beat, ChannelTheme } from "./types";

/**
 * Full-bleed Warm Paper Print Editorial canvas.
 * Zero global slide-deck header/footer chrome (no MACRO SIGNAL masthead, no DATA BRIEF footer).
 */
export const EditorialPaperCanvas: React.FC<{
  theme: ChannelTheme;
  children: React.ReactNode;
}> = ({ theme, children }) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.bg,
        color: theme.ink,
        fontFamily: FONTS.sans,
        overflow: "hidden",
      }}
    >
      {theme.paper_grain && (
        <svg
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            opacity: 0.036,
            pointerEvents: "none",
            zIndex: 50,
          }}
        >
          <filter id="paperGrain">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.82"
              numOctaves="3"
              stitchTiles="stitch"
            />
          </filter>
          <rect width="100%" height="100%" filter="url(#paperGrain)" />
        </svg>
      )}

      {children}
    </AbsoluteFill>
  );
};

/**
 * Subtle, crisp per-beat source footnote rendered ONLY on data_chart and editorial_clipping beats.
 * Never renders a global/hardcoded fallback string.
 */
export const EditorialSourceFootnote: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const attribution = formatBeatSourceAttribution(beat);
  if (!attribution) {
    return null;
  }
  return (
    <div
      style={{
        paddingTop: 14,
        borderTop: `1px solid ${theme.rule}`,
        fontFamily: FONTS.sans,
        fontSize: 20,
        fontWeight: 500,
        color: theme.muted,
        letterSpacing: 0.2,
      }}
    >
      {attribution}
    </div>
  );
};
