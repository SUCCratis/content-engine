import React from "react";
import { Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "../fonts";
import { Beat, ChannelTheme, semanticColor } from "../types";

type Accent = { text: string; at: number; finish: number; beat: string; echo?: boolean; emphasis?: number };
type Direction = {
  hit: number;
  focus: number;
  accents: Accent[];
} & (
  | { layout: "plate" | "spread" }
  | { layout: "recap"; second: number }
  | { layout: "bridge"; left: string; right: string; second: number; split: boolean }
  | { layout: "pair"; left: string; right: string; link: "and" | "into"; second: number }
);
type Chip = { stat: string; label: string; tone?: string };

const rise = (frame: number, start: number, duration: number) =>
  interpolate(frame, [start, start + Math.max(1, duration)], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(.22, .72, .24, 1),
  });

const box = (left: number, top: number, width: number, height: number): React.CSSProperties =>
  ({ position: "absolute", left, top, width, height });

const center: React.CSSProperties = {
  display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center",
};
const serif: React.CSSProperties = {
  fontFamily: FONTS.serif, fontWeight: 700, lineHeight: 1.02, letterSpacing: "-0.035em",
  textWrap: "balance", overflowWrap: "anywhere",
};

// Size against the final text, including unrevealed words. No measuring on a moving frame.
function fit(text: string, width: number, max: number, lines = 1): number {
  const longest = Math.max(1, ...text.split(/\s+/).map(w => w.length));
  return Math.min(max, width / (.56 * longest), (width * lines) / (.55 * Math.max(1, text.length)));
}

const Flourish = ({ t, color }: { t: number; color: string }) => (
  <svg width="100%" height="28" viewBox="0 0 480 28" preserveAspectRatio="none" style={{ display: "block" }}>
    <path d="M3 20 Q179 -2 477 10 Q256 9 122 22" fill="none" stroke={color} strokeWidth="4"
      strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - t} />
  </svg>
);

/** Keep the whole drawing. Lift the scanned paper to white before multiplying
 * the ink onto the canvas. Only a two-subject transition masks half the print. */
const Engraving = ({ file, rect, progress, split, entrance, focus }: {
  file: string; rect: React.CSSProperties; progress: number; split: boolean; entrance: number; focus: number;
}) => {
  const edge = progress * 120 - 10;
  const mask = "linear-gradient(to right, transparent, black 7%, black 93%, transparent)";
  const image: React.CSSProperties = { position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "contain" };
  return (
    <div style={{ ...rect, mixBlendMode: "multiply", maskImage: mask, filter: "contrast(1.09) brightness(1.12)",
      transform: `translateY(${(1 - entrance) * 22}px)` }}>
      <div style={{ position: "absolute", inset: 0,
        maskImage: "linear-gradient(transparent, black 8%, black 92%, transparent)" }}>
        <Img src={staticFile(file)} style={{ ...image, filter: `grayscale(1) contrast(${1.7 - .7 * focus})`,
          opacity: .56 + .4 * focus,
          maskImage: split ? "linear-gradient(to right, black 44%, transparent 52%)" : undefined }} />
        <Img src={staticFile(file)} style={{ ...image,
          maskImage: `linear-gradient(to right, black ${edge - 9}%, transparent ${edge + 9}%)` }} />
      </div>
    </div>
  );
};

const InkArrow = ({ t, color }: { t: number; color: string }) => (
  <svg width="178" height="90" viewBox="0 0 178 90" fill="none" stroke={color}
    strokeWidth="5" strokeLinecap="round" strokeLinejoin="round">
    <path d="M6 60 Q68 16 168 42 M135 14 L169 42 L129 61"
      pathLength="1" strokeDasharray="1" strokeDashoffset={1 - t} />
  </svg>
);

