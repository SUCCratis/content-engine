import React from "react";
import { CustomSceneProps } from "../types";
import { AcvThresholdRule } from "./AcvThresholdRule";
import { AdasRepairBreakdown } from "./AdasRepairBreakdown";
import { CombinedRatioTurnaround } from "./CombinedRatioTurnaround";
import { CommercialLiabilitySplit } from "./CommercialLiabilitySplit";
import { CourtroomExcessGap } from "./CourtroomExcessGap";
import { RateHikeComparison } from "./RateHikeComparison";
import { SharedCapitalSqueeze } from "./SharedCapitalSqueeze";
import { ThreeCostFloorsStack } from "./ThreeCostFloorsStack";
import { TotalLossScissors } from "./TotalLossScissors";

export const CUSTOM_SCENES: Record<string, React.FC<CustomSceneProps>> = {
  AcvThresholdRule,
  AdasRepairBreakdown,
  CombinedRatioTurnaround,
  CommercialLiabilitySplit,
  CourtroomExcessGap,
  RateHikeComparison,
  SharedCapitalSqueeze,
  ThreeCostFloorsStack,
  TotalLossScissors,
};
