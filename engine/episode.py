"""Resumable Staged Episode Architecture (episodes/<slug>/) with Content-First Milestone 3A stages."""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from rich.console import Console

from engine.audio import (
    build_audio_and_timeline,
    ensure_sfx_library,
    export_cues_json,
    get_audio_provider,
)
from engine.config import EngineSettings
from engine.llm import DemoProvider, get_llm_provider
from engine.models import Beat, ChapterOutline, CueSpec, FactGraph, SfxCue, ShotType, Storyboard, ThumbnailConcept, VisualComponentType
from engine.narrative import (
    EditorialGateError,
    HardLintError,
    TaskSheetSummary,
    assemble_script_prompt,
    audit_and_repair_storyboard,
    bind_storyboard_data_payloads,
    compile_storyboard,
    generate_outline_and_thumbnails,
    lint_storyboard_hard,
    validate_data_bindings,
    parse_script_md_strict,
    write_asset_briefs_md,
    write_auto_script_md,
    write_critic_report_md,
    write_manual_script_stub,
    write_multi_chapter_script_md,
    write_script_md,
    write_task_sheet_md,
)
from engine.narrative.data_inventory import assign_demo_data_refs
from engine.packaging.render_bridge import (
    ensure_output_replaceable,
    render_final_video,
    render_previews,
)
from engine.research import research_and_verify
from engine.qa.post_render import runtime_floor_line
from engine.router import load_channels

console = Console()

STAGES: tuple[str, ...] = (
    "dossier",
    "script",
    "validate-script",
    "storyboard",
    "audio",
    "previews",
    "render",
)


def open_in_default_editor(file_path: Path, no_open: bool = False) -> bool:
    """Safely open a file in the OS default editor unless suppressed or non-interactive."""
    if no_open or not sys.stdin.isatty() or os.getenv("PYTEST_CURRENT_TEST"):
        return False
    try:
        system = platform.system().lower()
        if system == "windows":
            os.startfile(str(file_path))  # type: ignore[attr-defined]
        elif system == "darwin":
            subprocess.Popen(["open", str(file_path)])
        else:
            subprocess.Popen(["xdg-open", str(file_path)])
        return True
    except Exception:
        return False


