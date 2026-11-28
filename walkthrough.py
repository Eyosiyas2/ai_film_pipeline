"""Build a captioned walkthrough from the recorded one-shot regeneration."""
from __future__ import annotations

import argparse
import json
from tempfile import TemporaryDirectory
from pathlib import Path
import wave

from PIL import Image, ImageDraw

import config
from pipeline.cards import _font
from pipeline.common import run_ffmpeg, media_duration
from pipeline.narration import _synthesize


OUTPUTS = config.OUTPUTS
SIZE = (1280, 720)


def screen(index: int, demo: dict) -> Image.Image:
    frame = Image.new("RGB", SIZE, "#182b29")
    draw = ImageDraw.Draw(frame)
    draw.text((68, 47), "A DROP OF HOPE  /  PIPELINE WALKTHROUGH", font=_font(24), fill="#dfbc72")
    sections = ("From story to both exports", "Recovering from the rate limit", "One edited line, one new WAV")
    draw.text((68, 96), sections[index], font=_font(47), fill="#f5efdc")
    if index < 2:
        draw.rounded_rectangle((67, 205, 662, 637), 22, "#223d37")
        content = (
            ["storyboard.json + JSON Schema", "Seeded illustrations + FFmpeg movement",
             "Gemini narration + original score", "English subtitles + both MP4 formats"],
            ["Observed: HTTP 429", "Provider response: 3 requests/minute",
             "Recovery: bounded 25-second backoff", "Cached WAVs survive the retry"],
        )[index]
        for row, line in enumerate(content):
            draw.text((103, 248 + row*84), line, font=_font(28), fill="#eee5c9")
        art = Image.open(OUTPUTS / "keyframes" / ("shot_09.png" if index == 0 else "shot_05.png")).convert("RGB")
        frame.paste(art.resize((480, 270), Image.Resampling.LANCZOS), (725, 225))
        draw.text((725, 523), "Illustration from the delivered film", font=_font(23), fill="#dbcda6")
    else:
        draw.rounded_rectangle((68, 193, 1212, 648), 22, "#223d37")
        draw.text((101, 218), "storyboard.json  /  shot 8 narration", font=_font(26), fill="#dfbc72")
        draw.text((105, 265), "- " + demo["original"], font=_font(39, ethiopic=True), fill="#ffb997")
        draw.text((105, 322), "+ " + demo["edited"], font=_font(39, ethiopic=True), fill="#a4d3a1")
        draw.line((100, 398, 1180, 398), fill="#547568", width=2)
        draw.text((101, 417), "python cache_demo.py", font=_font(30), fill="#f5efdc")
        draw.text((101, 477), f"Rebuilt {demo['rewritten'][0]} in {demo['seconds']:.2f} seconds.",
                  font=_font(28), fill="#a4d3a1")
        reused = ", ".join(path[5:7] for path in demo["reused"])
        draw.text((101, 532), f"Reused shots {reused}", font=_font(27), fill="#eee5c9")
        draw.text((101, 590), "Evidence saved in outputs/cache_demo.json and runs.jsonl", font=_font(22), fill="#dbcda6")
    return frame


def build(voiceover: bool = False) -> None:
    demo = json.loads((OUTPUTS / "cache_demo.json").read_text(encoding="utf-8"))
    explanations = (
        "A Drop of Hope starts with a storyboard checked against a JSON schema. Python draws ten consistent storybook scenes, and F F mpeg adds gentle camera movement. Gemini speaks the Amharic lines. The edit combines the voice, a ducked original score, and English subtitles in two aspect ratios.",
        "The hardest problem was the narration quota. The service returned a rate-limit error during a burst of requests. We added a bounded pause and cached each successful speech file. A later run continued from the completed lines and produced all ten takes.",
        "Here is the result of a real cache test. In a temporary copy of the storyboard, we changed only the narration for shot eight. Then we ran the narration stage again. One wave file changed and nine were reused. The timestamps and timing are saved in the cache audit.",
    )
    with TemporaryDirectory(prefix="sara-walkthrough-") as name:
        work = Path(name)
        clips = []
        for index, line in enumerate(explanations):
            png, wav, mp4 = (work / f"part_{index}.{ext}" for ext in ("png", "wav", "mp4"))
            screen(index, demo).save(png)
            if voiceover:
                wav.write_bytes(_synthesize(line, 2000 + index, stage="walkthrough"))
                with wave.open(str(wav)) as voice:
                    duration = voice.getnframes() / voice.getframerate() + 1.4
                audio = ["-i", str(wav), "-af", "apad"]
            else:
                duration = (13, 13, 17)[index]
                audio = ["-ss", str(index * 13), "-i", str(OUTPUTS / "score.wav"), "-af", "volume=0.35"]
            run_ffmpeg(["-loop", "1", "-i", str(png), *audio,
                        "-t", str(duration), "-r", "24", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", str(mp4)])
            clips.append(mp4)
        listing = work / "parts.txt"
        listing.write_text("\n".join(f"file '{clip.name}'" for clip in clips), encoding="utf-8")
        result = OUTPUTS / "walkthrough.mp4"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(listing),
                    "-c", "copy", "-movflags", "+faststart", str(result)])
        run_ffmpeg(["-xerror", "-i", str(result), "-map", "0:v", "-map", "0:a", "-f", "null", "-"])
        print(f"Walkthrough ready ({media_duration(result):.1f}s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voiceover", action="store_true", help="Synthesize optional English voiceover.")
    build(parser.parse_args().voiceover)
