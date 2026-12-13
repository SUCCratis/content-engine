"""Unit and HTTP integration tests for the `engine review` video notes utility."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from engine.cli import build_parser
from engine.review.server import ReviewApp, make_handler, parse_byte_range
from engine.review.store import (
    ReviewStore,
    format_timestamp,
    load_timeline_context,
    resolve_review_paths,
)


def _sample_props() -> dict:
    return {
        "title": "Sample Episode",
        "fps": 30,
        "total_frames": 600,
        "intro_start_frame": 150,
        "intro_frames": 90,
        "outro_start_frame": 510,
        "outro_frames": 90,
        "beats": [
            {
                "id": "b01_hook",
                "chapter_label": "Chapter 1",
                "shot_type": "media_or_3d_hero",
                "visual_component": "MediaOr3DHero",
                "headline": "Opening Hook",
                "narration": "First line of narration.",
                "start_frame": 0,
                "duration_frames": 150,
                "data_payload": {"asset_file": "episode_assets/ep/b01_hook.png"},
                "visual": "",
            },
            {
                "id": "b02_chart",
                "chapter_label": "Chapter 2",
                "shot_type": "data_chart",
                "visual_component": "MultiSeriesChart",
                "headline": "CPI vs Wages",
                "narration": "Second line with chart.",
                "start_frame": 240,
                "duration_frames": 150,
                "data_payload": {},
                "visual": "",
            },
            {
                "id": "b03_hold",
                "chapter_label": "Chapter 2",
                "shot_type": "data_chart",
                "visual_component": "MultiSeriesChart",
                "headline": "",
                "narration": "Third line holding previous visual.",
                "start_frame": 390,
                "duration_frames": 120,
                "data_payload": {},
                "visual": "hold",
            },
        ],
    }


def test_format_timestamp():
    assert format_timestamp(0) == "00:00.0"
    assert format_timestamp(14.24) == "00:14.2"
    assert format_timestamp(65.0) == "01:05.0"
    assert format_timestamp(3661.5) == "1:01:01.5"
    assert format_timestamp(-3.0) == "00:00.0"


def test_timeline_lookup_beats_bookends_and_hold(tmp_path: Path):
    (tmp_path / "main_props.json").write_text(json.dumps(_sample_props()), encoding="utf-8")
    tl = load_timeline_context(tmp_path)

    assert tl.fps == 30.0
    assert tl.title == "Sample Episode"

    c1 = tl.lookup(2.0)
    assert c1["beat_id"] == "b01_hook"
    assert c1["asset_file"] == "b01_hook.png"

    c_intro = tl.lookup(6.0)  # frames 150..240 -> 5.0..8.0s
    assert c_intro["kind"] == "intro"
    assert c_intro["beat_id"] == "intro_sting"

    c_hold = tl.lookup(14.0)  # frames 390..510 -> 13.0..17.0s
    assert c_hold["beat_id"] == "b03_hold"
    assert c_hold["visual_mode"] == "hold"
    assert c_hold["visual_source_id"] == "b02_chart"

    c_outro = tl.lookup(18.0)  # frames 510..600 -> 17.0..20.0s
    assert c_outro["kind"] == "outro"
    assert c_outro["beat_id"] == "end_card"


def test_resolve_review_paths(tmp_path: Path):
    ep = tmp_path / "demo-ep"
    (ep / "final").mkdir(parents=True)
    (ep / "episode.json").write_text("{}", encoding="utf-8")
    vid = ep / "final" / "video_16x9.mp4"
    vid.write_bytes(b"fake")

    ed, vp, md, js = resolve_review_paths(ep)
    assert ed == ep
    assert vp == vid
    assert md == ep / "08_producer_notes.md"
    assert js == ep / "08_producer_notes.json"

    # Passing the video file inside final/ still detects the episode dir
    ed2, vp2, md2, _ = resolve_review_paths(vid)
    assert ed2 == ep
    assert vp2 == vid
    assert md2 == ep / "08_producer_notes.md"

    # Standalone video outside an episode dir
    standalone = tmp_path / "clip.mp4"
    standalone.write_bytes(b"fake")
    ed3, vp3, md3, _ = resolve_review_paths(standalone)
    assert ed3 is None
    assert vp3 == standalone
    assert md3 == tmp_path / "clip_notes.md"


def test_store_crud_sorting_and_markdown(tmp_path: Path):
    (tmp_path / "main_props.json").write_text(json.dumps(_sample_props()), encoding="utf-8")
    tl = load_timeline_context(tmp_path)
    video = tmp_path / "final" / "video_16x9.mp4"
    md_path = tmp_path / "08_producer_notes.md"
    json_path = tmp_path / "08_producer_notes.json"

    store = ReviewStore(video, md_path, json_path, timeline=tl, episode_name="demo-ep")
    n2 = store.add(14.0, "Hold feels slightly long", "pacing")
    n1 = store.add(2.5, "Brighten keys on desk", categories=["visual", "audio"])

    # Chronologically sorted
    assert [n["id"] for n in store.notes] == [n1["id"], n2["id"]]
    assert n1["categories"] == ["visual", "audio"]
    assert n1["category"] == "visual"

    md = md_path.read_text(encoding="utf-8")
    assert "# Producer Review Notes — demo-ep" in md
    assert "**`00:02.5`** `[visual]` `[audio]` · `b01_hook` (MediaOr3DHero, `b01_hook.png`) — Brighten keys on desk" in md
    assert "**`00:14.0`** `[pacing]` · `b03_hold` (MultiSeriesChart, holds `b02_chart`) — Hold feels slightly long" in md
    assert '*Line:* "First line of narration."' in md

    # Update text + categories & reload persistence
    store.update(n1["id"], text="Brighten keys and crop tighter", categories=["visual", "script"])
    reloaded = ReviewStore(video, md_path, json_path, timeline=tl, episode_name="demo-ep")
    assert len(reloaded.notes) == 2
    assert reloaded.notes[0]["text"] == "Brighten keys and crop tighter"
    assert reloaded.notes[0]["categories"] == ["visual", "script"]

    reloaded.delete(n2["id"])
    assert len(reloaded.notes) == 1
    assert "Hold feels slightly long" not in md_path.read_text(encoding="utf-8")


def test_parse_byte_range():
    assert parse_byte_range("bytes=0-9", 100) == (0, 9)
    assert parse_byte_range("bytes=50-", 100) == (50, 99)
    assert parse_byte_range("bytes=-10", 100) == (90, 99)
    assert parse_byte_range("bytes=100-120", 100) is None
    assert parse_byte_range("invalid", 100) is None


def test_http_server_range_and_notes_api(tmp_path: Path):
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"0123456789abcdefghij")
    md_path = tmp_path / "08_producer_notes.md"
    json_path = tmp_path / "08_producer_notes.json"
    store = ReviewStore(video, md_path, json_path, episode_name="http-ep")
    done_called = threading.Event()
    app = ReviewApp(store, on_done=done_called.set)

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(app))
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    try:
        # 1. HTML page serves cleanly
        with urllib.request.urlopen(f"{base}/") as r:
            assert r.status == 200
            assert b"Timestamped Notes" in r.read()

        # 2. Video Range request returns 206 Partial Content
        req = urllib.request.Request(f"{base}/video", headers={"Range": "bytes=4-9"})
        with urllib.request.urlopen(req) as r:
            assert r.status == 206
            assert r.headers["Content-Range"] == "bytes 4-9/20"
            assert r.read() == b"456789"

        # 3. POST /api/notes adds and persists note
        add_req = urllib.request.Request(
            f"{base}/api/notes",
            data=json.dumps({"timestamp_s": 12.3, "text": "Lower music slightly", "category": "audio"}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(add_req) as r:
            res = json.loads(r.read().decode())
            assert len(res["notes"]) == 1
            nid = res["note"]["id"]

        # 4. POST /api/notes/update modifies note
        upd_req = urllib.request.Request(
            f"{base}/api/notes/update",
            data=json.dumps({"id": nid, "text": "Lower music by 3dB"}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(upd_req) as r:
            res = json.loads(r.read().decode())
            assert res["note"]["text"] == "Lower music by 3dB"

        # 5. POST /api/done triggers final save and shutdown callback
        done_req = urllib.request.Request(
            f"{base}/api/done",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(done_req) as r:
            res = json.loads(r.read().decode())
            assert res["ok"] is True
            assert res["count"] == 1
        assert done_called.is_set()
        assert "Lower music by 3dB" in md_path.read_text(encoding="utf-8")
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_cli_review_parser():
    args = build_parser().parse_args(["review", "episodes/auto-insurance-m3a", "--port", "8775", "--no-open"])
    assert args.command == "review"
    assert args.target == "episodes/auto-insurance-m3a"
    assert args.port == 8775
    assert args.no_open is True
