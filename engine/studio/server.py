"""Local teleprompter recorder: `python -m engine record episodes/<slug>`.

A stdlib HTTP server bound to 127.0.0.1 (browsers allow microphone access on
localhost). The page records with MediaRecorder and uploads each take; the server
converts it to WAV, stores it as the beat's pending take and returns delivery notes.
"""

from __future__ import annotations

import json
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from engine.config import EngineSettings
from engine.studio.notes import FILLER_PROMPT, analyze_take, format_notes
from engine.studio.paragraph import split_paragraph_take
from engine.studio.script_source import ScriptBeat, load_script_beats
from engine.studio.takes import TakeStore, to_take_wav, valid_beat_id

PAGE = Path(__file__).with_name("page.html")
MAX_UPLOAD = 200 * 1024 * 1024
_ALLOWED_HOSTS = {"127.0.0.1", "localhost"}


class Studio:
    """Recorder state shared by request threads."""

    def __init__(self, settings: EngineSettings, episode_dir: Path, aligner=None) -> None:
        self.settings = settings
        self.episode_dir = Path(episode_dir)
        self.beats: list[ScriptBeat] = load_script_beats(self.episode_dir)
        self.by_id = {b.id: b for b in self.beats}
        self.store = TakeStore(self.episode_dir)
        self.aligner = aligner
        self._asr_lock = threading.Lock()

    # ---- helpers -----------------------------------------------------------
    def beat(self, beat_id: str) -> ScriptBeat:
        if not valid_beat_id(beat_id) or beat_id not in self.by_id:
            raise KeyError(beat_id)
        return self.by_id[beat_id]

    def transcribe(self, wav: Path, script: str):
        if self.aligner is None:
            return None
        with self._asr_lock:  # one Whisper model, one job at a time
            return self.aligner.transcribe(wav, FILLER_PROMPT + script)

    def notes_for(self, wav: Path, beat: ScriptBeat, asr=None) -> dict:
        if asr is None:
            asr = self.transcribe(wav, beat.narration)
        m = analyze_take(wav, beat.narration, beat.target_seconds, asr_words=asr)
        avg, n = self.store.speaker_avg_wpm()
        return {"notes": format_notes(m, avg, n), "metrics": m.to_dict()}

    def state(self) -> dict:
        avg, n = self.store.speaker_avg_wpm()
        return {
            "episode": self.episode_dir.name,
            "script_check": self.aligner is not None,
            "coach": bool(self.settings.gemini_api_key),
            "avg_wpm": avg,
            "avg_count": n,
            "beats": [
                {
                    "id": b.id,
                    "text": b.narration,
                    "target_seconds": b.target_seconds,
                    "chapter": b.chapter,
                    "status": self.store.status(b.id, b.narration),
                    "pending": self.store.has_pending(b.id),
                }
                for b in self.beats
            ],
        }

    # ---- actions -----------------------------------------------------------
    def take(self, beat_id: str, upload: bytes) -> dict:
        beat = self.beat(beat_id)
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "upload.bin"
            raw.write_bytes(upload)
            wav = Path(td) / "take.wav"
            to_take_wav(raw, wav)
            res = self.notes_for(wav, beat)
            self.store.save_pending(beat_id, wav, res["metrics"])
        return {"beat": beat_id, **res}

    def paragraph(self, beat_ids: list[str], upload: bytes) -> dict:
        beats = [self.beat(b) for b in beat_ids]
        if self.aligner is None:
            raise RuntimeError("Paragraph mode needs faster-whisper: uv sync --extra dev --extra align")
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "upload.bin"
            raw.write_bytes(upload)
            wav = Path(td) / "para.wav"
            to_take_wav(raw, wav)
            script = " ".join(b.narration for b in beats)
            asr = self.transcribe(wav, script)
            parts = split_paragraph_take(
                wav, [b.id for b in beats], [b.narration for b in beats], asr or [], Path(td) / "parts"
            )
            out = []
            for b, part in zip(beats, parts):
                res = self.notes_for(part, b)
                self.store.save_pending(b.id, part, res["metrics"])
                out.append({"beat": b.id, **res})
        return {"takes": out}

    def coach(self, beat_id: str) -> dict:
        from engine.studio.coach import coach_take

        beat = self.beat(beat_id)
        wav = self.store.pending_path(beat_id)
        if not wav.exists():
            wav = self.store.kept_path(beat_id)
        if not wav.exists():
            raise FileNotFoundError("Record a take first")
        return {"beat": beat_id, "notes": coach_take(self.settings, wav, beat.narration)}


