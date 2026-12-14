import { loadFont as loadNewsreader } from "@remotion/google-fonts/Newsreader";
import { loadFont as loadDMSans } from "@remotion/google-fonts/DMSans";
import { loadFont as loadIBMPlexMono } from "@remotion/google-fonts/IBMPlexMono";

const newsreader = loadNewsreader("normal", {
  weights: ["500", "700", "800"],
  subsets: ["latin"],
});

loadNewsreader("italic", {
  weights: ["500", "600"],
  subsets: ["latin"],
});

const dmSans = loadDMSans("normal", {
  weights: ["400", "500", "600", "700", "800"],
  subsets: ["latin"],
});

const ibmPlexMono = loadIBMPlexMono("normal", {
  weights: ["500", "600", "700"],
  subsets: ["latin"],
});

export const FONTS = {
  serif: newsreader.fontFamily,
  sans: dmSans.fontFamily,
  mono: ibmPlexMono.fontFamily,
};
