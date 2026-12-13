import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { IntroSting, OutroCard } from "./components/Bookends";
import { VisualRouter } from "./components/VisualRouter";
import { EditorialPaperCanvas } from "./theme";
import { StoryboardProps } from "./types";

function computeDuckedVolume(
  frame: number,
  totalFrames: number,
  fps: number,
  intervals: Array<[number, number]>,
  duckVol: number,
  pauseVol: number
): number {
  const ramp = 6;
  let base = pauseVol;

  for (const [start, end] of intervals) {
    if (frame >= start && frame <= end) {
      base = duckVol;
      break;
    }
    if (frame >= start - ramp && frame < start) {
      const t = (frame - (start - ramp)) / ramp;
      base = pauseVol + (duckVol - pauseVol) * t;
      break;
    }
    if (frame > end && frame <= end + ramp) {
      const t = (frame - end) / ramp;
      base = duckVol + (pauseVol - duckVol) * t;
      break;
    }
  }

  // Smooth 0.5s fade-in and 1.2s fade-out on the music bed
  const fadeInFrames = Math.max(1, Math.round(0.5 * fps));
  const fadeOutFrames = Math.max(1, Math.round(1.2 * fps));
  const fadeIn = interpolate(frame, [0, fadeInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const fadeOut = interpolate(
    frame,
    [Math.max(fadeInFrames, totalFrames - fadeOutFrames), Math.max(fadeInFrames + 1, totalFrames - 1)],
    [1, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  return Math.max(0, base * fadeIn * fadeOut);
}

export const MainComposition: React.FC<StoryboardProps> = ({
  channel_profile,
  fps,
  total_frames,
  audio_file,
  speech_intervals,
  beats,
  title,
  intro_start_frame,
  intro_frames,
  outro_start_frame,
  outro_frames,
}) => {
  const frame = useCurrentFrame();
  const theme = channel_profile.theme;
  const audioCfg = channel_profile.audio;
  const sfxVol = audioCfg?.sfx_intensity ?? 0.14;
  const effectiveFps = fps || 30;
  const effectiveTotal = Math.max(30, total_frames || 180);

  // Clean 0.8s (24-frame) warm-paper visual settle/fade instead of an abrupt cut to black
  const settleFrames = Math.round(0.8 * effectiveFps);
  const endVeilOpacity = interpolate(
    frame,
    [Math.max(0, effectiveTotal - settleFrames), effectiveTotal - 1],
    [0, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  return (
    <EditorialPaperCanvas theme={theme}>
      {/* Clean Narration Track */}
      {audio_file ? <Audio src={staticFile(audio_file)} /> : null}

      {/* Ducked Editorial Background Music Bed (0.5s fade-in, speech ducking, 1.2s fade-out) */}
      {audioCfg?.music_track_path ? (
        <Audio
          src={staticFile(audioCfg.music_track_path)}
          loop
          volume={(f) =>
            computeDuckedVolume(
              f,
              effectiveTotal,
              effectiveFps,
              speech_intervals || [],
              audioCfg.music_duck_volume ?? 0.065,
              audioCfg.music_pause_volume ?? 0.14
            )
          }
        />
      ) : null}

      {/* Restrained Cue-Synced Editorial SFX (skip held beats where no visual cut occurs) */}
      {beats
        .filter((beat) => !beat.data_payload?.held)
        .flatMap((beat) =>
          (beat.cues || [])
            .filter((cue) => cue.sfx_cue && typeof cue.resolved_frame === "number")
            .map((cue) => (
              <Sequence
                key={`${beat.id}_${cue.id}`}
                from={Math.max(0, cue.resolved_frame as number)}
                durationInFrames={36}
              >
                <Audio src={staticFile(`sfx/${cue.sfx_cue}.wav`)} volume={sfxVol} />
              </Sequence>
            ))
        )}

      {/* Beat Visual Sequences (zero global slide-deck chrome, zero burned-in captions) */}
      {beats.filter((beat) => !beat.data_payload?.held).map((beat) => (
        <Sequence
          key={beat.id}
          from={beat.start_frame}
          durationInFrames={beat.duration_frames}
          style={{ position: "absolute", inset: 0 }}
        >
          <VisualRouter beat={beat} theme={theme} />
        </Sequence>
      ))}

      {/* Intro sting after the hook and the end card (channel bookends; bespoke harmonic stings) */}
      {intro_frames ? (
        <Sequence from={intro_start_frame || 0} durationInFrames={intro_frames} style={{ zIndex: 40 }}>
          <Audio src={staticFile("sfx/intro_sting.wav")} volume={Math.max(0.18, sfxVol * 1.4)} />
          <IntroSting theme={theme} channelName={channel_profile.name} title={title} />
        </Sequence>
      ) : null}
      {outro_frames ? (
        <Sequence from={outro_start_frame || 0} durationInFrames={outro_frames} style={{ zIndex: 40 }}>
          <Audio src={staticFile("sfx/outro_chime.wav")} volume={Math.max(0.16, sfxVol * 1.25)} />
          <OutroCard
            theme={theme}
            channelName={channel_profile.name}
            line={channel_profile.bookends?.outro_line || ""}
          />
        </Sequence>
      ) : null}

      {/* Clean 0.8s Warm Paper Visual Settle at End */}
      {endVeilOpacity > 0.001 && (
        <AbsoluteFill
          style={{
            backgroundColor: theme.bg,
            opacity: endVeilOpacity,
            pointerEvents: "none",
            zIndex: 60,
          }}
        />
      )}
    </EditorialPaperCanvas>
  );
};
