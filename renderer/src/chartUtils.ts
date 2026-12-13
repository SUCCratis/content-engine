import { Beat } from "./types";

export interface NiceScale {
  min: number;
  max: number;
  step: number;
  ticks: number[];
}

/**
 * Wilkinson/D3-style nice() axis scaling: produces clean human-readable intervals
 * (1, 2, 2.5, 5, 10 * 10^k) instead of raw decimal min..max divisions.
 */
export function computeNiceScale(
  minVal: number,
  maxVal: number,
  tickCount = 5
): NiceScale {
  const lo = Number.isFinite(minVal) ? minVal : 0;
  let hi = Number.isFinite(maxVal) ? maxVal : lo + 1;
  if (hi <= lo) {
    hi = lo + 1;
  }

  const rawSpan = hi - lo;
  const rawStep = rawSpan / Math.max(2, tickCount - 1);
  const mag = Math.pow(10, Math.floor(Math.log10(rawStep)));
  const norm = rawStep / mag;

  let niceNorm = 10;
  if (norm <= 1.0) niceNorm = 1.0;
  else if (norm <= 2.0) niceNorm = 2.0;
  else if (norm <= 2.5) niceNorm = 2.5;
  else if (norm <= 5.0) niceNorm = 5.0;

  const step = niceNorm * mag;
  const niceMin = Math.floor(lo / step) * step;
  const niceMax = Math.ceil(hi / step) * step;

  const ticks: number[] = [];
  let cur = niceMin;
  let guard = 0;
  while (cur <= niceMax + step * 0.001 && guard < 24) {
    const clean = Math.abs(cur) < 1e-9 ? 0 : Number(cur.toFixed(6));
    ticks.push(clean);
    cur += step;
    guard += 1;
  }

  return {
    min: Number(niceMin.toFixed(6)),
    max: Number(niceMax.toFixed(6)),
    step: Number(step.toFixed(6)),
    ticks,
  };
}

/**
 * Formats crisp per-beat source attribution ONLY from that beat's own verified metadata.
 * Returns "" if the beat carries no verified source_name (never prints global boilerplate).
 */
export function formatBeatSourceAttribution(beat: Beat): string {
  const rawName = (beat.source_name || "").trim();
  if (!rawName) {
    return "";
  }
  const cleanName = dedupeSourceNames(
    rawName.replace(/^source:\s*/i, "").replace(/\s*\(Python computed\)/i, "").trim()
  );
  const ds = (beat.dataset_or_date || "").trim();
  if (!ds) {
    return `Source: ${cleanName}`;
  }
  // A chart that draws several datasets gets the plain source names: naming only the first
  // dataset's series ID would credit one series for the whole chart.
  if (ds.includes(";")) {
    return `Source: ${cleanName}`;
  }
  const combined = `Source: ${cleanName} · ${ds}`;
  return combined.length > 88 ? `Source: ${cleanName}` : combined;
}

/**
 * "A (X); A (X)" and "A (X) & B (Y); B (Y)" list a source twice when several datasets share a
 * publisher: keep each publisher once, in first-seen order, joined with " & ".
 */
export function dedupeSourceNames(name: string): string {
  const parts = name
    .split(";")
    .flatMap((p) => p.split(/\)\s*&\s*/).map((q, i, arr) => (i < arr.length - 1 ? `${q})` : q)))
    .map((p) => p.trim())
    .filter(Boolean);
  const seen = new Set<string>();
  const kept: string[] = [];
  for (const p of parts) {
    const acronym = p.match(/\(([^)]+)\)\s*$/);
    const key = (acronym ? acronym[1] : p).toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    kept.push(p);
  }
  return kept.join(" & ");
}
