"""Speech-to-speech (voice conversion) for human-recorded narration.

A recorded take goes in, the same performance in a target voice comes out. The
converter is swappable (`S2S_PROVIDER`):

- `elevenlabs`: ElevenLabs Voice Changer, `POST /v1/voice-changer/{voice_id}` (paid).
- `none`: no conversion; your own recorded voice is used as-is.
- (future) `local`: an open-source converter such as Seed-VC or RVC running on this
  machine. To add one, subclass `SpeechToSpeechConverter`, implement `cache_id()`
  and `convert()`, and return it from `get_s2s_converter`. Nothing else changes:
  caching, the `recorded` audio provider, Whisper alignment and the tail trim all
  work on whatever file `convert()` writes.

The target voice must be a stock or designed voice you have rights to, never a
clone of a real person.

Conversions are cached by SHA-256 of the input take plus the converter settings,
so re-recording one beat reconverts only that beat.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from abc import ABC, abstractmethod
from pathlib import Path

import httpx

from engine.config import EngineSettings

ELEVENLABS_API_BASE = "https://api.elevenlabs.io"


class S2SConfigError(RuntimeError):
    """S2S_PROVIDER is missing, unknown, or lacks its key."""


class SpeechToSpeechConverter(ABC):
    """Converts one recorded take into the target voice."""

    name: str = "base"
    # Converted files are written with this extension.
    output_suffix: str = ".mp3"

    @abstractmethod
    def cache_id(self) -> str:
        """Everything besides the input audio that changes the output (provider, model, voice, settings)."""

    @abstractmethod
    def convert(self, take_path: Path, out_path: Path) -> None:
        """Write the converted audio for `take_path` to `out_path`."""


class PassthroughConverter(SpeechToSpeechConverter):
    """S2S_PROVIDER=none: the recorded take is used as-is."""

    name = "none"
    output_suffix = ".wav"

    def cache_id(self) -> str:
        return "none"

    def convert(self, take_path: Path, out_path: Path) -> None:
        shutil.copy2(take_path, out_path)


class ElevenLabsVoiceChanger(SpeechToSpeechConverter):
    """ElevenLabs Voice Changer (speech-to-speech).

    API (checked 2026-12-10 against elevenlabs.io/docs/api-reference/speech-to-speech/convert):
    POST {base}/v1/voice-changer/{voice_id}?output_format=mp3_44100_128, header `xi-api-key`,
    multipart form: `audio` (file), `model_id`, optional `voice_settings` (JSON string),
    `seed`, `remove_background_noise`. The response body is the audio file.
    """

    name = "elevenlabs"
    output_suffix = ".mp3"

    def __init__(
        self,
        api_key: str,
        voice_id: str,
        model_id: str = "eleven_multilingual_sts_v2",
        remove_background_noise: bool = False,
        output_format: str = "mp3_44100_128",
        http_client: httpx.Client | None = None,
        timeout_s: float = 180.0,
    ) -> None:
        if not api_key:
            raise S2SConfigError(
                "S2S_PROVIDER=elevenlabs but ELEVENLABS_API_KEY is empty. Set it in .env, "
                "or set S2S_PROVIDER=none to use your own recorded voice."
            )
        if not voice_id:
            raise S2SConfigError(
                "No ElevenLabs target voice: set ELEVENLABS_S2S_VOICE_ID in .env or "
                "audio.elevenlabs_voice_id in the channel YAML."
            )
        self.api_key = api_key
        self.voice_id = voice_id
        self.model_id = model_id
        self.remove_background_noise = remove_background_noise
        self.output_format = output_format
        self._client = http_client
        self.timeout_s = timeout_s

    def cache_id(self) -> str:
        return (
            f"elevenlabs|{self.voice_id}|{self.model_id}|{self.output_format}"
            f"|denoise={int(self.remove_background_noise)}"
        )

    def convert(self, take_path: Path, out_path: Path) -> None:
        url = f"{ELEVENLABS_API_BASE}/v1/voice-changer/{self.voice_id}"
        data = {
            "model_id": self.model_id,
            "remove_background_noise": "true" if self.remove_background_noise else "false",
        }
        files = {"audio": (take_path.name, take_path.read_bytes(), "audio/wav")}
        client = self._client or httpx.Client(timeout=self.timeout_s)
        try:
            resp = client.post(
                url,
                headers={"xi-api-key": self.api_key},
                params={"output_format": self.output_format},
                data=data,
                files=files,
            )
        finally:
            if self._client is None:
                client.close()
        if resp.status_code != 200:
            detail = resp.text[:400]
            raise RuntimeError(
                f"ElevenLabs Voice Changer failed for {take_path.name}: HTTP {resp.status_code} {detail}"
            )
        if not resp.content:
            raise RuntimeError(f"ElevenLabs Voice Changer returned no audio for {take_path.name}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(resp.content)


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def conversion_key(converter: SpeechToSpeechConverter, take_path: Path) -> str:
    """Cache key: SHA-256 of the take's bytes plus the converter's settings."""
    raw = f"{file_sha256(take_path)}|{converter.cache_id()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def convert_cached(
    converter: SpeechToSpeechConverter, take_path: Path, cache_dir: Path
) -> Path:
    """Converted audio for `take_path`, calling the converter only when this exact take is new."""
    if converter.name == "none":
        return Path(take_path)
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = conversion_key(converter, take_path)
    out = cache_dir / f"{key}{converter.output_suffix}"
    if out.exists() and out.stat().st_size > 0:
        return out
    tmp = out.with_name(out.stem + ".part" + out.suffix)
    converter.convert(Path(take_path), tmp)
    tmp.replace(out)
    (cache_dir / f"{key}.json").write_text(
        json.dumps({"take": Path(take_path).name, "converter": converter.cache_id()}, indent=2),
        encoding="utf-8",
    )
    return out


def check_s2s_settings(settings: EngineSettings) -> None:
    """Fail loudly on a missing/unknown S2S_PROVIDER or a missing key (voice is checked per episode)."""
    kind = (settings.s2s_provider or "").strip().lower()
    if kind == "elevenlabs" and not settings.elevenlabs_api_key:
        raise S2SConfigError(
            "S2S_PROVIDER=elevenlabs but ELEVENLABS_API_KEY is empty. Set it in .env, "
            "or set S2S_PROVIDER=none to use your own recorded voice."
        )
    if kind != "elevenlabs":
        get_s2s_converter(settings)


def get_s2s_converter(
    settings: EngineSettings, channel_voice_id: str = ""
) -> SpeechToSpeechConverter:
    """Build the converter named by S2S_PROVIDER. Never falls back to another one."""
    kind = (settings.s2s_provider or "").strip().lower()
    if kind == "elevenlabs":
        return ElevenLabsVoiceChanger(
            api_key=settings.elevenlabs_api_key,
            voice_id=settings.elevenlabs_s2s_voice_id or channel_voice_id,
            model_id=settings.elevenlabs_s2s_model,
            remove_background_noise=settings.elevenlabs_s2s_remove_noise,
        )
    if kind == "none":
        return PassthroughConverter()
    if kind == "local":
        raise S2SConfigError(
            "S2S_PROVIDER=local is reserved for a future on-device converter (Seed-VC/RVC) and "
            "is not implemented yet. See docs/recording-studio.md."
        )
    if not kind:
        raise S2SConfigError(
            "AUDIO_PROVIDER=recorded needs S2S_PROVIDER in .env: elevenlabs (convert to the target "
            "voice) or none (use your own recorded voice)."
        )
    raise S2SConfigError(f"Unknown S2S_PROVIDER={kind!r}. Use elevenlabs | none.")
