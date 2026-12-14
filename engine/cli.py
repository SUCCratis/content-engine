"""Rich CLI entrypoint for the Multi-Channel Adaptive Content Engine (Milestone 3A)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from engine.audio import (
    build_audio_and_timeline,
    ensure_sfx_library,
    export_cues_json,
    get_audio_provider,
)
from engine.config import EngineSettings
from engine.db import EngineDB
from engine.episode import STAGES, get_episode_status, init_episode, run_episode_stages
from engine.llm import DemoProvider, get_llm_provider
from engine.models import RawSignal
from engine.narrative import audit_and_repair_storyboard, compile_storyboard, lint_storyboard_hard
from engine.narrative.task_sheet import render_command
from engine.packaging import render_all_formats
from engine.radar import collect_live_signals, get_offline_seed_signals, score_signals
from engine.research import research_and_verify
from engine.router import EmergentIncubator, load_channels, route_opportunity

console = Console()


def _emergent_seed_signals() -> list[RawSignal]:
    items = [
        (
            "emergent_glp1",
            "GLP-1 Drug Spending Projected to Exceed $150B Annually by 2030",
            "Pharma and clinical trial budgets shift aggressively toward metabolic biotech.",
            ["biotech", "pharma", "glp", "clinical", "fda"],
        ),
        (
            "emergent_patent",
            "FDA Biosimilar Patent Cliff Threatens $90B in Pharma Revenue",
            "Biologics exclusivity expiration triggers M&A wave across specialty clinical pipelines.",
            ["biotech", "pharma", "fda", "clinical", "patent"],
        ),
        (
            "emergent_medicare",
            "Medicare Drug Price Negotiation Reshapes Biotech R&D Capital",
            "Clinical trial ROI calculations force pharma giants to reprice oncology and longevity drugs.",
            ["biotech", "pharma", "clinical", "longevity", "fda"],
        ),
        (
            "emergent_longevity",
            "Longevity Biotech Trials See Record Institutional Pharma Inflows",
            "FDA Phase 2 clinical readouts attract multibillion licensing deals from big pharma.",
            ["biotech", "pharma", "longevity", "clinical", "fda"],
        ),
    ]
    return [
        RawSignal(
            signal_id=sid,
            source="emergent_seed",
            title=title,
            summary=summary,
            raw_velocity=4.8,
            outlier_ratio=3.5,
            data_verifiability=0.9,
            saturation_score=0.35,
            tags=tags,
        )
        for sid, title, summary, tags in items
    ]


def cmd_channels(settings: EngineSettings) -> int:
    active = load_channels(settings.channels_dir)
    table = Table(title="Active Channel Characters", show_lines=True)
    table.add_column("Slug", style="bold cyan")
    table.add_column("Name")
    table.add_column("Preset")
    table.add_column("Min RPM", justify="right", style="green")
    table.add_column("Voice")

    for ch in active:
        table.add_row(
            ch.slug,
            ch.name,
            ch.theme.preset,
            f"${ch.routing.min_rpm:.1f}",
            ch.audio.edge_voice,
        )
    console.print(table)
    return 0


def cmd_radar(settings: EngineSettings, live: bool) -> int:
    db = EngineDB(settings.db_path)
    raw = (
        collect_live_signals(youtube_api_key=settings.youtube_api_key)
        if live
        else get_offline_seed_signals()
    )
    scored = score_signals(raw)
    db.upsert_opportunities(scored)

    table = Table(title=f"Top Scored Opportunities ({len(scored)} total)")
    table.add_column("Score", justify="right", style="bold green")
    table.add_column("Est RPM", justify="right", style="yellow")
    table.add_column("Source", style="dim")
    table.add_column("Title")
    for opp in scored[:15]:
        table.add_row(f"{opp.composite_score:.1f}", f"${opp.estimated_rpm:.2f}", opp.source, opp.title[:78])
    console.print(table)
    return 0


def cmd_route(settings: EngineSettings, graduation_threshold: int, seed_emergent: bool) -> int:
    db = EngineDB(settings.db_path)
    llm = get_llm_provider(settings, role="fast")
    channels = load_channels(settings.channels_dir)

    if seed_emergent:
        seed_opps = score_signals(get_offline_seed_signals() + _emergent_seed_signals())
        db.upsert_opportunities(seed_opps)

    opps = db.list_opportunities(limit=30)
    if not opps:
        opps = score_signals(get_offline_seed_signals())
        db.upsert_opportunities(opps)

    incubator = EmergentIncubator(
        db=db,
        proposed_dir=settings.proposed_channels_dir,
        llm=llm,
        graduation_threshold=graduation_threshold,
    )
    for opp in opps:
        dec = route_opportunity(opp, channels, llm)
        if dec.status == "incubated":
            incubator.add(opp)
    clusters = incubator.cluster_and_graduate()
    console.print(f"Routed {len(opps)} opportunities; {len(clusters)} incubator cluster(s).")
    return 0


def _run_demo(settings: EngineSettings, channel_slug: str, no_render: bool) -> int:
    llm = DemoProvider()
    audio_provider = get_audio_provider(settings)
    channels = {c.slug: c for c in load_channels(settings.channels_dir)}
    channel = channels[channel_slug]
    topic = (
        "The $300B AI Data Center Bottleneck: Power vs Compute Economics"
        if "tech" in channel_slug
        else "Why US Housing Became Unaffordable: The Real 2019-2025 Numbers"
    )
    run_id = f"{channel_slug}_demo_{datetime.now(timezone.utc):%Y%m%d_%H%M%S}"
    run_dir = settings.output_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    facts = research_and_verify(topic=topic, channel_slug=channel_slug, llm=llm)
    draft_sb = compile_storyboard(run_id=run_id, facts=facts, channel=channel, llm=llm)
    reviewed_sb = audit_and_repair_storyboard(draft_sb, facts=facts, llm=llm, hard_fail=True)
    lint_storyboard_hard(reviewed_sb, facts=facts, fail_fast=True)

    ensure_sfx_library(settings.renderer_public_dir / "sfx")
    final_sb, full_mp3, _ = build_audio_and_timeline(
        storyboard=reviewed_sb,
        provider=audio_provider,
        work_dir=run_dir / "audio",
    )
    export_cues_json(final_sb, run_dir / "cues.json")
    if no_render:
        return 0
    render_all_formats(settings, final_sb, full_mp3, run_dir, render_keyframes=True)
    console.print(f"[green]Demo rendered to {run_dir}[/green]")
    return 0


def cmd_status(settings: EngineSettings, episode_dir: Path, open_file: bool = False) -> int:
    summary = get_episode_status(settings, episode_dir, open_file=open_file)
    ep_rel = f"episodes/{summary.slug}"
    thumb_state = "ready" if summary.thumbnail_ready else "missing"
    console.print(
        f"[bold]{ep_rel}/[/bold] | Assets: [cyan]{summary.ready_beat_assets}/{summary.total_beat_assets}[/cyan] ready "
        f"| Thumbnail: [cyan]{thumb_state}[/cyan] | Auto: {summary.automated_count} chart/stat beats"
    )
    for item in summary.clippings + summary.heroes:
        mark = "[green][x][/green]" if item.ready else "[yellow][ ][/yellow]"
        fname = item.actual_rel_path or item.expected_rel_path
        console.print(f"  {mark} {fname} — {item.headline} (~{item.duration_sec:.0f}s)")
    tmark = "[green][x][/green]" if summary.thumbnail_ready else "[yellow][ ][/yellow]"
    console.print(f"  {tmark} {summary.thumbnail_rel_path or 'assets/thumbnail.png'} — Thumbnail (1280x720)")
    console.print(f"Checklist: [cyan]{ep_rel}/YOUR_TASKS.md[/cyan]")
    console.print(
        f"Next: [cyan]{render_command(ep_rel)}[/cyan]"
    )
    return 0


def cmd_qa(settings: EngineSettings, episode_dir: Path, review: str | None) -> int:
    from engine.qa.runner import run_post_render_qa

    ep_dir = episode_dir if episode_dir.is_absolute() else (settings.root_dir / episode_dir).resolve()
    report, path = run_post_render_qa(settings, ep_dir, reviewer=review, log=lambda m: console.print(f"  {m}"))
    print_qa_summary(report, path)
    return 1 if report.failed else 0


def cmd_watch(settings: EngineSettings, episode_dir: Path) -> int:
    from engine.qa.viewer_review import run_viewer_review

    ep_dir = episode_dir if episode_dir.is_absolute() else (settings.root_dir / episode_dir).resolve()
    verdict, report = run_viewer_review(settings, ep_dir, log=lambda m: console.print(f"  {m}"))
    color = {"SHIP": "green", "REVISE": "yellow", "SCRAP": "red"}.get(verdict, "white")
    console.print(f"Viewer review: [{color}]{verdict}[/{color}] -> [cyan]{report.relative_to(ep_dir)}[/cyan]")
    return 0


def cmd_package(settings: EngineSettings, episode_dir: Path, out: Path | None = None) -> int:
    from engine.packaging.publish_package import format_timestamp, write_publish_package

    ep_dir = episode_dir if episode_dir.is_absolute() else (settings.root_dir / episode_dir).resolve()
    pkg, path = write_publish_package(ep_dir, out_path=out, channels_dir=settings.channels_dir)
    console.print(
        f"Publish package -> [cyan]{path}[/cyan] "
        f"({pkg.channel_name} · {format_timestamp(pkg.runtime_seconds)}, {len(pkg.chapters)} chapters, "
        f"{len(pkg.sources)} sources, {len(pkg.attributions)} attribution(s), "
        f"{len(pkg.thumbnails)} thumbnail(s))"
    )
    return 0


def cmd_brand(
    settings: EngineSettings,
    channel_slug: str,
    out_dir: Path | None = None,
    colophon: str = "PRIMARY-SOURCE DATA · VERIFIED SERIES",
    tagline: str | None = None,
) -> int:
    from engine.packaging.brand_assets import render_channel_brand_assets

    res = render_channel_brand_assets(
        settings,
        channel_slug=channel_slug,
        out_dir=out_dir,
        colophon=colophon,
        tagline_override=tagline,
    )
    console.print(
        f"Brand kit for [bold]{res.channel_name}[/bold] ([cyan]{res.monogram}[/cyan]):\n"
        f"  Avatar (800x800):  [cyan]{res.avatar_path}[/cyan]\n"
        f"  Banner (2560x1440): [cyan]{res.banner_path}[/cyan]"
    )
    return 0


def cmd_art(settings: EngineSettings, episode_dir: Path, beats: str, apply: bool, size: str, check: str | None) -> int:
    import dataclasses

    from engine.packaging.beat_art import make_beat_art

    if check is not None:
        settings = dataclasses.replace(settings, qa_review=check)
    ep_dir = episode_dir if episode_dir.is_absolute() else (settings.root_dir / episode_dir).resolve()
    results = make_beat_art(settings, ep_dir, beats.split(",") if beats else None, apply=apply, size=size,
                            log=lambda m: console.print(f"  {m}"))
    for r in results:
        console.print(f"  {r.beat_id}: [cyan]{r.path.relative_to(ep_dir) if r.path else '-'}[/cyan]")
        for n in r.notes:
            console.print(f"     [yellow]{n}[/yellow]")
    if not apply:
        console.print("Candidates are in [cyan]assets/_art/[/cyan]; re-run with --apply, or copy one over the beat's file.")
    return 0


def cmd_thumbnail(settings: EngineSettings, episode_dir: Path, count: int, check: str | None) -> int:
    import dataclasses

    from engine.packaging.thumbnail import make_thumbnail_options

    if check is not None:
        settings = dataclasses.replace(settings, qa_review=check)
    ep_dir = episode_dir if episode_dir.is_absolute() else (settings.root_dir / episode_dir).resolve()
    options = make_thumbnail_options(settings, ep_dir, count=count, log=lambda m: console.print(f"  {m}"))
    for o in options:
        where = f"[cyan]{o.path.relative_to(ep_dir)}[/cyan]" if o.path else "[yellow]not made[/yellow]"
        console.print(f"  {o.label}) {where} — \"{o.text}\" ({o.concept})")
        for n in o.notes:
            console.print(f"     [yellow]{n}[/yellow]")
    console.print("Pick one and save it as [cyan]assets/thumbnail.png[/cyan].")
    return 0 if any(o.path for o in options) else 1


def print_qa_summary(report, path: Path) -> None:
    fails = sum(f.severity == "fail" for f in report.findings)
    warns = len(report.findings) - fails
    state = "[bold red]FAIL[/bold red]" if fails else "[bold green]PASS[/bold green]"
    console.print(f"QA {state}: {fails} fail, {warns} warn -> [cyan]{path}[/cyan]")


def _parse_chapter_arg(value: str) -> int | None:
    """Parse --chapter: 'all' -> None, positive integer string -> int."""
    clean = value.strip().lower()
    if clean == "all":
        return None
    if clean.isdigit() and int(clean) >= 1:
        return int(clean)
    raise argparse.ArgumentTypeError(
        f"Invalid --chapter '{value}': expected positive integer (e.g. 1) or 'all'."
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="content-engine",
        description="Multi-Channel Adaptive Content Engine (Milestone 3A)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("channels", help="List active Channel Characters")

    p_radar = sub.add_parser("radar", help="Collect & score trending high-RPM opportunities")
    mode = p_radar.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--offline", action="store_true")

    p_route = sub.add_parser("route", help="Route opportunities & cluster emergent niches")
    p_route.add_argument("--graduation-threshold", type=int, default=4)
    p_route.add_argument("--seed-emergent", action="store_true")

    p_init = sub.add_parser("init", help="Initialize a resumable episodes/<slug>/ workspace")
    p_init.add_argument("slug", help="Episode folder slug (e.g. auto-insurance-m3a)")
    p_init.add_argument("--topic", required=True)
    p_init.add_argument("--channel", default="macro_signal")

    p_status = sub.add_parser("status", help="Refresh YOUR_TASKS.md and print compact producer checklist")
    p_status.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_status.add_argument("--open", action="store_true", help="Open YOUR_TASKS.md in default OS editor")

    p_run = sub.add_parser("run", help="Run one stage or resume from a stage in episodes/<slug>/")
    p_run.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_run.add_argument("--stage", choices=STAGES, help="Run exactly one stage")
    p_run.add_argument("--from", dest="from_stage", choices=STAGES, help="Start stage")
    p_run.add_argument("--to", dest="to_stage", choices=STAGES, help="End stage (inclusive)")
    p_run.add_argument(
        "--script-mode",
        choices=("ask", "auto", "manual"),
        default=None,
        help="Auto-write script via API, export prompt package for manual writing, or ask interactively",
    )
    p_run.add_argument("--no-open", action="store_true", help="Do not auto-open 03_script.md in OS editor")
    p_run.add_argument("--target-minutes", type=int, default=7, help="Target full documentary length in minutes")
    p_run.add_argument(
        "--chapter",
        type=_parse_chapter_arg,
        default=None,
        help="Chapter number to script (e.g. 1) or 'all' for full multi-chapter episode (default: all)",
    )
    p_run.add_argument("--demo-llm", action="store_true", help="Force offline DemoProvider")
    p_run.add_argument(
        "--ignore-critic",
        action="store_true",
        help="Continue past validate-script even if adversarial critic returns REVISE/SCRAP",
    )

    p_rec = sub.add_parser(
        "record", help="Open the teleprompter recorder to narrate an episode beat by beat"
    )
    p_rec.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_rec.add_argument("--port", type=int, default=8765, help="Local port (next free one is used if busy)")
    p_rec.add_argument("--no-open", action="store_true", help="Do not open the browser")

    p_rev = sub.add_parser(
        "review", help="Watch the rendered video and capture timestamped notes -> 08_producer_notes.md"
    )
    p_rev.add_argument("target", help="Path to episodes/<slug> or a standalone video file")
    p_rev.add_argument("--video", default=None, help="Optional override path to the video file")
    p_rev.add_argument("--out", default=None, help="Optional override path for the Markdown notes file")
    p_rev.add_argument("--port", type=int, default=8770, help="Local port (next free one is used if busy)")
    p_rev.add_argument("--no-open", action="store_true", help="Do not open the browser")

    p_qa = sub.add_parser("qa", help="Check the finished render for repeats, crops and mismatched frames")
    p_qa.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_qa.add_argument(
        "--review",
        default=None,
        help="AI frame review: off | ollama:<model> | gemini[:<model>] (default: QA_REVIEW in .env, else off)",
    )

    p_th = sub.add_parser("thumbnail", help="Draw AI thumbnail options (paid image calls) with exact typeset text")
    p_th.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_th.add_argument("--count", type=int, default=3, help="Options to make, one per writer concept (default 3)")
    p_th.add_argument(
        "--check",
        default=None,
        help="Stray-text check for the art: off | ollama:<model> | gemini[:<model>] (default: QA_REVIEW)",
    )

    p_art = sub.add_parser("art", help="Draw illustration-beat art with the image model (paid image calls)")
    p_art.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_art.add_argument("--beats", default="", help="Comma-separated beat ids or prefixes, e.g. b11,b58 (default: all hero beats)")
    p_art.add_argument("--apply", action="store_true", help="Swap the new art in; old files move to assets/_replaced/")
    p_art.add_argument("--size", default="1K", choices=["1K", "2K", "4K"], help="Image size (1K about $0.034, 2K $0.05)")
    p_art.add_argument("--check", default=None, help="Stray-text check: off | ollama:<model> | gemini[:<model>] (default: QA_REVIEW)")

    p_watch = sub.add_parser("watch", help="Paid model watches the final video + thumbnail -> 07_viewer_review.md")
    p_watch.add_argument("episode_dir", help="Path to episodes/<slug>")

    p_pkg = sub.add_parser(
        "package",
        help="Compile deterministic 09_publish_package.md (chapters, verified sources, CC-BY credits, thumbnails)",
    )
    p_pkg.add_argument("episode_dir", help="Path to episodes/<slug>")
    p_pkg.add_argument("--out", default=None, help="Optional custom output Markdown path")

    p_brand = sub.add_parser(
        "brand",
        help="Render channel avatar (800x800) and banner (2560x1440) dynamically from channels/<slug>.yaml",
    )
    p_brand.add_argument("channel_slug", help="Channel YAML slug (e.g. macro_signal)")
    p_brand.add_argument("--out-dir", default=None, help="Optional output directory (default: channels/<slug>/brand)")
    p_brand.add_argument("--colophon", default="PRIMARY-SOURCE DATA · VERIFIED SERIES", help="Banner mono colophon")
    p_brand.add_argument("--tagline", default=None, help="Optional banner tagline override (default: bookends.outro_line)")

    p_demo = sub.add_parser("demo", help="Run reproducible ~60s housing demo")
    p_demo.add_argument("--channel", default="macro_signal")
    p_demo.add_argument("--no-render", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = EngineSettings.load()

    if args.command == "channels":
        return cmd_channels(settings)
    if args.command == "radar":
        return cmd_radar(settings, live=not args.offline)
    if args.command == "route":
        return cmd_route(settings, args.graduation_threshold, args.seed_emergent)
    if args.command == "init":
        ep_dir = init_episode(settings, args.slug, args.topic, args.channel)
        console.print(Panel.fit(f"Initialized episode workspace:\n[bold green]{ep_dir}[/bold green]"))
        return 0
    if args.command == "status":
        return cmd_status(settings, Path(args.episode_dir), open_file=args.open)
    if args.command == "run":
        if args.stage:
            start_s = end_s = args.stage
        else:
            start_s = args.from_stage or STAGES[0]
            end_s = args.to_stage or STAGES[-1]
        run_episode_stages(
            settings=settings,
            episode_dir=Path(args.episode_dir),
            start_stage=start_s,
            end_stage=end_s,
            force_demo_llm=args.demo_llm,
            script_mode=args.script_mode,
            no_open=args.no_open,
            target_minutes=args.target_minutes,
            chapter=args.chapter,
            ignore_critic=args.ignore_critic,
        )
        return 0
    if args.command == "record":
        from engine.studio.server import serve

        return serve(settings, Path(args.episode_dir), port=args.port, open_browser=not args.no_open)
    if args.command == "review":
        from engine.review.server import serve as serve_review

        return serve_review(
            Path(args.target),
            video=Path(args.video) if args.video else None,
            out=Path(args.out) if args.out else None,
            port=args.port,
            open_browser=not args.no_open,
        )
    if args.command == "watch":
        return cmd_watch(settings, Path(args.episode_dir))
    if args.command == "package":
        return cmd_package(settings, Path(args.episode_dir), out=Path(args.out) if args.out else None)
    if args.command == "brand":
        return cmd_brand(
            settings,
            args.channel_slug,
            out_dir=Path(args.out_dir) if args.out_dir else None,
            colophon=args.colophon,
            tagline=args.tagline,
        )
    if args.command == "art":
        return cmd_art(settings, Path(args.episode_dir), args.beats, args.apply, args.size, args.check)
    if args.command == "thumbnail":
        return cmd_thumbnail(settings, Path(args.episode_dir), args.count, args.check)
    if args.command == "qa":
        return cmd_qa(settings, Path(args.episode_dir), args.review)
    if args.command == "demo":
        return _run_demo(settings, args.channel, args.no_render)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
