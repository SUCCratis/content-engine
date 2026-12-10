"""Take storage for the recording studio.

Layout under `episodes/<slug>/audio/recorded/`:
- `<beat_id>.wav`            the kept take (what AUDIO_PROVIDER=recorded uses)
- `.pending/<beat_id>.wav`   the latest unkept take (Enter keeps it, R replaces it)
- `.history/<beat_id>.<ts>.wav`  previously kept takes, never deleted automatically
- `takes.json`               per-beat record: take hash, script hash, pace

Everything is derived from files on disk, so a session can stop and resume days later.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from engine.audio.s2s import file_sha256

_BEAT_ID = re.compile(r"^[A-Za-z0-9_\-]{1,120}$")
TAKE_RATE = 48000


def valid_beat_id(beat_id: str) -> bool:
    return bool(_BEAT_ID.match(beat_id or ""))


def text_sha(text: str) -> str:
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:16]


def to_take_wav(src: Path, dst: Path) -> None:
    """Decode any browser upload (webm/ogg/wav) to 48 kHz mono 16-bit WAV."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
            "-ac", "1", "-ar", str(TAKE_RATE), "-c:a", "pcm_s16le", str(dst),
        ],
        capture_output=True,
        check=True,
    )


class TakeStore:
    def __init__(self, episode_dir: Path) -> None:
        self.episode_dir = Path(episode_dir)
        self.dir = self.episode_dir / "audio" / "recorded"
        self.pending_dir = self.dir / ".pending"
        self.history_dir = self.dir / ".history"
        self.index_path = self.dir / "takes.json"
        for d in (self.dir, self.pending_dir, self.history_dir):
            d.mkdir(parents=True, exist_ok=True)

    # ---- paths -------------------------------------------------------------
    def _check(self, beat_id: str) -> str:
        if not valid_beat_id(beat_id):
            raise ValueError(f"Invalid beat id: {beat_id!r}")
        return beat_id

    def kept_path(self, beat_id: str) -> Path:
        return self.dir / f"{self._check(beat_id)}.wav"

    def pending_path(self, beat_id: str) -> Path:
        return self.pending_dir / f"{self._check(beat_id)}.wav"

    # ---- index -------------------------------------------------------------
    def load_index(self) -> dict:
        if self.index_path.exists():
            try:
                return json.loads(self.index_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        return {"beats": {}}

    def _save_index(self, data: dict) -> None:
        tmp = self.index_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        tmp.replace(self.index_path)

    def _pending_meta_path(self, beat_id: str) -> Path:
        return self.pending_dir / f"{self._check(beat_id)}.json"

    # ---- operations --------------------------------------------------------
    def save_pending(self, beat_id: str, wav_path: Path, metrics: dict | None = None) -> Path:
        """Store a new take (already a WAV) as the beat's pending take, replacing any earlier one."""
        dst = self.pending_path(beat_id)
        if Path(wav_path).resolve() != dst.resolve():
            shutil.copy2(wav_path, dst)
        self._pending_meta_path(beat_id).write_text(
            json.dumps({"metrics": metrics or {}, "recorded_at": time.time()}), encoding="utf-8"
        )
        return dst

    def has_pending(self, beat_id: str) -> bool:
        return self.pending_path(beat_id).exists()

    def discard(self, beat_id: str) -> None:
        self.pending_path(beat_id).unlink(missing_ok=True)
        self._pending_meta_path(beat_id).unlink(missing_ok=True)

    def keep(self, beat_id: str, narration: str) -> Path:
        """Promote the pending take to the kept take; the previous kept take moves to .history/."""
        src = self.pending_path(beat_id)
        if not src.exists():
            raise FileNotFoundError(f"No pending take for {beat_id}")
        dst = self.kept_path(beat_id)
        if dst.exists():
            stamp = time.strftime("%Y%m%d-%H%M%S")
            shutil.move(str(dst), str(self.history_dir / f"{beat_id}.{stamp}.wav"))
        meta_p = self._pending_meta_path(beat_id)
        metrics = {}
        if meta_p.exists():
            metrics = json.loads(meta_p.read_text(encoding="utf-8")).get("metrics", {})
            meta_p.unlink()
        shutil.move(str(src), str(dst))
        data = self.load_index()
        data.setdefault("beats", {})[beat_id] = {
            "sha256": file_sha256(dst),
            "script_sha": text_sha(narration),
            "kept_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "wpm": metrics.get("wpm"),
            "duration_ms": metrics.get("duration_ms"),
        }
        self._save_index(data)
        return dst

    def status(self, beat_id: str, narration: str) -> str:
        """missing | kept | stale (kept, but the script line changed since)."""
        if not self.kept_path(beat_id).exists():
            return "missing"
        rec = self.load_index().get("beats", {}).get(beat_id)
        if rec and rec.get("script_sha") and rec["script_sha"] != text_sha(narration):
            return "stale"
        return "kept"

    def speaker_avg_wpm(self) -> tuple[float | None, int]:
        """Mean pace over kept takes (the speaker's own baseline) and how many takes it covers."""
        vals = [
            float(r["wpm"])
            for r in self.load_index().get("beats", {}).values()
            if r.get("wpm")
        ]
        if not vals:
            return None, 0
        return sum(vals) / len(vals), len(vals)