export const StillHero: React.FC<{ beat: Beat; theme: ChannelTheme }> = ({ beat, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const plan: Direction = beat.data_payload.hero_direction;
  const { layout, accents, hit } = plan;
  const second = "second" in plan ? plan.second : hit;
  const spread = layout === "spread";
  const pair = layout === "pair";
  const bridge = layout === "bridge";
  const recap = layout === "recap";
  const chips: Chip[] = beat.data_payload.recap_chips || [];
  const entrance = rise(frame, -fps * .12, fps * .65);
  const firstIn = rise(frame, hit, fps * .36);
  const secondIn = rise(frame, second, fps * .36);
  const first = accents[0];
  const ink = bridge
    ? rise(frame, Math.min(hit, second - .55 * fps), Math.max(.55 * fps, second - hit))
    : rise(frame, hit, Math.max(.6 * fps, (first?.finish ?? hit) - hit));
  const rect = spread ? box(660, 186, 1260, 708)
    : recap ? box(390, 186, 1140, 641)
    : bridge ? box(208, 192, 1504, 846)
    : pair ? box(236, 10, 1448, 814)
    : box(288, 157, 1344, 756);
  const title = beat.headline;
  const red = theme.danger;
  const label = (text: string, x: number, y: number, t: number, color: string) => (
    <div style={{ ...box(x, y, 754, 150), ...center, ...serif, color,
      fontSize: fit(text, 754, text.length > 21 ? 68 : 88, text.length > 21 ? 2 : 1), opacity: t,
      transform: `translateY(${18 * (1 - t)}px)` }}>{text}</div>
  );

  return (
    <div style={{ position: "absolute", inset: 0, color: theme.ink }}>
      <Engraving file={beat.data_payload.asset_file} rect={rect} progress={ink}
        split={bridge && plan.split} entrance={entrance}
        focus={rise(frame, plan.focus - fps * .35, fps * .8)} />

      {bridge ? <>
        {label("From " + plan.left, 76, 64, 1, theme.ink)}
        <div style={{ ...box(871, 106, 178, 90) }}>
          <InkArrow t={rise(frame, second - .55 * fps, .55 * fps)} color={red} />
        </div>
        {label("to " + plan.right, 1090, 64, secondIn, red)}
      </> : pair ? <>
        <div style={{ ...box(84, 806, 1752, 166), ...center, ...serif, fontSize: fit(title, 1700, 94),
          opacity: 1 - rise(frame, hit - fps * .28, fps * .27) }}>{title}</div>
        {label(plan.left, 78, 802, firstIn, theme.ink)}
        <div style={{ ...box(871, 832, 178, 106), ...center }}>
          {plan.link === "and"
            ? <span style={{ ...serif, fontSize: 108, fontWeight: 500, fontStyle: "italic",
                opacity: rise(frame, second - fps * .29, fps * .32), color: theme.warning }}>&amp;</span>
            : <InkArrow t={rise(frame, second - .5 * fps, .5 * fps)} color={red} />}
        </div>
        {label(plan.right, 1088, 802, secondIn, red)}
        <div style={box(1250, 966, 426, 28)}><Flourish t={secondIn} color={red} /></div>
      </> : spread ? (
        <div style={{ ...box(92, 78, 592, 490), ...serif, display: "flex", alignItems: "flex-end",
          fontSize: fit(title, 592, 109, 3.6), opacity: entrance }}>{title}</div>
      ) : (
        <div style={{ ...box(88, 52, 1744, 140), ...center, ...serif,
          fontSize: fit(title, 1744, 100), opacity: entrance }}>{title}</div>
      )}

      {recap && chips.map((chip, i) => {
        const color = semanticColor(theme, chip.tone);
        const t = i ? secondIn : entrance;
        return (
          <div key={i} style={{ ...box(i ? 1420 : 68, 410, 432, 280), opacity: t,
            textAlign: "center", transform: `translateY(${(1 - t) * 18}px)` }}>
            <div style={{ ...serif, color, fontSize: fit(chip.stat, 432, 92),
              fontVariantNumeric: "tabular-nums", whiteSpace: "nowrap" }}>{chip.stat}</div>
            <Flourish color={color} t={t} />
            <div style={{ fontFamily: FONTS.sans, fontSize: fit(chip.label, 423, 31, 2),
              fontWeight: 700, lineHeight: 1.18, textWrap: "balance" }}>{chip.label}</div>
          </div>
        );
      })}

      {spread && <div style={box(106, 592, 320, 28)}><Flourish t={firstIn} color={red} /></div>}
      {!spread && first?.echo && <div style={box(702, 164, 516, 28)}><Flourish t={firstIn} color={red} /></div>}
      {accents.map((a, i) => {
        if (a.echo || ((pair || bridge) && i === 0)) return null;
        const next = accents[i + 1];
        const enter = rise(frame, a.at, .35 * fps);
        const exit = next ? rise(frame, next.at - .25 * fps, .25 * fps) : 0;
        const width = spread ? 570 : 1650;
        return (
          <div key={i} style={{
            ...(spread ? box(94, 650, width, 344) : box(135, recap ? 836 : 896, width, 122)),
            ...(spread ? {} : center), ...serif, fontWeight: 500, fontStyle: "italic",
            letterSpacing: "-.018em", color: a.emphasis === undefined ? red : theme.ink, lineHeight: 1.08,
            fontSize: fit(a.text, width, spread ? 68 : 70, spread ? 4 : 1),
            opacity: enter * (1 - exit), transform: `translateY(${(1 - enter) * 14}px)`,
          }}><span style={{ position: "relative", display: "block" }}>{a.text}
            {a.emphasis !== undefined && (
              <span style={{ position: "absolute", left: 0, top: 0, width: "100%", color: red,
                clipPath: `inset(0 ${100 * (1 - rise(frame, a.emphasis, fps * .65))}% 0 0)` }}>
                {a.text}
              </span>
            )}
          </span></div>
        );
      })}
    </div>
  );
};
