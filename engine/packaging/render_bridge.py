"""Bridges Python storyboards, custom/*.tsx scenes, assets/*, and audio into Remotion 4 renders."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from engine.audio.cue_aligner import export_cues_json
from engine.audio.sfx_gen import ensure_ambient_music_bed
from engine.config import EngineSettings
from engine.models import Beat, ShotType, Storyboard

SUPPORTED_IMAGE_EXTS: tuple[str, ...] = (".png", ".jpg", ".jpeg", ".webp")
SUPPORTED_VIDEO_EXTS: tuple[str, ...] = (".mp4", ".mov", ".webm")
SUPPORTED_ASSET_EXTS: tuple[str, ...] = SUPPORTED_VIDEO_EXTS + SUPPORTED_IMAGE_EXTS


def _resolve_npx() -> str:
    found = shutil.which("npx") or shutil.which("npx.cmd")
    if not found:
        raise RuntimeError("Could not find 'npx' on PATH. Please ensure Node.js is installed.")
    return found


def _run_remotion(cmd: list[str], cwd: Path) -> None:
    res = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"Remotion command failed ({res.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )


_PROGRESS_RE = re.compile(r"\b(Rendered|Encoded|Stitched)\s+(\d+)\s*/\s*(\d+)", re.IGNORECASE)


def _run_remotion_with_progress(cmd: list[str], cwd: Path, label: str) -> None:
    """Run `remotion render`, streaming its "Rendered N/M" / "Encoded N/M" lines into a progress bar."""
    from collections import deque

    from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn, TimeRemainingColumn

    tail: deque[str] = deque(maxlen=60)  # kept for the error message
    proc = subprocess.Popen(
        cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    )
    columns = (
        TextColumn("[bold]{task.description}"), BarColumn(), MofNCompleteColumn(),
        TextColumn("frames"), TimeElapsedColumn(), TimeRemainingColumn(),
    )
    with Progress(*columns) as progress:
        tasks: dict[str, int] = {}
        buf = ""
        assert proc.stdout is not None
        while True:
            ch = proc.stdout.read(1)
            if not ch:
                break
            if ch not in "\r\n":
                buf += ch
                continue
            line, buf = buf.strip(), ""
            if not line:
                continue
            tail.append(line)
            m = _PROGRESS_RE.search(line)
            if m:
                phase, done, total = m.group(1).capitalize(), int(m.group(2)), int(m.group(3))
                if phase not in tasks:
                    tasks[phase] = progress.add_task(f"{label}: {phase.lower()}", total=total)
                progress.update(tasks[phase], completed=done, total=total)
    if proc.wait() != 0:
        raise RuntimeError(
            f"Remotion command failed ({proc.returncode}): {' '.join(cmd)}\n" + "\n".join(tail)
        )


class OutputFileLockedError(RuntimeError):
    """The output video is held open by another program (typically a video player)."""


def ensure_output_replaceable(path: Path) -> None:
    """Fail fast if `path` can't be replaced, before spending minutes on a render.

    Remotion writes to a temp file and renames it over the output at the very end.
    On Windows a player that has the old video open blocks that rename (EPERM), so
    the whole render is lost at the last step. Renaming the file away and back is
    the same operation, done up front.
    """
    path = Path(path)
    if not path.exists():
        return
    probe = path.with_name(path.name + ".lockcheck")
    try:
        os.replace(path, probe)
    except PermissionError as exc:
        raise OutputFileLockedError(
            f"{path} is open in another program (probably a video player). "
            "Close it there (in MPC-BE, quit the app; closing the tab isn't enough) and re-run."
        ) from exc
    os.replace(probe, path)


def stage_custom_scenes(custom_dir: Path | None, renderer_dir: Path) -> list[str]:
    """Copy episode-local custom/*.tsx components into renderer/src/custom_staged/ and regenerate registry.ts."""
    staged_dir = Path(renderer_dir) / "src" / "custom_staged"
    staged_dir.mkdir(parents=True, exist_ok=True)

    # Clear previous episode's staged TSX files so episodes never cross-contaminate
    for old in staged_dir.glob("*.tsx"):
        old.unlink()

    names: list[str] = []
    if custom_dir and Path(custom_dir).exists():
        for src in sorted(Path(custom_dir).glob("*.tsx")):
            shutil.copy2(src, staged_dir / src.name)
            names.append(src.stem)

    lines = [
        'import React from "react";',
        'import { CustomSceneProps } from "../types";',
    ]
    for name in names:
        lines.append(f'import {{ {name} }} from "./{name}";')
    lines.append("")
    lines.append("export const CUSTOM_SCENES: Record<string, React.FC<CustomSceneProps>> = {")
    for name in names:
        lines.append(f"  {name},")
    lines.append("};")
    lines.append("")

    (staged_dir / "registry.ts").write_text("\n".join(lines), encoding="utf-8")
    return names


def stage_episode_assets(
    slug: str,
    assets_dir: Path | None,
    renderer_public_dir: Path,
    beats: list[Beat] | None = None,
) -> dict[str, dict[str, str]]:
    """Scan episodes/<slug>/assets/ for beat-matched images/videos, stage into renderer/public/episode_assets/<slug>/."""
    target_dir = Path(renderer_public_dir) / "episode_assets" / slug
    target_dir.mkdir(parents=True, exist_ok=True)
    for old in target_dir.iterdir():
        if old.is_file():
            old.unlink()

    manifest: dict[str, dict[str, str]] = {}
    if not assets_dir or not Path(assets_dir).exists():
        return manifest

    files_by_stem: dict[str, Path] = {}
    for src in sorted(Path(assets_dir).iterdir()):
        if not src.is_file():
            continue
        ext = src.suffix.lower()
        if ext not in SUPPORTED_ASSET_EXTS:
            continue
        shutil.copy2(src, target_dir / src.name)
        stem_low = src.stem.lower()
        # Prefer video over image if both exist for the same beat id, else first match
        if stem_low not in files_by_stem or ext in SUPPORTED_VIDEO_EXTS:
            files_by_stem[stem_low] = src

    if beats:
        for b in beats:
            matched = files_by_stem.get(b.id.lower())
            if matched is None and b.data_payload.get("asset_file"):
                explicit = Path(assets_dir) / Path(str(b.data_payload["asset_file"])).name
                if explicit.exists() and explicit.is_file():
                    if not (target_dir / explicit.name).exists():
                        shutil.copy2(explicit, target_dir / explicit.name)
                    matched = explicit
            if matched is not None:
                kind = "video" if matched.suffix.lower() in SUPPORTED_VIDEO_EXTS else "image"
                manifest[b.id] = {
                    "rel_path": f"episode_assets/{slug}/{matched.name}",
                    "media_kind": kind,
                    "filename": matched.name,
                }
    else:
        for stem_low, src in files_by_stem.items():
            kind = "video" if src.suffix.lower() in SUPPORTED_VIDEO_EXTS else "image"
            manifest[stem_low] = {
                "rel_path": f"episode_assets/{slug}/{src.name}",
                "media_kind": kind,
                "filename": src.name,
            }
    return manifest


def stage_music_bed(
    settings: EngineSettings,
    storyboard: Storyboard,
    public_run_dir: Path,
) -> str:
    """Resolve channel music bed (.mp3/.wav) or generate warm ambient editorial WAV and stage for Remotion."""
    slug = storyboard.channel_profile.slug
    music_dir = settings.root_dir / "channels" / slug / "music"
    music_dir.mkdir(parents=True, exist_ok=True)

    chosen: Path | None = None
    configured = (storyboard.channel_profile.audio.music_track_path or "").strip()
    if configured:
        cand = Path(configured)
        if not cand.is_absolute():
            cand = settings.root_dir / cand
        if cand.exists() and cand.is_file():
            chosen = cand

    if chosen is None:
        # Look for any user-dropped .mp3 or .wav in channels/<slug>/music/ (preferring non-default files)
        for ext in (".mp3", ".wav"):
            for f in sorted(music_dir.glob(f"*{ext}")):
                if f.name not in {"default_editorial_bed.wav", "default_editorial_bed_v2.wav"}:
                    chosen = f
                    break
            if chosen is not None:
                break

    if chosen is None:
        chosen = ensure_ambient_music_bed(music_dir / "default_editorial_bed_v2.wav")

    staged_bed = public_run_dir / f"music_bed{chosen.suffix.lower()}"
    shutil.copy2(chosen, staged_bed)
    return f"runs/{storyboard.run_id}/{staged_bed.name}"


def _pick_beat_preview_frames(storyboard: Storyboard) -> list[tuple[str, int]]:
    """Select frame 0 + the peak cue frame of EVERY beat for fast pre-render visual QA."""
    picks: list[tuple[str, int]] = [("frame_0000_opening", 0)]
    # Stay ahead of the 24-frame (0.8s) end settle fade when picking the final beat's preview frame
    max_frame = max(1, storyboard.total_frames - 28)
    for beat in storyboard.beats:
        if beat.cues:
            last_cue = beat.cues[-1]
            target = min(
                beat.start_frame + beat.duration_frames - 10,
                (last_cue.resolved_frame or beat.start_frame) + 22,
            )
        else:
            target = beat.start_frame + int(beat.duration_frames * 0.7)
        target = max(beat.start_frame + 12, min(max_frame, target))
        picks.append((f"{beat.id}_f{target:04d}", target))
    return picks


def _prepare_staged_props(
    settings: EngineSettings,
    storyboard: Storyboard,
    full_narration_path: Path,
    props_out_path: Path,
    cues_out_path: Path,
    custom_dir: Path | None = None,
    assets_dir: Path | None = None,
) -> tuple[Storyboard, Path]:
    public_run_dir = settings.renderer_public_dir / "runs" / storyboard.run_id
    public_run_dir.mkdir(parents=True, exist_ok=True)

    staged_audio = public_run_dir / "narration.mp3"
    shutil.copy2(full_narration_path, staged_audio)
    rel_audio = f"runs/{storyboard.run_id}/narration.mp3"

    rel_music_bed = stage_music_bed(settings, storyboard, public_run_dir)
    stage_custom_scenes(custom_dir, settings.renderer_dir)
    asset_manifest = stage_episode_assets(
        slug=storyboard.run_id,
        assets_dir=assets_dir,
        renderer_public_dir=settings.renderer_public_dir,
        beats=storyboard.beats,
    )

    updated_beats: list[Beat] = []
    for b in storyboard.beats:
        p = dict(b.data_payload)
        if b.id in asset_manifest:
            p["asset_file"] = asset_manifest[b.id]["rel_path"]
            p["asset_kind"] = asset_manifest[b.id]["media_kind"]
        elif b.shot_type in {ShotType.EDITORIAL_CLIPPING, ShotType.MEDIA_OR_3D_HERO}:
            p.pop("asset_file", None)
            p["expected_asset_path"] = (
                f"assets/{b.id}.png"
                if b.shot_type == ShotType.EDITORIAL_CLIPPING
                else f"assets/{b.id}.png or .mp4"
            )
        updated_beats.append(b.model_copy(update={"data_payload": p}))

    updated_audio_cfg = storyboard.channel_profile.audio.model_copy(
        update={"music_track_path": rel_music_bed}
    )
    updated_channel = storyboard.channel_profile.model_copy(
        update={"audio": updated_audio_cfg}
    )

    staged_sb = storyboard.model_copy(
        update={
            "audio_file": rel_audio,
            "channel_profile": updated_channel,
            "beats": updated_beats,
        }
    )
    props_out_path.parent.mkdir(parents=True, exist_ok=True)
    props_out_path.write_text(staged_sb.model_dump_json(indent=2), encoding="utf-8")
    export_cues_json(staged_sb, cues_out_path)
    return staged_sb, props_out_path


def render_previews(
    settings: EngineSettings,
    storyboard: Storyboard,
    full_narration_path: Path,
    previews_dir: Path,
    props_out_path: Path,
    cues_out_path: Path,
    custom_dir: Path | None = None,
    assets_dir: Path | None = None,
) -> dict[str, Path]:
    """Fast pre-render QA gate: render peak-cue PNG of EVERY beat + thumbnail.png."""
    previews_dir = Path(previews_dir)
    previews_dir.mkdir(parents=True, exist_ok=True)
    for old_png in previews_dir.glob("*.png"):
        if old_png.is_file():
            old_png.unlink()

    staged_sb, props_path = _prepare_staged_props(
        settings=settings,
        storyboard=storyboard,
        full_narration_path=full_narration_path,
        props_out_path=props_out_path,
        cues_out_path=cues_out_path,
        custom_dir=custom_dir,
        assets_dir=assets_dir,
    )

    npx = _resolve_npx()
    outputs: dict[str, Path] = {}

    thumb_path = previews_dir / "thumbnail.png"
    _run_remotion(
        [
            npx,
            "remotion",
            "still",
            "src/index.ts",
            "Thumbnail",
            str(thumb_path),
            f"--props={props_path}",
            "--overwrite",
        ],
        cwd=settings.renderer_dir,
    )
    outputs["thumbnail"] = thumb_path

    for label, frame_num in _pick_beat_preview_frames(staged_sb):
        kf_path = previews_dir / f"{label}.png"
        _run_remotion(
            [
                npx,
                "remotion",
                "still",
                "src/index.ts",
                "MainVideo",
                str(kf_path),
                f"--frame={frame_num}",
                f"--props={props_path}",
                "--overwrite",
            ],
            cwd=settings.renderer_dir,
        )
        outputs[f"preview_{label}"] = kf_path

    return outputs


def render_final_video(
    settings: EngineSettings,
    storyboard: Storyboard,
    full_narration_path: Path,
    final_mp4_path: Path,
    props_out_path: Path,
    cues_out_path: Path,
    custom_dir: Path | None = None,
    assets_dir: Path | None = None,
) -> Path:
    """Render final 1920x1080 H.264 MP4 (only after previews & hard lint pass)."""
    final_mp4_path = Path(final_mp4_path)
    final_mp4_path.parent.mkdir(parents=True, exist_ok=True)
    ensure_output_replaceable(final_mp4_path)

    _, props_path = _prepare_staged_props(
        settings=settings,
        storyboard=storyboard,
        full_narration_path=full_narration_path,
        props_out_path=props_out_path,
        cues_out_path=cues_out_path,
        custom_dir=custom_dir,
        assets_dir=assets_dir,
    )

    npx = _resolve_npx()
    _run_remotion_with_progress(
        [
            npx,
            "remotion",
            "render",
            "src/index.ts",
            "MainVideo",
            str(final_mp4_path),
            f"--props={props_path}",
            "--overwrite",
        ],
        cwd=settings.renderer_dir,
        label="Render",
    )
    return final_mp4_path


def render_all_formats(
    settings: EngineSettings,
    storyboard: Storyboard,
    full_narration_path: Path,
    run_output_dir: Path,
    render_keyframes: bool = True,
) -> dict[str, Path]:
    """Convenience wrapper for demo runs (renders previews + final 16:9 MP4)."""
    run_output_dir = Path(run_output_dir)
    props_path = run_output_dir / "main_props.json"
    cues_path = run_output_dir / "cues.json"

    outputs: dict[str, Path] = {}
    if render_keyframes:
        outputs.update(
            render_previews(
                settings=settings,
                storyboard=storyboard,
                full_narration_path=full_narration_path,
                previews_dir=run_output_dir / "previews",
                props_out_path=props_path,
                cues_out_path=cues_path,
            )
        )
    mp4 = render_final_video(
        settings=settings,
        storyboard=storyboard,
        full_narration_path=full_narration_path,
        final_mp4_path=run_output_dir / "video_16x9.mp4",
        props_out_path=props_path,
        cues_out_path=cues_path,
    )
    outputs["video_16x9"] = mp4
    outputs["cues_json"] = cues_path
    outputs["main_props"] = props_path
    return outputs
