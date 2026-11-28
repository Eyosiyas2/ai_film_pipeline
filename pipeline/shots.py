"""Turn each keyframe into a moving shot.

Gemini Omni video is paid on this key, and there is no local GPU for Wan 2.2.
Each shot is a slow camera move across the still: a Ken Burns move chosen in
the storyboard. The same inputs are not rendered again.
"""

from __future__ import annotations

from pathlib import Path

import config
from pipeline.cards import make_end_card, make_subtitle, make_title_card
from pipeline.common import read_json, run_ffmpeg, sha256_text, write_json

MANIFEST = config.SHOTS / "manifest.json"


def _zoom(camera: str, frames: int) -> tuple[str, str, str]:
    if camera == "push_in":
        return "min(1.0+0.0009*on\\,1.12)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if camera == "pull_out":
        return "max(1.12-0.0009*on\\,1.0)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if camera == "pan_right":
        return "1.10", f"(iw-iw/zoom)*on/{frames}", "ih/2-(ih/zoom/2)"
    return "1.10", f"(iw-iw/zoom)*(1-on/{frames})", "ih/2-(ih/zoom/2)"


def _still_clip(image: Path, destination: Path, seconds: float, camera: str | None, subtitle: Path | None) -> None:
    frames = max(int(round(seconds * config.FPS)), config.FPS)
    if camera:
        zoom, x_expr, y_expr = _zoom(camera, frames)
        motion = (
            f"scale=2560:-2:flags=lanczos,zoompan=z='{zoom}':x='{x_expr}':y='{y_expr}'"
            f":d={frames}:s={config.WIDTH}x{config.HEIGHT}:fps={config.FPS}"
        )
    else:
        motion = f"scale={config.WIDTH}:{config.HEIGHT},fps={config.FPS}"
    if subtitle:
        video = f"[0:v]{motion}[bg];[bg][1:v]overlay=(W-w)/2:H-h-28:format=auto[v]"
        run_ffmpeg(
            [
                "-loop", "1", "-i", str(image),
                "-loop", "1", "-i", str(subtitle),
                "-filter_complex", video,
                "-map", "[v]",
                "-frames:v", str(frames),
                "-r", str(config.FPS),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-preset", "veryfast",
                "-crf", "20",
                str(destination),
            ]
        )
        return
    run_ffmpeg(
        [
            "-loop", "1", "-i", str(image),
            "-vf", motion,
            "-frames:v", str(frames),
            "-r", str(config.FPS),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "veryfast",
            "-crf", "20",
            str(destination),
        ]
    )


def render_shots(board: dict, timing: dict) -> list[Path]:
    config.SHOTS.mkdir(parents=True, exist_ok=True)
    manifest = read_json(MANIFEST)
    by_id = {int(shot["id"]): shot for shot in board["shots"]}
    clips: list[Path] = []

    title = config.SHOTS / "title.mp4"
    title_key = sha256_text(f"title|{timing['title_seconds']}|{board['title']}")
    if not (title.exists() and manifest.get("title.mp4") == title_key):
        print("  rendering title card")
        _still_clip(make_title_card(board), title, float(timing["title_seconds"]), None, None)
        manifest["title.mp4"] = title_key
        write_json(MANIFEST, manifest)
    clips.append(title)

    for row in timing["shots"]:
        shot = by_id[row["id"]]
        name = f"shot_{row['id']:02d}.mp4"
        destination = config.SHOTS / name
        image = config.KEYFRAMES / f"shot_{row['id']:02d}.png"
        subtitle = make_subtitle(shot["subtitle_en"], row["id"])
        digest = sha256_text(
            f"{image.stat().st_mtime_ns}|{row['seconds']}|{shot['camera']}|{shot['subtitle_en']}"
        )
        if destination.exists() and manifest.get(name) == digest:
            print(f"  cached shot {row['id']}")
        else:
            print(f"  moving shot {row['id']} ({row['seconds']:.1f}s, {shot['camera']})")
            _still_clip(image, destination, float(row["seconds"]), shot["camera"], subtitle)
            manifest[name] = digest
            write_json(MANIFEST, manifest)
        clips.append(destination)

    end = config.SHOTS / "end.mp4"
    end_key = sha256_text(f"end|{timing['end_seconds']}|{board.get('end_card_text')}")
    if not (end.exists() and manifest.get("end.mp4") == end_key):
        print("  rendering end card")
        _still_clip(make_end_card(board), end, float(timing["end_seconds"]), None, None)
        manifest["end.mp4"] = end_key
        write_json(MANIFEST, manifest)
    clips.append(end)
    return clips
