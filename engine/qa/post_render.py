"""Post-render QA: free mechanical checks on the finished video, plus an optional AI frame review.

Writes `06_qa_report.md` next to the storyboard. Checks catch what a viewer notices first:
the same visual shown twice, the same figure repeated, long runs of one component, repeated
headlines or narration, clippings the layout crops, and a padded ending. The AI review
(`engine/qa/frame_review.py`) asks a vision model whether each clipping/hero frame shows what
the narration says.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from engine.models import Storyboard, VisualComponentType
from engine.qa.still_checks import check_stills

# One settled frame per beat: late enough that entrance animations are done.
FRAME_POSITION = 0.65
HASH_SIDE = 16  # 16x16 difference hash = 256 bits
DUPLICATE_MAX_BITS = 20  # <= this many differing bits (of 256) counts as "same picture"
MAX_COMPONENT_RUN = 3
NARRATION_REPEAT_JACCARD = 0.5
ENDING_MAX_SECONDS = 45.0
# Clipping stage inside EditorialClipping.tsx (1920x1080 minus padding, headline, footer).
CLIPPING_STAGE_ASPECT = 1728 / 840
CLIPPING_MAX_HIDDEN_INK = 0.01  # dark-pixel share allowed in a strip the layout hides
_ASSET_EXTS = (".png", ".jpg", ".jpeg", ".webp")
_CLIPPING_COMPONENTS = {VisualComponentType.EDITORIAL_CLIPPING, VisualComponentType.EDITORIAL_ARTIFACT}


@dataclass
class Finding:
    check: str
    severity: str  # "fail" | "warn"
    message: str
    beat_id: str = ""
    time_s: float | None = None


@dataclass
class QAReport:
    findings: list[Finding] = field(default_factory=list)
    frames: dict[str, Path] = field(default_factory=dict)
    reviewed_by: str = ""

    @property
    def failed(self) -> bool:
        return any(f.severity == "fail" for f in self.findings)


def _beat_time(sb: Storyboard, idx: int) -> float:
    """Where the beat starts, in seconds (what the report shows)."""
    return sb.beats[idx].start_frame / sb.fps


def _frame_time(sb: Storyboard, idx: int) -> float:
    """The settled moment inside the beat that QA samples."""
    b = sb.beats[idx]
    return (b.start_frame + b.duration_frames * FRAME_POSITION) / sb.fps


def _ts(seconds: float | None) -> str:
    if seconds is None:
        return ""
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


# ---------------------------------------------------------------- frames & hashes


def extract_beat_frames(video: Path, sb: Storyboard, out_dir: Path, width: int = 960) -> dict[str, Path]:
    """One settled JPEG per beat (ffmpeg fast seek)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    frames: dict[str, Path] = {}
    for i, b in enumerate(sb.beats):
        path = out_dir / f"{i + 1:02d}_{b.id}.jpg"
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{_frame_time(sb, i):.3f}", "-i", str(video),
             "-frames:v", "1", "-vf", f"scale={width}:-2", str(path)],
            check=True,
        )
        frames[b.id] = path
    return frames


def frame_hash(path: Path) -> np.ndarray:
    """256-bit difference hash: grayscale 17x16, compare horizontal neighbours."""
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf",
         f"scale={HASH_SIDE + 1}:{HASH_SIDE}:flags=area,format=gray", "-f", "rawvideo", "-"],
        capture_output=True, check=True,
    ).stdout
    px = np.frombuffer(raw, np.uint8).reshape(HASH_SIDE, HASH_SIDE + 1).astype(np.int16)
    return (px[:, 1:] > px[:, :-1]).flatten()


# ---------------------------------------------------------------- checks


def _held(b) -> bool:
    """`Visual: hold` beats show the previous picture, so picture checks skip them."""
    return bool(b.data_payload.get("held")) or (b.visual or "").strip().lower() == "hold"