def make_handler(studio: Studio):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # quiet console
            pass

        def _host_ok(self) -> bool:
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
            return host in _ALLOWED_HOSTS

        def _json(self, obj, code: int = 200) -> None:
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _file(self, path: Path, ctype: str) -> None:
            data = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self._host_ok():
                return self._json({"error": "forbidden host"}, 403)
            url = urlparse(self.path)
            q = parse_qs(url.query)
            try:
                if url.path == "/":
                    return self._file(PAGE, "text/html; charset=utf-8")
                if url.path == "/api/state":
                    return self._json(studio.state())
                if url.path == "/audio":
                    bid = q.get("beat", [""])[0]
                    studio.beat(bid)
                    which = q.get("which", ["pending"])[0]
                    p = studio.store.pending_path(bid) if which == "pending" else studio.store.kept_path(bid)
                    if not p.exists():
                        return self._json({"error": "no take"}, 404)
                    return self._file(p, "audio/wav")
                return self._json({"error": "not found"}, 404)
            except KeyError:
                return self._json({"error": "unknown beat"}, 404)

        def do_POST(self):
            if not self._host_ok() or self.headers.get("Origin", "").split("://")[-1].rsplit(":", 1)[0] not in (
                _ALLOWED_HOSTS | {""}
            ):
                return self._json({"error": "forbidden"}, 403)
            url = urlparse(self.path)
            q = parse_qs(url.query)
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_UPLOAD:
                return self._json({"error": "upload too large"}, 413)
            body = self.rfile.read(n) if n else b""
            bid = q.get("beat", [""])[0]
            try:
                if url.path == "/api/take":
                    return self._json(studio.take(bid, body))
                if url.path == "/api/paragraph":
                    ids = [b for b in q.get("beats", [""])[0].split(",") if b]
                    return self._json(studio.paragraph(ids, body))
                if url.path == "/api/keep":
                    for b in [x for x in (q.get("beats", [bid])[0]).split(",") if x]:
                        beat = studio.beat(b)
                        if studio.store.has_pending(b):
                            studio.store.keep(b, beat.narration)
                    return self._json(studio.state())
                if url.path == "/api/discard":
                    for b in [x for x in (q.get("beats", [bid])[0]).split(",") if x]:
                        studio.beat(b)
                        studio.store.discard(b)
                    return self._json({"ok": True})
                if url.path == "/api/coach":
                    return self._json(studio.coach(bid))
                return self._json({"error": "not found"}, 404)
            except KeyError:
                return self._json({"error": "unknown beat"}, 404)
            except Exception as exc:  # surface the reason on the page
                return self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)

    return Handler


def serve(
    settings: EngineSettings, episode_dir: Path, port: int = 8765, open_browser: bool = True
) -> int:
    from rich.console import Console

    from engine.audio.base import get_word_aligner

    console = Console()
    aligner = get_word_aligner(settings)
    studio = Studio(settings, episode_dir, aligner=aligner)
    httpd = None
    for p in range(port, port + 20):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", p), make_handler(studio))
            break
        except OSError:
            continue
    if httpd is None:
        console.print(f"[red]No free port in {port}-{port + 19}.[/red]")
        return 1
    url = f"http://localhost:{httpd.server_address[1]}/"
    done = sum(1 for b in studio.beats if studio.store.status(b.id, b.narration) == "kept")
    console.print(
        f"Recording studio for [cyan]{studio.episode_dir.name}[/cyan]: {done}/{len(studio.beats)} beats kept.\n"
        f"Open [bold]{url}[/bold]  (Ctrl+C to stop)\n"
        f"Takes: {studio.store.dir}"
    )
    if aligner is None:
        console.print("[yellow]faster-whisper not installed: no script check, no paragraph mode.[/yellow]")
    else:
        # Load Whisper in the background so the first take's notes don't wait for it.
        threading.Thread(target=aligner._load, daemon=True).start()
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        console.print("Stopped.")
    finally:
        httpd.server_close()
    return 0
