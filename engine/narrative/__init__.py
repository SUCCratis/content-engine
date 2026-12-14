"""Stage 4: Spoken-first script engine, manual handoff IO, provenance linter, and asset briefs."""

from engine.narrative.asset_briefs import (
    find_ungrounded_thumbnail_numbers,
    format_channel_art_direction,
    validate_thumbnail_concepts,
    validate_visual_directions,
    write_asset_briefs_md,
)
from engine.narrative.compiler import (
    assemble_script_prompt,
    bind_storyboard_data_payloads,
    compile_storyboard,
    generate_outline_and_thumbnails,
    write_auto_script_md,
    write_multi_chapter_script_md,
)
from engine.narrative.critic import (
    EditorialGateError,
    audit_and_repair_storyboard,
    format_critic_report_md,
    run_adversarial_critic,
    sanitize_spoken_narration,
    summarize_chapter_pacing,
    write_critic_report_md,
)
from engine.narrative.linter import (
    HardLintError,
    lint_storyboard_hard,
    sanitize_spoken_numbers,
    validate_data_bindings,
    validate_evidence_quotes,
    validate_provenance,
    validate_shot_mix,
    validate_title_thumbnail_duplication,
)
from engine.narrative.script_io import (
    apply_script_md,
    parse_script_md_strict,
    strip_script_wrappers,
    write_manual_script_stub,
    write_script_md,
)
from engine.narrative.task_sheet import (
    TaskItemStatus,
    TaskSheetSummary,
    clean_visual_brief,
    scan_task_assets,
    write_task_sheet_md,
)

__all__ = [
    "assemble_script_prompt",
    "bind_storyboard_data_payloads",
    "compile_storyboard",
    "generate_outline_and_thumbnails",
    "write_auto_script_md",
    "write_multi_chapter_script_md",
    "EditorialGateError",
    "audit_and_repair_storyboard",
    "format_critic_report_md",
    "run_adversarial_critic",
    "sanitize_spoken_narration",
    "summarize_chapter_pacing",
    "write_critic_report_md",
    "HardLintError",
    "lint_storyboard_hard",
    "sanitize_spoken_numbers",
    "validate_data_bindings",
    "validate_evidence_quotes",
    "validate_provenance",
    "validate_shot_mix",
    "validate_title_thumbnail_duplication",
    "find_ungrounded_thumbnail_numbers",
    "format_channel_art_direction",
    "validate_thumbnail_concepts",
    "validate_visual_directions",
    "write_asset_briefs_md",
    "apply_script_md",
    "parse_script_md_strict",
    "strip_script_wrappers",
    "write_manual_script_stub",
    "write_script_md",
    "TaskItemStatus",
    "TaskSheetSummary",
    "clean_visual_brief",
    "scan_task_assets",
    "write_task_sheet_md",
]