def init_episode(
    settings: EngineSettings,
    slug: str,
    topic: str,
    channel_slug: str = "macro_signal",
) -> Path:
    """Scaffold a new inspectable, resumable episodes/<slug>/ workspace."""
    ep_dir = settings.root_dir / "episodes" / slug
    ep_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("assets", "custom", "audio", "previews", "final"):
        (ep_dir / sub).mkdir(parents=True, exist_ok=True)

    meta_path = ep_dir / "episode.json"
    meta = {
        "slug": slug,
        "topic": topic,
        "channel_slug": channel_slug,
        "writer_model_used": "",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "stages_completed": [],
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    note_path = ep_dir / "02_producer_note.md"
    if not note_path.exists():
        note_path.write_text(
            "<!-- Optional: add your editorial angle, extra facts, or custom scene instructions here. -->\n",
            encoding="utf-8",
        )
    return ep_dir


def _load_meta(ep_dir: Path) -> dict[str, Any]:
    meta_path = ep_dir / "episode.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"Missing episode.json in {ep_dir}. Run 'init' first.")
    return json.loads(meta_path.read_text(encoding="utf-8"))


def _update_meta(ep_dir: Path, **updates: Any) -> None:
    meta = _load_meta(ep_dir)
    meta.update(updates)
    meta["updated_at"] = datetime.now(timezone.utc).isoformat()
    (ep_dir / "episode.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def _mark_stage_done(ep_dir: Path, stage: str) -> None:
    meta = _load_meta(ep_dir)
    done = list(meta.get("stages_completed", []))
    if stage not in done:
        done.append(stage)
    _update_meta(ep_dir, stages_completed=done)


def _read_producer_note(ep_dir: Path) -> str:
    note_path = ep_dir / "02_producer_note.md"
    if not note_path.exists():
        return ""
    raw = note_path.read_text(encoding="utf-8")
    cleaned = "\n".join(
        ln for ln in raw.splitlines() if not ln.strip().startswith("<!--")
    ).strip()
    return cleaned


def run_episode_stages(
    settings: EngineSettings,
    episode_dir: Path,
    start_stage: str,
    end_stage: str,
    force_demo_llm: bool = False,
    script_mode: Literal["ask", "auto", "manual"] | None = None,
    no_open: bool = False,
    target_minutes: int = 7,
    chapter: int | None = None,
    ignore_critic: bool = False,
) -> dict[str, Any]:
    """Execute one or more contiguous stages in episodes/<slug>/ cleanly from disk artifacts."""
    ep_dir = Path(episode_dir)
    if not ep_dir.is_absolute():
        ep_dir = (settings.root_dir / ep_dir).resolve()

    if start_stage not in STAGES or end_stage not in STAGES:
        raise ValueError(f"Stages must be in {STAGES}; got start={start_stage}, end={end_stage}")
    i_start = STAGES.index(start_stage)
    i_end = STAGES.index(end_stage)
    if i_end < i_start:
        raise ValueError(f"end_stage '{end_stage}' precedes start_stage '{start_stage}'.")

    meta = _load_meta(ep_dir)
    slug = meta["slug"]
    topic = meta["topic"]
    channel_slug = meta["channel_slug"]

    channels = {c.slug: c for c in load_channels(settings.channels_dir)}
    if channel_slug not in channels:
        raise ValueError(f"Unknown channel '{channel_slug}'. Available: {list(channels)}")
    channel = channels[channel_slug]

    fast_llm = DemoProvider() if force_demo_llm else get_llm_provider(settings, role="fast")
    writer_llm = DemoProvider() if force_demo_llm else get_llm_provider(settings, role="writer")
    critic_llm = DemoProvider() if force_demo_llm else get_llm_provider(settings, role="critic")
    dossier_path = ep_dir / "01_dossier.json"
    prompt_path = ep_dir / "02_script_prompt.md"
    outline_path = ep_dir / "03_outline.json"
    script_path = ep_dir / "03_script.md"
    critic_report_path = ep_dir / "03_critic_report.md"
    storyboard_path = ep_dir / "04_storyboard.json"
    briefs_path = ep_dir / "04_asset_briefs.md"
    cues_path = ep_dir / "05_cues.json"
    narration_mp3 = ep_dir / "audio" / "narration.mp3"
    props_path = ep_dir / "main_props.json"
    custom_dir = ep_dir / "custom"
    assets_dir = ep_dir / "assets"

    resolved_mode: Literal["ask", "auto", "manual"] = (
        script_mode
        if script_mode is not None
        else ("ask" if sys.stdin.isatty() else "auto")
    )

    result_artifacts: dict[str, Any] = {"episode_dir": ep_dir}

    # Check up front so a locked video fails now, not after the audio/preview stages.
    if "render" in STAGES[i_start : i_end + 1]:
        ensure_output_replaceable(ep_dir / "final" / "video_16x9.mp4")

    for stage in STAGES[i_start : i_end + 1]:
        console.print(f"[bold cyan]>>> Stage: {stage}[/bold cyan] ({slug})")

        if stage == "dossier":
            facts = research_and_verify(
                topic=topic,
                channel_slug=channel_slug,
                llm=fast_llm,
                sources_dir=ep_dir / "_sources",
            )
            dossier_path.write_text(facts.model_dump_json(indent=2), encoding="utf-8")
            result_artifacts["dossier"] = dossier_path
            console.print(
                f"    Saved [green]{dossier_path.name}[/green] "
                f"(mode={facts.research_mode}, series={len(facts.series)}, "
                f"cited_sources={len(facts.cited_sources)}, mechanisms={len(facts.mechanisms)}, "
                f"rejected={len(facts.rejected_ungrounded_claims)})"
            )

        elif stage == "script":
            facts = FactGraph.model_validate_json(dossier_path.read_text(encoding="utf-8"))
            producer_note = _read_producer_note(ep_dir)

            # Determine auto vs manual mode
            chosen_mode = resolved_mode
            if chosen_mode == "ask":
                if sys.stdin.isatty():
                    console.print(
                        f"\n[bold]Script Stage Mode:[/bold]\n"
                        f"  [1] Auto-write script via API ([cyan]{settings.llm_writer_model}[/cyan])\n"
                        f"  [2] Export prompt package for manual/external-agent writing & pause"
                    )
                    choice = input("Choose [1/2] (default 1): ").strip()
                    chosen_mode = "manual" if choice == "2" else "auto"
                else:
                    chosen_mode = "auto"

            # In manual mode: export prompt package + stub, open editor, and exit cleanly without calling writer API!
            if chosen_mode == "manual":
                prompt_text = assemble_script_prompt(
                    facts=facts,
                    channel=channel,
                    producer_note=producer_note,
                    target_minutes=target_minutes,
                    chapter=chapter,
                )
                prompt_path.write_text(prompt_text, encoding="utf-8")
                ep_rel = f"episodes/{slug}"
                write_manual_script_stub(script_path, prompt_path, ep_rel)
                resume_cmd = f"uv run python -m engine.cli run {ep_rel} --from validate-script"

                console.print(f"    Saved prompt package: [green]{prompt_path}[/green]")
                console.print(f"    Script destination:   [green]{script_path}[/green]")
                console.print(
                    f"    [bold yellow]Paused for manual/external-agent writing.[/bold yellow]\n"
                    f"    Resume when ready:\n    [bold cyan]{resume_cmd}[/bold cyan]"
                )
                open_in_default_editor(script_path, no_open=no_open)
                result_artifacts["script_prompt"] = prompt_path
                result_artifacts["script"] = script_path
                result_artifacts["paused_for_manual"] = True
                _mark_stage_done(ep_dir, stage)
                return result_artifacts

            # Auto mode: generate full multi-chapter outline + thumbnail concepts + Chapter script via writer_llm
            ep_title, chapters, thumb_concepts = generate_outline_and_thumbnails(
                facts=facts,
                channel=channel,
                writer_llm=writer_llm,
                target_minutes=target_minutes,
                producer_note=producer_note,
            )
            outline_payload = {
                "episode_title": ep_title,
                "writer_model_used": writer_llm.last_model_used,
                "chapters": [c.model_dump(mode="json") for c in chapters],
                "thumbnail_concepts": [t.model_dump(mode="json") for t in thumb_concepts],
            }
            outline_path.write_text(json.dumps(outline_payload, indent=2), encoding="utf-8")

            if storyboard_path.exists():
                storyboard_path.unlink()

            if writer_llm.name == "demo":
                if chapter is None:
                    prompt_text = assemble_script_prompt(
                        facts=facts,
                        channel=channel,
                        producer_note=producer_note,
                        target_minutes=target_minutes,
                        chapter=None,
                        chapter_outline=chapters,
                    )
                    prompt_path.write_text(prompt_text, encoding="utf-8")
                    base_demo = compile_storyboard(slug, facts, channel, writer_llm)
                    demo_beats: list[Beat] = []
                    primary_src = facts.series[0].source_name if facts.series else "U.S. Bureau of Labor Statistics (BLS)"
                    primary_url = facts.series[0].source_url if facts.series else ""
                    primary_ds = facts.series[0].dataset_or_date if facts.series else ""
                    shot_cycle = [ShotType.MEDIA_OR_3D_HERO, ShotType.DATA_CHART, ShotType.STAT_CALLOUT, ShotType.EDITORIAL_CLIPPING]
                    comp_cycle = [
                        VisualComponentType.MEDIA_OR_3D_HERO,
                        VisualComponentType.MULTI_SERIES_CHART,
                        VisualComponentType.STAT_CALLOUT,
                        VisualComponentType.EDITORIAL_CLIPPING,
                    ]
                    for ch_idx, ch in enumerate(chapters):
                        b_num = ch_idx + 1
                        st = shot_cycle[ch_idx % len(shot_cycle)]
                        vc = comp_cycle[ch_idx % len(comp_cycle)]
                        act_val = "hook" if ch_idx == 0 else ("payoff" if ch_idx == len(chapters) - 1 else "act2")
                        demo_beats.append(
                            Beat(
                                id=f"b{b_num:02d}_ch{ch.chapter_num}",
                                act=act_val,  # type: ignore[arg-type]
                                chapter_label=f"Chapter {ch.chapter_num} — {ch.title}",
                                shot_type=st,
                                narration=f"{ch.key_question} Here's what the verified numbers show.",
                                visual_component=vc,
                                headline=ch.title,
                                source_name=primary_src,
                                source_url=primary_url,
                                dataset_or_date=primary_ds,
                                visual_direction=f"Warm paper #F4F1EA print editorial visual for {ch.title} with #1A1918 ink.",
                                target_seconds=float(ch.target_seconds),
                                cues=[CueSpec(id=f"b{b_num:02d}_c1", stage=1, trigger_phrase="verified numbers", action="reveal", sfx_cue=SfxCue.TICK)],
                            )
                        )
                    demo_sb = base_demo.model_copy(
                        update={
                            "title": ep_title,
                            "chapter_outline": chapters,
                            "thumbnail_concepts": thumb_concepts,
                            "beats": assign_demo_data_refs(demo_beats, facts),
                        }
                    )
                    write_script_md(demo_sb, script_path)
                    used_model = "demo"
                else:
                    prompt_text = assemble_script_prompt(
                        facts=facts,
                        channel=channel,
                        producer_note=producer_note,
                        target_minutes=target_minutes,
                        chapter=chapter,
                        chapter_outline=chapters,
                    )
                    prompt_path.write_text(prompt_text, encoding="utf-8")
                    demo_sb = compile_storyboard(slug, facts, channel, writer_llm)
                    demo_sb = demo_sb.model_copy(update={"beats": assign_demo_data_refs(demo_sb.beats, facts)})
                    write_script_md(demo_sb, script_path)
                    used_model = "demo"
            else:
                if chapter is None:
                    used_model, _ = write_multi_chapter_script_md(
                        facts=facts,
                        channel=channel,
                        writer_llm=writer_llm,
                        chapters=chapters,
                        episode_title=ep_title,
                        out_script_path=script_path,
                        out_prompt_path=prompt_path,
                        producer_note=producer_note,
                        target_minutes=target_minutes,
                    )
                else:
                    prompt_text = assemble_script_prompt(
                        facts=facts,
                        channel=channel,
                        producer_note=producer_note,
                        target_minutes=target_minutes,
                        chapter=chapter,
                        chapter_outline=chapters,
                    )
                    prompt_path.write_text(prompt_text, encoding="utf-8")
                    used_model = write_auto_script_md(
                        facts=facts,
                        channel=channel,
                        writer_llm=writer_llm,
                        out_script_path=script_path,
                        prompt_text=prompt_text,
                    )

            _update_meta(ep_dir, writer_model_used=used_model)
            result_artifacts["script_prompt"] = prompt_path
            result_artifacts["script"] = script_path
            result_artifacts["writer_model_used"] = used_model
            beat_cnt = script_path.read_text(encoding="utf-8").count("## Beat:")
            console.print(
                f"    Wrote [green]{script_path.name}[/green] via [bold cyan]{used_model}[/bold cyan] "
                f"(outline={len(chapters)} chapters, beats={beat_cnt}, thumbnail_concepts={len(thumb_concepts)})"
            )

        elif stage == "validate-script":
            facts = FactGraph.model_validate_json(dossier_path.read_text(encoding="utf-8"))
            existing_sb = (
                Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
                if storyboard_path.exists()
                else None
            )
            sb, parse_errors = parse_script_md_strict(
                script_path=script_path,
                facts=facts,
                channel=channel,
                run_id=slug,
                existing=existing_sb,
            )
            if parse_errors:
                raise HardLintError(parse_errors)
            # Cheap deterministic data check before any paid critic call
            data_errors = validate_data_bindings(sb, facts)
            if data_errors:
                raise HardLintError(data_errors)

            # Restore outline, thumbnail concepts, and writer_model_used if saved in 03_outline.json
            if outline_path.exists():
                ol = json.loads(outline_path.read_text(encoding="utf-8"))
                sb = sb.model_copy(
                    update={
                        "writer_model_used": _load_meta(ep_dir).get("writer_model_used")
                        or ol.get("writer_model_used", ""),
                        "chapter_outline": [
                            ChapterOutline.model_validate(c) for c in ol.get("chapters", [])
                        ],
                        "thumbnail_concepts": [
                            ThumbnailConcept.model_validate(t)
                            for t in ol.get("thumbnail_concepts", [])
                        ],
                    }
                )

            # Audit + pre-flight PASS/FAIL + adversarial LLM editorial critic
            reviewed_sb = audit_and_repair_storyboard(
                sb,
                facts=facts,
                llm=fast_llm,
                critic_llm=critic_llm,
                hard_fail=True,
            )
            lint_storyboard_hard(reviewed_sb, facts=facts, fail_fast=True, check_provenance=True, check_data=True)
            storyboard_path.write_text(reviewed_sb.model_dump_json(indent=2), encoding="utf-8")
            result_artifacts["validated_storyboard"] = storyboard_path

            cr = reviewed_sb.critic_report
            assert cr is not None
            write_critic_report_md(cr, critic_report_path, title=reviewed_sb.title)
            result_artifacts["critic_report"] = critic_report_path

            console.print(
                f"    Pre-flight: [green]{cr.preflight_status}[/green] | [green]{len(reviewed_sb.beats)} beats[/green] | "
                f"stdev={cr.sentence_length_stdev} | 0 provenance/spoken lint errors"
            )
            verdict_color = "green" if cr.verdict == "SHIP" else ("dim" if cr.verdict == "SKIPPED" else "bold red")
            model_tag = f" ({cr.critic_model_used})" if cr.critic_model_used else ""
            console.print(
                f"    Editorial Critic{model_tag}: [{verdict_color}]VERDICT: {cr.verdict}[/{verdict_color}]"
            )
            if cr.verdict != "SKIPPED":
                for dim in cr.scorecard:
                    st_col = "green" if dim.status == "PASS" else "red"
                    console.print(f"      - {dim.dimension}: [{st_col}]{dim.status}[/{st_col}] — {dim.justification}")
                for item in cr.execution_queue:
                    sev_col = "bold red" if item.severity == "BLOCKER" else "yellow"
                    console.print(f"      [{sev_col}][{item.severity}][/{sev_col}] {item.beat_id} | {item.problem} -> {item.exact_fix}")

            if cr.verdict in {"REVISE", "SCRAP"} and end_stage != "validate-script" and not ignore_critic:
                _mark_stage_done(ep_dir, stage)
                ep_rel = f"episodes/{slug}"
                console.print(
                    f"    [bold yellow]Halted by Editorial Critic Gate.[/bold yellow] Review [cyan]{critic_report_path}[/cyan]\n"
                    f"    Edit {ep_rel}/03_script.md and run: [bold cyan]uv run python -m engine run {ep_rel} --from validate-script --no-open[/bold cyan]\n"
                    f"    Or override gate with:          [bold cyan]uv run python -m engine run {ep_rel} --from validate-script --ignore-critic --no-open[/bold cyan]"
                )
                raise EditorialGateError(cr, critic_report_path)

        elif stage == "storyboard":
            facts = FactGraph.model_validate_json(dossier_path.read_text(encoding="utf-8"))
            if not storyboard_path.exists():
                raise FileNotFoundError(
                    f"Missing {storyboard_path}. Run --stage validate-script first."
                )
            sb = Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
            sb = bind_storyboard_data_payloads(sb, facts)
            lint_storyboard_hard(
                sb, facts=facts, fail_fast=True, check_provenance=True, check_data=True, data_bound=True
            )
            storyboard_path.write_text(sb.model_dump_json(indent=2), encoding="utf-8")
            write_asset_briefs_md(sb, facts, briefs_path)
            write_task_sheet_md(sb, ep_dir)
            result_artifacts["storyboard"] = storyboard_path
            result_artifacts["asset_briefs"] = briefs_path
            result_artifacts["task_sheet"] = ep_dir / "YOUR_TASKS.md"
            console.print(
                f"    Saved [green]{storyboard_path.name}[/green], [green]{briefs_path.name}[/green] & [green]YOUR_TASKS.md[/green] "
                f"({len(sb.beats)} beats)"
            )
            console.print(
                f"    [bold]Next:[/bold] open [cyan]episodes/{slug}/YOUR_TASKS.md[/cyan] "
                f"(or run: [cyan]uv run python -m engine status episodes/{slug}[/cyan])"
            )

        elif stage == "audio":
            facts = FactGraph.model_validate_json(dossier_path.read_text(encoding="utf-8"))
            sb = Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
            # Voice, bookend, and display-brand settings always follow the live channel YAML,
            # not the snapshot frozen when the storyboard was compiled.
            sb = sb.model_copy(
                update={
                    "channel_profile": sb.channel_profile.model_copy(
                        update={
                            "name": channel.name,
                            "monogram": channel.monogram,
                            "tagline": channel.tagline,
                            "theme": channel.theme,
                            "audio": channel.audio,
                            "bookends": channel.bookends,
                        }
                    )
                }
            )
            lint_storyboard_hard(sb, facts=facts, fail_fast=True, check_provenance=True)
            ensure_sfx_library(settings.renderer_public_dir / "sfx")
            cued_sb, mp3_path, cue_warnings = build_audio_and_timeline(
                storyboard=sb,
                # Built here, not up front: only this stage needs TTS credentials.
                provider=get_audio_provider(settings),
                work_dir=ep_dir / "audio",
                strict_cues=False,
            )
            storyboard_path.write_text(cued_sb.model_dump_json(indent=2), encoding="utf-8")
            export_cues_json(cued_sb, cues_path)
            total_c = sum(len(b.cues) for b in cued_sb.beats)
            matched_c = sum(1 for b in cued_sb.beats for c in b.cues if c.match_status == "matched")
            console.print(
                f"    Audio & Cues locked: [cyan]{cued_sb.total_frames}[/cyan] frames "
                f"({cued_sb.total_frames / cued_sb.fps:.1f}s) | Cues: [green]{matched_c}/{total_c}[/green]"
            )
            for w in cue_warnings:
                console.print(f"    [bold yellow]WARNING:[/bold yellow] {w}")
            console.print(f"    {runtime_floor_line(cued_sb)}")
            result_artifacts["audio"] = mp3_path
            result_artifacts["cues"] = cues_path

        elif stage == "previews":
            facts = FactGraph.model_validate_json(dossier_path.read_text(encoding="utf-8"))
            sb = Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
            # Sync live brand metadata (name, monogram, tagline, theme, outro_line) without changing timing
            sb = sb.model_copy(
                update={
                    "channel_profile": sb.channel_profile.model_copy(
                        update={
                            "name": channel.name,
                            "monogram": channel.monogram,
                            "tagline": channel.tagline,
                            "theme": channel.theme,
                            "bookends": sb.channel_profile.bookends.model_copy(
                                update={"outro_line": channel.bookends.outro_line}
                            ),
                        }
                    )
                }
            )
            lint_storyboard_hard(sb, facts=facts, fail_fast=True, check_provenance=True)
            previews = render_previews(
                settings=settings,
                storyboard=sb,
                full_narration_path=narration_mp3,
                previews_dir=ep_dir / "previews",
                props_out_path=props_path,
                cues_out_path=cues_path,
                custom_dir=custom_dir,
                assets_dir=assets_dir,
            )
            write_task_sheet_md(sb, ep_dir)
            result_artifacts["previews"] = previews
            console.print(
                f"    Rendered [green]{len(previews)}[/green] preview PNGs in {ep_dir / 'previews'}"
            )

        elif stage == "render":
            facts = FactGraph.model_validate_json(dossier_path.read_text(encoding="utf-8"))
            sb = Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
            # Sync live brand metadata so renaming `name:` in channels/<slug>.yaml updates OutroCard at $0
            sb = sb.model_copy(
                update={
                    "channel_profile": sb.channel_profile.model_copy(
                        update={
                            "name": channel.name,
                            "monogram": channel.monogram,
                            "tagline": channel.tagline,
                            "theme": channel.theme,
                            "bookends": sb.channel_profile.bookends.model_copy(
                                update={"outro_line": channel.bookends.outro_line}
                            ),
                        }
                    )
                }
            )
            lint_storyboard_hard(sb, facts=facts, fail_fast=True, check_provenance=True)
            final_mp4 = render_final_video(
                settings=settings,
                storyboard=sb,
                full_narration_path=narration_mp3,
                final_mp4_path=ep_dir / "final" / "video_16x9.mp4",
                props_out_path=props_path,
                cues_out_path=cues_path,
                custom_dir=custom_dir,
                assets_dir=assets_dir,
            )
            write_task_sheet_md(sb, ep_dir)
            result_artifacts["final_mp4"] = final_mp4
            console.print(f"    Rendered final MP4: [bold green]{final_mp4}[/bold green]")
            # Post-render QA never blocks the render; it writes 06_qa_report.md for review.
            from engine.qa.runner import run_post_render_qa

            qa_report, qa_path = run_post_render_qa(settings, ep_dir)
            fails = sum(f.severity == "fail" for f in qa_report.findings)
            console.print(
                f"    QA: {'[red]' + str(fails) + ' fail[/red]' if fails else '[green]pass[/green]'}, "
                f"{len(qa_report.findings) - fails} warn -> [cyan]{qa_path.name}[/cyan]"
            )
            result_artifacts["qa_report"] = qa_path

        _mark_stage_done(ep_dir, stage)

    return result_artifacts


def get_episode_status(
    settings: EngineSettings,
    episode_dir: Path,
    open_file: bool = False,
) -> TaskSheetSummary:
    """Refresh YOUR_TASKS.md against current assets/ files and optionally open it."""
    ep_dir = Path(episode_dir)
    if not ep_dir.is_absolute():
        ep_dir = (settings.root_dir / ep_dir).resolve()
    sb_path = ep_dir / "04_storyboard.json"
    if not sb_path.exists():
        raise FileNotFoundError(
            f"Missing {sb_path}. Run Stages 1-4 first (--from dossier --to storyboard)."
        )
    sb = Storyboard.model_validate_json(sb_path.read_text(encoding="utf-8"))
    summary = write_task_sheet_md(sb, ep_dir)
    if open_file:
        open_in_default_editor(summary.out_path, no_open=False)
    return summary
