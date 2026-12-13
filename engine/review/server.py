"""Local video review server: `python -m engine review episodes/<slug>`.

Streams the rendered video over localhost with HTTP Range support (206 Partial Content)
without holding an open file lock between requests, and saves timestamped producer notes
to `08_producer_notes.md` (+ `.json` state) on every edit and on Finish & Close.
"""

from __future__ import annotations

import json
import mimetypes
import re
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from engine.review.store import ReviewStore, load_timeline_context, resolve_review_paths

PAGE = Path(__file__).with_name("page.html")
_ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
_MAX_CHUNK = 2 * 1024 * 1024  # 2 MiB per Range response for snappy scrubbing
_MAX_JSON_BODY = 1 * 1024 * 1024
_RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")


def parse_byte_range(header: str | None, file_size: int) -> tuple[int, int] | None:
    """Parse an HTTP Range header into an inclusive (start, end) byte pair, or None."""
    if not header or file_size <= 0:
        return None
    m = _RANGE_RE.match(header.strip())
    if not m:
        return None
    raw_start, raw_end = m.group(1), m.group(2)
    if not raw_start and not raw_end:
        return None
    if not raw_start:
        suffix = int(raw_end)
        if suffix <= 0:
            return None
        start = max(0, file_size - suffix)
        end = file_size - 1
    else:
        start = int(raw_start)
        end = int(raw_end) if raw_end else min(start + _MAX_CHUNK - 1, file_size - 1)
    if start >= file_size:
        return None
    end = min(end, file_size - 1)
    if end < start:
        return None
    return start, end


class ReviewApp:
    """Thread-safe state shared across HTTP handler threads."""

    def __init__(self, store: ReviewStore, on_done=None) -> None:
        self.store = store
        self._lock = threading.Lock()
        self._on_done = on_done

    def state(self) -> dict:
        with self._lock:
            return {
                "episode": self.store.episode_name,
                "video_name": self.store.video_path.name,
                "video_path": self.store.video_path.as_posix(),
                "md_path": self.store.md_path.as_posix(),
                "timeline": self.store.timeline.to_dict(),
                "notes": list(self.store.notes),
            }

    def add_note(self, payload: dict) -> dict:
        with self._lock:
            note = self.store.add(
                timestamp_s=float(payload.get("timestamp_s", 0.0)),
                text=str(payload.get("text", "")),
                category=payload.get("category"),
                categories=payload.get("categories"),
            )
            return {"note": note, "notes": list(self.store.notes)}

    def update_note(self, payload: dict) -> dict:
        with self._lock:
            note = self.store.update(
                note_id=str(payload.get("id", "")),
                text=payload.get("text"),
                category=payload.get("category"),
                categories=payload.get("categories"),
                timestamp_s=payload.get("timestamp_s"),
            )
            return {"note": note, "notes": list(self.store.notes)}

    def delete_note(self, payload: dict) -> dict:
        with self._lock:
            self.store.delete(str(payload.get("id", "")))
            return {"ok": True, "notes": list(self.store.notes)}

    def finish(self) -> dict:
        with self._lock:
            self.store.save()
            result = {
                "ok": True,
                "md_path": self.store.md_path.as_posix(),
                "count": len(self.store.notes),
            }
        if self._on_done is not None:
            self._on_done()
        return result


