"""Pre-render check that the output video can be replaced (Windows player locks)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from engine.packaging.render_bridge import OutputFileLockedError, ensure_output_replaceable


def test_missing_or_unlocked_output_passes(tmp_path: Path) -> None:
    ensure_output_replaceable(tmp_path / "video_16x9.mp4")  # nothing there yet
    out = tmp_path / "video_16x9.mp4"
    out.write_bytes(b"old video")
    ensure_output_replaceable(out)
    assert out.read_bytes() == b"old video"
    assert [p.name for p in tmp_path.iterdir()] == ["video_16x9.mp4"]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows file-sharing semantics")
def test_open_output_fails_fast_and_is_left_intact(tmp_path: Path) -> None:
    out = tmp_path / "video_16x9.mp4"
    out.write_bytes(b"old video")
    with open(out, "rb"):  # like a player holding the file (no delete/rename sharing)
        with pytest.raises(OutputFileLockedError, match="open in another program"):
            ensure_output_replaceable(out)
    assert out.read_bytes() == b"old video"
    assert [p.name for p in tmp_path.iterdir()] == ["video_16x9.mp4"]