def check_duplicate_visuals(sb: Storyboard, hashes: dict[str, np.ndarray]) -> list[Finding]:
    """Two different picture beats (clippings, heroes, custom scenes) whose settled frames look the same.

    Data beats (stat cards, charts) share one layout, so pixels can't tell them apart; they are
    compared by their data in `check_repeated_figures` instead.
    """
    out: list[Finding] = []
    picture = [(k, b) for k, b in enumerate(sb.beats)
               if b.id in hashes and not _figure_fingerprint(b) and not _held(b)]
    for j, (idx, bj) in enumerate(picture):
        for _, bi in picture[:j]:
            dist = int(np.count_nonzero(hashes[bi.id] != hashes[bj.id]))
            if dist <= DUPLICATE_MAX_BITS:
                out.append(Finding("duplicate_visual", "fail",
                                   f"looks the same as {bi.id} ({dist}/256 bits differ)", bj.id, _beat_time(sb, idx)))
                break
    return out


def _figure_fingerprint(b) -> str:
    p = b.data_payload or {}
    if b.visual_component == VisualComponentType.STAT_CALLOUT:
        return str(p.get("hero_stat") or p.get("reveal_stat") or "").strip()
    if b.visual_component == VisualComponentType.RANKED_BAR_BREAKDOWN:
        rows = p.get("rows") or p.get("bars") or p.get("items") or []
        return repr([(r.get("label"), r.get("value")) for r in rows if isinstance(r, dict)])
    if b.visual_component == VisualComponentType.MULTI_SERIES_CHART:
        # Same lines on screen = same chart, even with a different drawn-to point or zoom: viewers
        # see a repeat (check_repeated_figures reports a changed emphasis as a warn, not a fail).
        keys = ("labels", "values", "secondary_values")
        return repr([p.get(k) for k in keys]) if p.get("values") else ""
    return ""


def check_repeated_figures(sb: Storyboard) -> list[Finding]:
    """The same stat card figure or the same bar set shown on more than one beat."""
    seen: dict[str, str] = {}
    out: list[Finding] = []
    for i, b in enumerate(sb.beats):
        fp = _figure_fingerprint(b)
        if not fp or fp in ("[]", "''"):
            continue
        key = f"{b.visual_component.value}:{fp}"
        if key in seen:
            p = b.data_payload or {}
            emphasis = any(p.get(k) is not None for k in ("threshold_index", "reveal_through_index", "start_drawn_index", "zoom_tail"))
            sev = "warn" if b.visual_component == VisualComponentType.MULTI_SERIES_CHART and emphasis else "fail"
            out.append(Finding("repeated_figure", sev,
                               f"{b.visual_component.value} shows the same data as {seen[key]}"
                               + (f" ({fp})" if b.visual_component == VisualComponentType.STAT_CALLOUT else ""),
                               b.id, _beat_time(sb, i)))
        else:
            seen[key] = b.id
    return out


def check_still_layouts(sb: Storyboard) -> list[Finding]:
    """Test what the renderer received, without replanning and masking a bad render."""
    out: list[Finding] = []
    previous = None
    for b in sb.beats:
        if _held(b):
            continue
        p = b.data_payload
        if (b.visual_component != VisualComponentType.MEDIA_OR_3D_HERO
                or not p.get("asset_file") or p.get("asset_kind") == "video"):
            previous = None
            continue
        layout = (p.get("hero_direction") or {}).get("layout", "lower third")
        if previous and previous[0] == layout:
            out.append(Finding("repeated_still_layout", "fail",
                               f"Same {layout} layout as previous picture {previous[1]}",
                               b.id, b.start_frame / sb.fps))
        previous = (layout, b.id)
    return out


def check_component_runs(sb: Storyboard) -> list[Finding]:
    out: list[Finding] = []
    run_start = 0
    beats = [b for b in sb.beats if not _held(b)]
    for i in range(1, len(beats) + 1):
        if i < len(beats) and beats[i].visual_component == beats[run_start].visual_component:
            continue
        if i - run_start > MAX_COMPONENT_RUN:
            out.append(Finding("component_run", "warn",
                               f"{i - run_start} {beats[run_start].visual_component.value} beats in a row",
                               beats[run_start].id, beats[run_start].start_frame / sb.fps))
        run_start = i
    return out


def check_repeated_headlines(sb: Storyboard) -> list[Finding]:
    out: list[Finding] = []
    for i in range(1, len(sb.beats)):
        a, b = sb.beats[i - 1], sb.beats[i]
        if a.headline and a.headline.strip().lower() == b.headline.strip().lower():
            out.append(Finding("repeated_headline", "warn", f'same headline as {a.id}: "{b.headline}"',
                               b.id, _beat_time(sb, i)))
    return out


_WORD = re.compile(r"[a-z0-9.%$]+")


