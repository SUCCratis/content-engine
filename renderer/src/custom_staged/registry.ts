import React from "react";
import { CustomSceneProps } from "../types";
import { CourtroomExcessGap } from "./CourtroomExcessGap";
import { SharedCapitalSqueeze } from "./SharedCapitalSqueeze";
import { ThreeCostFloorsStack } from "./ThreeCostFloorsStack";
import { TotalLossScissors } from "./TotalLossScissors";

export const CUSTOM_SCENES: Record<string, React.FC<CustomSceneProps>> = {
  CourtroomExcessGap,
  SharedCapitalSqueeze,
  ThreeCostFloorsStack,
  TotalLossScissors,
};
