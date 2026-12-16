import React from "react";
import { Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import slots from "../printLayouts.json";
import { Beat, ChannelTheme, semanticColor } from "../types";

type Lens = { cx: number; cy: number; x: number; y: number };
type Chip = { stat: string; label: string; tone?: string };
type Plan = {
  hit: number;
  focus: number;
  accents: { at: number; finish: number; beat: string }[];
} & (
  | { layout: "print" }
  | { layout: "sequence"; turns: number[] }
  | { layout: "detail"; lens: Lens }
  | { layout: "figures"; second: number }
  | { layout: "crossing"; second: number; left: string; right: string; split: boolean }
  | { layout: "duet"; second: number; left: string; right: string; link: "contrast" | "and" | "into" }
);

const ease = (frame: number, start: number, duration: number) =>
  interpolate(frame, [start, start + Math.max(1, duration)], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(.32, .02, .24, 1),
  });

const fill: React.CSSProperties = { position: "absolute", inset: 0, width: "100%", height: "100%" };
const image: React.CSSProperties = { ...fill, objectFit: "contain" };

// Magnify a real detail of the very same print. The planner tests the entire
// destination circle for blank paper and gives source coordinates in canvas pixels.
const Detail = ({ lens, src, t, theme }: { lens: Lens; src: string; t: number; theme: ChannelTheme }) => {
  const { x, y, cx, cy } = lens;
  const r = 174;
  const zoom = 2.15;
  return <>
    <svg style={fill} viewBox="0 0 1920 1080" fill="none" stroke={theme.danger} strokeWidth="3">
      <path d={`M${x} ${y} L${cx} ${cy}`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t} />
      <circle cx={x} cy={y} r={8} fill={theme.bg} opacity={Math.min(1, t * 5)} />
    </svg>
    <div style={{ position: "absolute", left: cx - r, top: cy - r, width: 2*r, height: 2*r,
      opacity: t, overflow: "hidden", borderRadius: "50%", background: theme.bg,
      boxShadow: `0 0 0 7px ${theme.bg}, 0 0 0 10px ${theme.ink}, 0 14px 28px #21170d22`,
      transform: `scale(${.82 + .18*t})` }}>
      <Img src={src} style={{ position: "absolute", objectFit: "contain",
        width: 1920*zoom, height: 1080*zoom, left: r - x*zoom, top: r - y*zoom }} />
    </div>
  </>;
};

const Pair = ({ plan, a, b, theme }: {
  plan: Extract<Plan, {layout: "duet" | "crossing"}>; a: number; b: number; theme: ChannelTheme;
}) => {
  const crossing = plan.layout === "crossing";
  const link = crossing ? "into" : plan.link;
  const size = Math.min(60, 1130 / Math.max(plan.left.length, plan.right.length));
  return <div style={{ position: "absolute", top: crossing ? 64 : 930, left: 120, right: 120,
    display: "grid", gridTemplateColumns: "1fr 192px 1fr", alignItems: "center",
    color: theme.ink, font: `700 ${size}px/1.1 ${FONTS.serif}`, letterSpacing: "-.02em" }}>
    <div style={{ opacity: a, textAlign: "right" }}>{plan.left}</div>
    <div style={{ opacity: b, textAlign: "center", color: theme.warning, fontStyle: "italic" }}>
      {link === "and" ? "&" : <svg width="145" height="56" viewBox="0 0 145 56" style={{ display: "block", margin: "auto" }}>
        <path d={link === "into" ? "M6 32 Q68 16 136 27 M112 9 L137 27 L110 44" : "M85 2 L60 54"}
          pathLength={1} strokeDasharray={1} strokeDashoffset={1-b} fill="none" stroke={theme.warning}
          strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
      </svg>}
    </div>
    <div style={{ opacity: b, color: theme.danger, transform: `translateX(${12*(1-b)}px)` }}>{plan.right}</div>
  </div>;
};