def _shingles(text: str, n: int = 3) -> set[tuple[str, ...]]:
    w = _WORD.findall(text.lower())
    return {tuple(w[k:k + n]) for k in range(max(0, len(w) - n + 1))}


def check_repeated_narration(sb: Storyboard) -> list[Finding]:
    """A beat that re-says an earlier, non-adjacent beat (3-word shingle overlap)."""
    out: list[Finding] = []
    sh = [_shingles(b.narration) for b in sb.beats]
    for j in range(len(sb.beats)):
        for i in range(max(0, j - 1)):
            if not sh[i] or not sh[j]:
                continue
            jac = len(sh[i] & sh[j]) / len(sh[i] | sh[j])
            if jac >= NARRATION_REPEAT_JACCARD:
                out.append(Finding("repeated_narration", "warn",
                                   f"re-says {sb.beats[i].id} ({jac:.0%} overlap)", sb.beats[j].id, _beat_time(sb, j)))
                break
    return out


_FIGURE = re.compile(r"\$?\d[\d,]*(?:\.\d+)?")


def _spoken_figures(text: str) -> set[str]:
    """Figures said in a beat, normalised ("$4.9" -> "4.9"); bare years are not figures."""
    out: set[str] = set()
    for m in _FIGURE.finditer(text):
        tok = m.group().lstrip("$").replace(",", "").rstrip(".")
        if not tok:
            continue
        if re.fullmatch(r"(19|20)\d\d", tok) and not m.group().startswith("$"):
            continue
        out.add(tok)
    return out


def check_repeated_figures_spoken(sb: Storyboard) -> list[Finding]:
    """A beat whose figures were all said before (>= 2 of them), or a figure said a third time."""
    out: list[Finding] = []
    said: dict[str, list[str]] = {}
    for i, b in enumerate(sb.beats):
        figs = _spoken_figures(b.narration)
        again = sorted(f for f in figs if f in said)
        if len(again) >= 2 and len(again) == len(figs):
            first = sorted({said[f][0] for f in again})
            out.append(Finding("repeated_figures_spoken", "warn",
                               f"re-says {', '.join(again)} (already said in {', '.join(first)})", b.id, _beat_time(sb, i)))
        else:
            third = [f for f in figs if len(said.get(f, [])) >= 2]
            if third:
                out.append(Finding("repeated_figures_spoken", "warn",
                                   f"says {', '.join(third)} for at least the third time", b.id, _beat_time(sb, i)))
        for f in figs:
            said.setdefault(f, []).append(b.id)
    return out


def check_ending_length(sb: Storyboard) -> list[Finding]:
    """The final chapter (by chapter label) should land quickly."""
    if not sb.beats:
        return []
    last_label = sb.beats[-1].chapter_label
    k = len(sb.beats) - 1
    while k > 0 and sb.beats[k - 1].chapter_label == last_label:
        k -= 1
    start = sb.beats[k].start_frame / sb.fps
    seconds = (sb.total_frames - sb.outro_frames) / sb.fps - start  # the end card is not the ending
    if seconds > ENDING_MAX_SECONDS:
        return [Finding("long_ending", "warn",
                        f'final chapter "{last_label}" runs {seconds:.0f}s (aim for <= {ENDING_MAX_SECONDS:.0f}s)',
                        sb.beats[k].id, start)]
    return []


