"""Local 360p review of selected beats using cached media only."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import re
import subprocess
import tempfile

from engine.models import Storyboard
from engine.packaging.hero_direction import direct_stills
from engine.qa.post_render import Finding, QAReport, check_still_layouts, run_mechanical_checks, write_report
from engine.qa.still_checks import check_stills

RENDERER = Path(__file__).resolve().parents[2] / "renderer"


def select(beats, requested):
    selected = []
    for key in requested.split(","):
        matches = [b for b in beats if b.id == key or b.id.startswith(key + "_")]
        if len(matches) != 1 or matches[0].data_payload.get("held"):
            raise ValueError(f"{key}: choose one visible beat (use its full id if ambiguous)")
        if matches[0] not in selected:
            selected.append(matches[0])
    return selected


def clip_range(b, fps, findings):
    d = b.data_payload.get("hero_direction", {})
    cue = b.cues[0].resolved_frame if b.cues else None
    local = d.get("second", d.get("hit", cue - b.start_frame if cue is not None else b.duration_frames // 2))
    for f in findings:
        if f.check == "spoken_copy":
            local = round(f.time_s * fps) - b.start_frame
    size = min(4 * fps, b.duration_frames)
    sample = min(b.duration_frames - 1, local + round(.55 * fps))
    offset = max(0, min(sample - size // 2, b.duration_frames - size))
    return b.start_frame + offset, b.start_frame + offset + size - 1, b.start_frame + sample


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def label(findings, area=None):
    def short(f):
        if f.check == "small_art":
            return "<25%"
        if f.check == "art_shrink":
            return f.message.split()[0] + " shrink"
        if f.check == "family_run":
            return "family run"
        if f.check == "repeated_still_layout":
            return "adjacent"
        if f.check == "spoken_copy":
            return f.message.split()[0] + " copy"
        if f.check == "layout_window":
            return f.message.split(" in ")[0] + "/60s"
        return f.check
    flags = "   ".join(short(f) for f in findings if f.check != "family_share")
    return (f"art {area:.1%}   " if area is not None else "") + (flags or "clear")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=Path)
    parser.add_argument("--beats", required=True, help="Comma-separated beat ids or flags")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--before", type=Path, help="Reuse a previous beat-check directory as baseline")
    args = parser.parse_args()
    ep = args.episode.resolve()
    out = (args.out or ep / "previews" / "beat-check").resolve()
    out.mkdir(exist_ok=True, parents=True)
    before = Storyboard.model_validate_json((ep / "main_props.json").read_bytes())
    video = ep / "final" / "video_16x9.mp4"
    if not args.before and not video.exists():
        parser.error("A baseline final/video_16x9.mp4 is required")
    fps = before.fps
    clean = [b.model_copy(update={"data_payload": {k:v for k,v in b.data_payload.items()
                                                 if k != "hero_direction"}}) for b in before.beats]
    after = before.model_copy(update={"beats": direct_stills(clean, fps, RENDERER / "public")})
    prior = {}
    old_area, new_area = {}, {}
    if args.before:
        if args.before.resolve() == out:
            parser.error("Choose a separate --out directory for the new round")
        previous = json.loads((args.before / "checks.json").read_text(encoding="utf-8"))
        prior = previous["clips"]
        if "art_share" not in previous:
            parser.error("This baseline predates art measurements. Capture a new baseline first.")
        old_area = previous["art_share"]
        baseline = [Finding(**f) for f in previous["after"]]
    else:
        saved = video.with_suffix(".props.json")
        exported = Storyboard.model_validate_json(saved.read_bytes()) if saved.exists() else before
        baseline = check_stills(exported, ep / "assets", measurements=old_area) + check_still_layouts(exported)
    findings = run_mechanical_checks(after, {}, ep / "assets", baseline=old_area, measurements=new_area)
    write_report(QAReport(findings=findings), after, out / "qa.md")
    flagged = {f.beat_id for f in findings if f.severity == "fail"}
    beats = ([b for b in after.beats if b.id in flagged and not b.data_payload.get("held")]
             if args.beats == "flags" else select(after.beats, args.beats))
    jobs = []
    for b in beats:
        if not re.fullmatch(r"[\w.-]+", b.id):
            parser.error(f"Beat ID cannot be used as a preview filename: {b.id!r}")
        flags = [f for f in findings if f.beat_id == b.id]
        start, end, frame = clip_range(b, fps, flags)
        if args.before:
            if b.id not in prior:
                parser.error(f"Baseline lacks {b.id}")
            old = prior[b.id]
            start, end, frame = old["start"], old["end"], old["frame"]
            if not b.start_frame <= start <= frame <= end < b.start_frame + b.duration_frames:
                parser.error(f"Picture timing changed for {b.id}. Capture a fresh baseline.")
        jobs.append(dict(start=start, end=end, frame=frame, file=str(out / (b.id + ".mp4"))))
        print(b.id, label(flags), flush=True)
    (out / "checks.json").write_text(json.dumps({"before_stills": list(map(asdict, baseline)),
        "baseline_art_share": old_area, "art_share": new_area,
        "after": list(map(asdict, findings)), "clips": {b.id:j for b,j in zip(beats, jobs)}},
        indent=2), encoding="utf-8")
    if not beats:
        print("No visible flagged beats. See", out / "qa.md")
        return int(bool(flagged))
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        spec = tmp / "jobs.json"
        spec.write_text(json.dumps({"jobs": jobs, "props": after.model_dump(mode="json")}), encoding="utf-8")
        subprocess.run(["node", str(Path(__file__).with_name("beat_clips.cjs")), str(spec)],
                       cwd=RENDERER, check=True)
        for i, (b, job) in enumerate(zip(beats, jobs)):
            frame = job["frame"]
            source = args.before / Path(job["file"]).name if args.before else video
            timestamp = frame - job["start"] if args.before else frame
            ff("-ss", timestamp / fps, "-i", source, "-frames:v", 1, "-vf", "scale=640:360", tmp/"before.png")
            ff("-ss", (frame-job["start"])/fps, "-i", job["file"], "-frames:v", 1, tmp/"after.png")
            def title(side, checks, x):
                areas = old_area if side == "BEFORE" else new_area
                message = label([f for f in checks if f.beat_id == b.id], areas.get(b.id))
                text = f"{b.id.split('_')[0]}  {side}  {message}"
                font = r"fontfile='C\:/Windows/Fonts/arial.ttf'" if Path("C:/Windows/Fonts/arial.ttf").exists() else "font=Arial"
                summary = "   ".join("WARN " + f.message for f in checks if f.check == "family_share")
                size = min(19, int(1010 / len(text)))
                style = f"drawtext={font}:expansion=none:x={x}"
                header = f"{style}:fontsize={size}:fontcolor=white:y=9:text='{text}'"
                if i == 0 and summary:
                    header += f",{style}:fontsize=18:fontcolor=0xffce73:y=35:text='{summary}'"
                else:
                    header += f",{style}:fontsize=16:fontcolor=0xcfcac0:y=35:text='Frame {frame}'"
                return header
            filters = ("hstack,pad=1280:424:0:64:color=0x20201f," +
                       title("BEFORE", baseline, 16) + "," + title("AFTER", findings, 656))
            ff("-i", tmp/"before.png", "-i", tmp/"after.png", "-filter_complex", filters,
               "-frames:v", 1, tmp/f"row{i:03}.png")
        ff("-i", tmp/"row%03d.png", "-vf", f"tile=1x{len(jobs)}", "-frames:v", 1, out/"sheet.png")
    print(out / "sheet.png")
    return int(any(b.id in flagged for b in beats))


if __name__ == "__main__":
    raise SystemExit(main())