export const DirectedPrint: React.FC<{ beat: Beat; theme: ChannelTheme }> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const plan: Plan = beat.data_payload.hero_direction;
  const src = staticFile(beat.data_payload.asset_file);
  const [left, top, width, height] = slots[plan.layout];
  const { hit, focus, accents } = plan;
  const finish = accents[0]?.finish ?? hit;
  const firstIn = ease(frame, hit, .31 * fps);
  const secondIn = "second" in plan ? ease(frame, plan.second, .33 * fps) : 0;
  const crossing = plan.layout === "crossing";
  const split = crossing && plan.split;
  const sequence = plan.layout === "sequence";
  const focusIn = ease(frame, focus - .42*fps, .84*fps);
  const hold = accents.find(a => a.beat !== beat.id);
  const turn = hold ? ease(frame, hold.at, .85*fps) : 0;

  // A list develops in three passes. A transfer travels across the page, while
  // a scene-setting print gains colour from the centre on the operative word.
  let ink = ease(frame, hit - .2*fps, Math.max(.72*fps, finish-hit));
  if (crossing) {
    ink = ease(frame, Math.min(hit, plan.second - .65*fps), Math.max(.78*fps, plan.second-hit));
  } else if (sequence && plan.turns.length === 2) {
    ink = [0, ...plan.turns].reduce((sum, at) => sum + ease(frame, at, .65*fps), 0) / 3;
  } else if (sequence) {
    ink = .34 * focusIn + .66 * ink;
  }
  const wipe = sequence || crossing || plan.layout === "duet";
  const edge = ink * 120 - 10;
  const maskImage = wipe
    ? `linear-gradient(90deg, black ${edge-10}%, transparent ${edge+10}%)`
    : `radial-gradient(ellipse farthest-corner, black ${edge-10}%, transparent ${edge+10}%)`;
  const detailIn = ease(frame, hit - .1*fps, .56*fps);
  const reveal = plan.layout === "detail" ? detailIn * (1-turn) : 0;
  const settle = plan.layout === "print" ? .025 * ink : 0;
  const chips: Chip[] = beat.data_payload.recap_chips || [];

  return <div style={{ ...fill, overflow: "hidden" }}>
    <div style={{ position: "absolute", left, top, width, height,
      ...(width < 1920 ? {mixBlendMode: "multiply", filter: "contrast(1.09) brightness(1.12)",
        maskImage: "linear-gradient(to right, transparent, black 4%, black 96%, transparent), linear-gradient(transparent, black 5%, black 95%, transparent)",
        maskComposite: "intersect"} : {}),
      transform: `scale(${1 + settle + .035*turn})` }}>
      <Img src={src} style={{ ...image, filter: `grayscale(1) contrast(${1.15 - .15*focusIn})`,
        opacity: .73 + .24*focusIn, maskImage: split
          ? "linear-gradient(to right, black 44%, transparent 52%)" : undefined }} />
      <Img src={src} style={{ ...image, maskImage }} />
    </div>
    {plan.layout === "detail" && <Detail src={src} lens={plan.lens} t={reveal} theme={theme} />}
    {(plan.layout === "duet" || crossing) && <Pair plan={plan} theme={theme}
      a={crossing ? ease(frame, -fps*.1, fps*.42) : firstIn} b={secondIn} />}
    {plan.layout === "figures" && chips.map((chip, i) => {
      const t = i ? secondIn : ease(frame, -fps*.1, fps*.42);
      const color = semanticColor(theme, chip.tone);
      return <div key={i} style={{ position: "absolute", ...(i ? {right: 84, bottom: 76} : {left: 84, top: 76}),
        width: 454, textAlign: i ? "right" : "left", opacity: t, transform: `translateY(${12*(1-t)}px)` }}>
        <div style={{ font: `700 ${Math.min(86, 760/chip.stat.length)}px/1 ${FONTS.serif}`,
          letterSpacing: "-.035em", whiteSpace: "nowrap", color }}>{chip.stat}</div>
        <div style={{ height: 4, margin: "8px 0 14px", background: color,
          transformOrigin: i ? "right" : "left", transform: `scaleX(${t*(.33 + .67*firstIn)})` }} />
        <div style={{ font: `700 30px/1.1 ${FONTS.sans}`, textWrap: "balance", color: theme.ink }}>{chip.label}</div>
      </div>;
    })}
  </div>;
};