def _mmss(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def runtime_floor_line(sb: Storyboard) -> str:
    """One line for the audio stage: runtime, intro/outro, and the margin over the channel's floor."""
    runtime = sb.total_frames / sb.fps
    extras = []
    if sb.intro_frames:
        extras.append(f"intro {sb.intro_frames / sb.fps:.1f}s")
    if sb.outro_frames:
        extras.append(f"end card {sb.outro_frames / sb.fps:.1f}s")
    line = f"Runtime {_mmss(runtime)}" + (f" (incl. {', '.join(extras)})" if extras else "")
    floor = sb.channel_profile.bookends.min_runtime_seconds
    if floor > 0:
        margin = runtime - floor
        tag = "[green]" if margin >= 0 else "[bold red]"
        line += f" | floor {_mmss(floor)}: {tag}{'+' if margin >= 0 else '-'}{abs(margin):.0f}s[/]"
    return line


def check_runtime_floor(sb: Storyboard) -> list[Finding]:
    """The channel's minimum runtime (e.g. 8:00 plus a margin, for mid-roll ads)."""
    floor = sb.channel_profile.bookends.min_runtime_seconds
    runtime = sb.total_frames / sb.fps
    if floor > 0 and runtime < floor:
        return [Finding("runtime_floor", "fail",
                        f"runs {_mmss(runtime)}, under the channel floor of {_mmss(floor)} by {floor - runtime:.0f}s")]
    return []


def _gray(path: Path, width: int = 400) -> np.ndarray | None:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    try:
        w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
    except ValueError:
        return None
    height = max(2, round(width * h / w / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf",
                          f"scale={width}:{height}:flags=area,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(height, width)


def _ink_share(strip: np.ndarray, paper: float) -> float:
    """Share of pixels clearly darker than the page (text, lines, photo detail)."""
    return float((strip < paper - 45).mean()) if strip.size else 0.0


def check_clipping_crop(sb: Storyboard, assets_dir: Path) -> list[Finding]:
    """Clipping images where `objectFit: cover` hides strips that contain ink (not just blank margin)."""
    out: list[Finding] = []
    for i, b in enumerate(sb.beats):
        if b.visual_component not in _CLIPPING_COMPONENTS or _held(b):
            continue
        asset = next((assets_dir / f"{b.id}{e}" for e in _ASSET_EXTS if (assets_dir / f"{b.id}{e}").exists()), None)
        img = _gray(asset) if asset else None
        if img is None:
            continue
        h, w = img.shape
        paper = float(np.median(img))
        if w / h > CLIPPING_STAGE_ASPECT:  # wider than the stage: sides are cut
            cut = round((w - h * CLIPPING_STAGE_ASPECT) / 2)
            strips, side = (img[:, :cut], img[:, w - cut:]), "left/right edges"
        else:  # taller: top and bottom are cut
            cut = round((h - w / CLIPPING_STAGE_ASPECT) / 2)
            strips, side = (img[:cut, :], img[h - cut:, :]), "top/bottom edges"
        if cut < 1:
            continue
        ink = max(_ink_share(s, paper) for s in strips)
        if ink > CLIPPING_MAX_HIDDEN_INK:
            out.append(Finding("clipping_cropped", "fail",
                               f"layout hides content at the {side} of {asset.name} ({ink:.1%} ink in the cut strip); "
                               f"re-crop to ~{CLIPPING_STAGE_ASPECT:.2f}:1 with a margin",
                               b.id, _beat_time(sb, i)))
    return out


# ---------------------------------------------------------------- runner & report


def run_mechanical_checks(sb: Storyboard, frames: dict[str, Path], assets_dir: Path,
                          *, baseline=None, measurements=None) -> list[Finding]:
    hashes = {bid: frame_hash(p) for bid, p in frames.items()}
    findings: list[Finding] = []
    for fn in (check_repeated_figures, check_still_layouts, check_component_runs, check_repeated_headlines,
               check_repeated_narration, check_repeated_figures_spoken, check_ending_length,
               check_runtime_floor):
        findings += fn(sb)
    findings += check_duplicate_visuals(sb, hashes)
    findings += check_clipping_crop(sb, assets_dir)
    findings += check_stills(sb, assets_dir, baseline=baseline, measurements=measurements)
    order = {b.id: i for i, b in enumerate(sb.beats)}
    findings.sort(key=lambda f: (order.get(f.beat_id, 10**6), f.check))
    return findings


def write_report(report: QAReport, sb: Storyboard, path: Path) -> Path:
    fails = [f for f in report.findings if f.severity == "fail"]
    warns = [f for f in report.findings if f.severity == "warn"]
    lines = [
        f"# Post-render QA — {sb.title}",
        "",
        f"**{'FAIL' if fails else 'PASS'}** · {len(fails)} fail · {len(warns)} warn · {len(sb.beats)} beats"
        + (f" · frame review: {report.reviewed_by}" if report.reviewed_by else " · frame review: off"),
        "",
    ]
    if not report.findings:
        lines.append("No issues found.")
    else:
        lines += ["| Time | Beat | Check | Severity | Finding |", "|---|---|---|---|---|"]
        for f in report.findings:
            msg = f.message.replace("|", "/")
            lines.append(f"| {_ts(f.time_s)} | {f.beat_id} | {f.check} | {f.severity} | {msg} |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
