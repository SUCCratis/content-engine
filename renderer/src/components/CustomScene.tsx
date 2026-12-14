import React from "react";
import { FONTS } from "../fonts";
import { CUSTOM_SCENES } from "../custom_staged/registry";
import { Beat, ChannelTheme, cueLocalFrame, semanticColor, wordLocalFrame } from "../types";

/**
 * Anti-template escape hatch #2: mounts an episode-local bespoke TSX component
 * staged from episodes/<slug>/custom/*.tsx with full Print Editorial theme & cue sync props.
 */
export const CustomScene: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  const name = String(beat.data_payload?.custom_component || "").trim();
  const Component = name ? CUSTOM_SCENES[name] : undefined;

  if (!Component) {
    return (
      <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center" }}>
        <div style={{ fontFamily: FONTS.serif, fontSize: 52, fontWeight: 700, color: theme.ink }}>
          {beat.headline}
        </div>
        <div style={{ fontFamily: FONTS.sans, fontSize: 24, color: theme.muted, marginTop: 12 }}>
          {beat.sublabel}
        </div>
      </div>
    );
  }

  return (
    <Component
      beat={beat}
      theme={theme}
      fonts={FONTS}
      cueLocalFrame={cueLocalFrame}
      wordLocalFrame={wordLocalFrame}
      semanticColor={semanticColor}
    />
  );
};
