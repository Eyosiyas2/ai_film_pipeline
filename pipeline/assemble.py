"""Join the shots, duck the score under the narration, and export both frames."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

import config
from pipeline.common import media_duration, run_ffmpeg


def _silence(seconds: float, rate: int, channels: int) -> np.ndarray:
    return np.zeros((int(seconds * rate), channels), dtype=np.float32)


def _read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as handle:
        rate = handle.getframerate()
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        frames = np.frombuffer(handle.readframes(handle.getnframes()), dtype=np.int16)
    frames = frames.reshape(-1, channels).astype(np.float32) / 32768
    if width != 2:
        raise RuntimeError(f"Expected 16-bit narration in {path.name}")
    return frames, rate


def build_narration_track(timing: dict) -> Path:
    pieces: list[np.ndarray] = []
    rate = 24000
    pieces.append(_silence(float(timing["title_seconds"]), rate, 1))
    for row in timing["shots"]:
        audio, file_rate = _read_wav(config.NARRATION / f"shot_{row['id']:02d}.wav")
        if file_rate != rate:
            rate = file_rate
        if audio.shape[1] != 1:
            audio = audio.mean(axis=1, keepdims=True)
        hold = float(row["seconds"]) - (len(audio) / file_rate)
        pieces.append(audio)
        if hold > 0.02:
            pieces.append(_silence(hold, file_rate, 1))
    pieces.append(_silence(float(timing["end_seconds"]), rate, 1))
    mixed = np.concatenate(pieces, axis=0)
    peak = float(np.max(np.abs(mixed))) or 1
    mixed = mixed / peak * 0.9
    pcm = (mixed * 32767).astype(np.int16)
    path = config.OUTPUTS / "narration.wav"
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())
    return path


def _concat(clips: list[Path]) -> Path:
    listing = config.OUTPUTS / "concat.txt"
    lines = ["file '" + clip.resolve().as_posix().replace("'", "'\\''") + "'" for clip in clips]
    listing.write_text("\n".join(lines), encoding="utf-8")
    silent = config.OUTPUTS / "picture.mp4"
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent)])
    return silent


def _mix(picture: Path, narration: Path, score: Path, destination: Path) -> None:
    run_ffmpeg(
        [
            "-i", str(picture),
            "-i", str(narration),
            "-i", str(score),
            "-filter_complex",
            (
                "[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit[voice][detector];"
                "[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.55[music];"
                "[music][detector]sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500[ducked];"
                "[voice][ducked]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0[mix];"
                "[mix]loudnorm=I=-14:TP=-1.0:LRA=11[aout]"
            ),
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-ar", "48000",
            "-b:a", "192k",
            "-movflags", "+faststart",
            "-shortest",
            str(destination),
        ]
    )


def _vertical(source: Path, destination: Path) -> None:
    run_ffmpeg(
        [
            "-i", str(source),
            "-filter_complex",
            (
                "[0:v]split[a][b];"
                "[a]crop=iw:540:0:0,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,gblur=sigma=32[bg];"
                "[b]crop=864:720,scale=720:600[fg];"
                "[bg][fg]overlay=(W-w)/2:(H-h)/2[v]"
            ),
            "-map", "[v]",
            "-map", "0:a",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "veryfast",
            "-crf", "20",
            "-c:a", "aac",
            "-ar", "48000",
            "-b:a", "192k",
            "-movflags", "+faststart",
            str(destination),
        ]
    )


def assemble(clips: list[Path], timing: dict, score: Path) -> tuple[Path, Path]:
    print("  joining picture")
    picture = _concat(clips)
    narration = build_narration_track(timing)
    print("  mixing narration and score")
    _mix(picture, narration, score, config.FILM_16X9)
    print("  exporting 9:16")
    _vertical(config.FILM_16X9, config.FILM_9X16)
    wide = media_duration(config.FILM_16X9)
    tall = media_duration(config.FILM_9X16)
    print(f"Horizontal film: {config.FILM_16X9} ({wide:.1f}s)")
    print(f"Vertical film:   {config.FILM_9X16} ({tall:.1f}s)")
    return config.FILM_16X9, config.FILM_9X16

def radio_cut(timing: dict, score: Path) -> Path:
    picture = config.OUTPUTS / "radio_picture.mp4"
    result = config.OUTPUTS / "radio_cut.mp4"
    run_ffmpeg([
        "-f", "lavfi", "-i", "color=c=black:s=640x360:r=24",
        "-t", str(timing["total_seconds"]), "-c:v", "libx264", str(picture),
    ])
    _mix(picture, build_narration_track(timing), score, result)
    return result


def verify_exports(exports: tuple[Path, Path]) -> None:
    for path in exports:
        duration = media_duration(path)
        if not 60 <= duration <= 90:
            raise RuntimeError(f"{path.name} runs {duration:.2f}s, outside 60�90s.")
        run_ffmpeg(["-xerror", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])