def make_handler(app: ReviewApp):
    ctype = mimetypes.guess_type(app.store.video_path.name)[0] or "video/mp4"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # quiet console
            pass

        def _host_ok(self) -> bool:
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
            return host in _ALLOWED_HOSTS

        def _origin_ok(self) -> bool:
            origin = self.headers.get("Origin", "")
            if not origin:
                return True
            host = origin.split("://")[-1].rsplit(":", 1)[0].strip("[]")
            return host in _ALLOWED_HOSTS

        def _json(self, obj, code: int = 200) -> None:
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _serve_video(self) -> None:
            vpath = app.store.video_path
            if not vpath.exists():
                return self._json({"error": f"Video not found: {vpath}"}, 404)
            file_size = vpath.stat().st_size
            range_hdr = self.headers.get("Range")
            if range_hdr:
                parsed = parse_byte_range(range_hdr, file_size)
                if parsed is None:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return
                start, end = parsed
                length = end - start + 1
                with vpath.open("rb") as f:
                    f.seek(start)
                    chunk = f.read(length)
                self.send_response(206)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{start + len(chunk) - 1}/{file_size}")
                self.send_header("Content-Length", str(len(chunk)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    pass
                return

            # Full response (rare; browsers normally send Range: bytes=0-)
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(file_size))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                with vpath.open("rb") as f:
                    while True:
                        buf = f.read(256 * 1024)
                        if not buf:
                            break
                        self.wfile.write(buf)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass

        def do_GET(self):
            if not self._host_ok():
                return self._json({"error": "forbidden host"}, 403)
            path = urlparse(self.path).path
            if path == "/":
                data = PAGE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)
                return
            if path == "/api/state":
                return self._json(app.state())
            if path == "/video":
                return self._serve_video()
            return self._json({"error": "not found"}, 404)

        def do_POST(self):
            if not self._host_ok() or not self._origin_ok():
                return self._json({"error": "forbidden"}, 403)
            path = urlparse(self.path).path
            n = int(self.headers.get("Content-Length") or 0)
            if n > _MAX_JSON_BODY:
                return self._json({"error": "payload too large"}, 413)
            raw = self.rfile.read(n) if n else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8")) if raw else {}
            except Exception:
                return self._json({"error": "invalid json"}, 400)
            try:
                if path == "/api/notes":
                    return self._json(app.add_note(payload))
                if path == "/api/notes/update":
                    return self._json(app.update_note(payload))
                if path == "/api/notes/delete":
                    return self._json(app.delete_note(payload))
                if path == "/api/done":
                    return self._json(app.finish())
                return self._json({"error": "not found"}, 404)
            except KeyError:
                return self._json({"error": "note not found"}, 404)
            except ValueError as exc:
                return self._json({"error": str(exc)}, 400)
            except Exception as exc:
                return self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)

    return Handler


def serve(
    target: Path,
    video: Path | None = None,
    out: Path | None = None,
    port: int = 8770,
    open_browser: bool = True,
) -> int:
    """Launch the local video review UI and block until Save & Close or Ctrl+C."""
    from rich.console import Console

    console = Console()
    episode_dir, video_path, md_path, json_path = resolve_review_paths(target, video, out)
    if not video_path.exists():
        console.print(f"[red]Video not found:[/red] {video_path}")
        return 1

    timeline = load_timeline_context(episode_dir)
    episode_name = episode_dir.name if episode_dir else video_path.stem
    store = ReviewStore(
        video_path=video_path,
        md_path=md_path,
        json_path=json_path,
        timeline=timeline,
        episode_name=episode_name,
    )

    httpd: ThreadingHTTPServer | None = None
    finished = threading.Event()

    def _shutdown_soon() -> None:
        finished.set()

        def _stop() -> None:
            time.sleep(0.18)
            if httpd is not None:
                httpd.shutdown()

        threading.Thread(target=_stop, daemon=True).start()

    app = ReviewApp(store, on_done=_shutdown_soon)
    for p in range(port, port + 20):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", p), make_handler(app))
            break
        except OSError:
            continue
    if httpd is None:
        console.print(f"[red]No free port in {port}-{port + 19}.[/red]")
        return 1

    url = f"http://localhost:{httpd.server_address[1]}/"
    console.print(
        f"Review player for [cyan]{episode_name}[/cyan] ({len(store.notes)} existing notes)\n"
        f"Open [bold]{url}[/bold]  (Space = play/pause, N = add note, Finish button or Ctrl+C to save & exit)\n"
        f"Output: [green]{md_path}[/green]"
    )
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        store.save()
        console.print(f"\nSaved {len(store.notes)} note(s) to [green]{md_path}[/green].")
    else:
        if finished.is_set():
            console.print(f"Saved {len(store.notes)} note(s) to [green]{md_path}[/green].")
    finally:
        httpd.server_close()
    return 0
