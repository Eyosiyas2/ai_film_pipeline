"""One command builds the film from storyboard.json."""

from __future__ import annotations

import argparse
import json
import time

import config
from pipeline.assemble import assemble, radio_cut, verify_exports
from pipeline.illustrations import generate_illustrations
from pipeline.keyframes import generate_keyframes
from pipeline.common import log_call
from pipeline.music import generate_music
from pipeline.narration import generate_narration
from pipeline.shots import render_shots
from pipeline.validate import load_storyboard


def build(stage: str = "all", hosted_art: bool = False) -> None:
    for folder in (config.OUTPUTS, config.KEYFRAMES, config.NARRATION, config.SHOTS, config.CARDS):
        folder.mkdir(parents=True, exist_ok=True)

    board = load_storyboard()
    print(f"AI FILM PIPELINE: {board['title']}")
    print(f"Storyboard: {config.STORYBOARD_PATH}")

    if stage in {"all", "keyframes"}:
        print("\n[1] Keyframes")
        if hosted_art:
            generate_keyframes(board)
        else:
            generate_illustrations(board)
        if stage == "keyframes":
            return

    if stage in {"all", "narration"}:
        print("\n[2] Narration")
        timing = generate_narration(board)
        if stage == "narration":
            return
    else:
        timing = json.loads((config.OUTPUTS / "timing.json").read_text(encoding="utf-8"))

    score = config.OUTPUTS / "score.wav"
    if stage in {"all", "music", "radio"}:
        print("\n[3] Music")
        score = generate_music(board, float(timing["total_seconds"]))
    if stage in {"all", "radio"}:
        print("  exporting radio cut")
        radio_cut(timing, score)
    if stage in {"music", "radio"}:
        return

    if stage in {"all", "shots"}:
        print("\n[4] Moving shots")
        clips = render_shots(board, timing)
    else:
        clips = [config.SHOTS / "title.mp4"]
        clips += [config.SHOTS / f"shot_{int(row['id']):02d}.mp4" for row in timing["shots"]]
        clips.append(config.SHOTS / "end.mp4")
    if stage in {"all", "assemble"}:
        print("\n[5] Assembly")
        exports = assemble(clips, timing, score)
        verify_exports(exports)
    print("\nPipeline finished.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build A Drop of Kindness from storyboard.json")
    parser.add_argument(
        "--stage",
        default="all",
        choices=["all", "keyframes", "narration", "music", "shots", "assemble", "radio"],
        help="Run one stage. Earlier outputs must already exist.",
    )
    parser.add_argument("--hosted-art", action="store_true", help="Use the hosted image stage.")
    options = parser.parse_args()
    started = time.perf_counter()
    try:
        build(options.stage, options.hosted_art)
    except Exception as exc:
        log_call(stage=options.stage, model="pipeline", parameters={}, seed=None,
                 latency_ms=(time.perf_counter() - started) * 1000, cost_usd=0,
                 status="error", error=type(exc).__name__)
        raise
    log_call(stage=options.stage, model="pipeline", parameters={}, seed=None,
             latency_ms=(time.perf_counter() - started) * 1000, cost_usd=0, status="ok")


if __name__ == "__main__":
    main()
