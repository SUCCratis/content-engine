import React from "react";
import { CustomScene } from "./CustomScene";
import { EditorialArtifact } from "./EditorialArtifact";
import { EditorialClipping } from "./EditorialClipping";
import { EditorialHook } from "./EditorialHook";
import { MediaOr3DHero } from "./MediaOr3DHero";
import { MultiSeriesChart } from "./MultiSeriesChart";
import { RankedBarBreakdown } from "./RankedBarBreakdown";
import { SplitLedgerComparison } from "./SplitLedgerComparison";
import { StatCallout } from "./StatCallout";
import { Beat, ChannelTheme } from "../types";

export const VisualRouter: React.FC<{
  beat: Beat;
  theme: ChannelTheme;
}> = ({ beat, theme }) => {
  switch (beat.visual_component) {
    case "StatCallout":
      return <StatCallout beat={beat} theme={theme} />;
    case "EditorialClipping":
      return <EditorialClipping beat={beat} theme={theme} />;
    case "MediaOr3DHero":
      return <MediaOr3DHero beat={beat} theme={theme} />;
    case "EditorialHook":
      return <EditorialHook beat={beat} theme={theme} />;
    case "MultiSeriesChart":
      return <MultiSeriesChart beat={beat} theme={theme} />;
    case "RankedBarBreakdown":
      return <RankedBarBreakdown beat={beat} theme={theme} />;
    case "SplitLedgerComparison":
      return <SplitLedgerComparison beat={beat} theme={theme} />;
    case "EditorialArtifact":
      return <EditorialArtifact beat={beat} theme={theme} />;
    case "CustomScene":
      return <CustomScene beat={beat} theme={theme} />;
    default:
      return <StatCallout beat={beat} theme={theme} />;
  }
};
