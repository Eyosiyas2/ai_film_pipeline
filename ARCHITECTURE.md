# Architecture

`storyboard.json` supplies ordered shots, camera directions, seeds, exact narration lines, English subtitles, music cues and card timing. Draft 2020-12 JSON Schema checks shape and types. A separate check rejects duplicate shot IDs.

| Stage | Inputs and outputs | Reuse |
| --- | --- | --- |
| Keyframes | Shot ID and seed → character reference and PNGs | Per-file hash of renderer source, shot ID and seed |
| Narration | Line and stock voice → 24 kHz WAV per shot | Per-line hash of text, model and voice |
| Timing | WAV durations and storyboard holds → timing JSON | Recomputed from current narration |
| Score | Cue and target duration → three WAV candidates | Arrangement and timing hash |
| Moving shots | Frames, overlays and timing → H.264 clips | Per-shot key includes frame timestamp, camera, length and subtitle |
| Assembly | Clips, WAVs and score → radio cut and two final MP4s | Rebuilds delivery files, then decodes both exports as a check |

Portrait uses a larger centre crop over a soft background. The sound graph splits the narration so it can drive score ducking and remain audible in the final mix. The files use AAC and an integrated loudness target of −14 LUFS. Model attempts are logged with status, model, latency, parameters and storyboard seed. The TTS API does not take a reproducibility seed in this request, so its seed in the log identifies the storyboard item.
