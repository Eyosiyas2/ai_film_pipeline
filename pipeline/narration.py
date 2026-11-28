"""Amharic narration, one take per shot, from Gemini 3.8 Flash TTS."""

from __future__ import annotations

import io
import time
import wave
from pathlib import Path

import config
from pipeline.common import first_inline, gemini_generate, read_json, sha256_text, write_json

MANIFEST = config.NARRATION / "manifest.json"
TIMING = config.OUTPUTS / "timing.json"


def _wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate())


def _synthesize(text: str, seed: int, stage: str = "narration") -> bytes:
    body = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": text}],
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": config.TTS_VOICE}}},
        },
    }
    last_error = "unknown"
    for attempt in range(4):
        try:
            data = gemini_generate(config.TTS_MODEL, body, stage=stage, seed=seed, timeout=120)
            mime, raw = first_inline(data)
            if raw.startswith(b"RIFF"):
                return raw
            if "pcm" not in mime.lower() and "l16" not in mime.lower():
                raise RuntimeError(f"Unexpected TTS format: {mime}")
            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as wav:
                wav.setparams((1, 2, 24000, 0, "NONE", ""))
                wav.writeframes(raw)
            return buffer.getvalue()
        except RuntimeError as exc:
            last_error = str(exc)
            if "HTTP 429" in last_error and attempt < 3:
                delay = 25
                print(f"  TTS quota reached. Retrying in {delay}s.")
                time.sleep(delay)
                continue
            break
    raise RuntimeError(last_error)


def _fit_lengths(board: dict, audio_seconds: dict[int, float]) -> list[dict]:
    title = float(board.get("title_card_seconds", 3))
    end = float(board.get("end_card_seconds", 3.5))
    rows = []
    for shot in board["shots"]:
        shot_id = int(shot["id"])
        spoken = audio_seconds[shot_id]
        length = max(float(shot["duration_seconds"]), spoken + 0.45)
        rows.append({"id": shot_id, "audio_seconds": round(spoken, 3), "seconds": round(length, 3)})
    total = title + end + sum(row["seconds"] for row in rows)
    if total < 60:
        extra = (60 - total) / len(rows)
        for row in rows:
            row["seconds"] = round(row["seconds"] + extra, 3)
    elif total > 89:
        overflow = total - 88
        for row in rows:
            spare = row["seconds"] - (audio_seconds[row["id"]] + 0.3)
            if spare > 0 and overflow > 0:
                cut = min(spare, overflow)
                row["seconds"] = round(row["seconds"] - cut, 3)
                overflow -= cut
    return rows


def generate_narration(board: dict) -> dict:
    config.NARRATION.mkdir(parents=True, exist_ok=True)
    manifest = read_json(MANIFEST)
    audio_seconds: dict[int, float] = {}
    for shot in board["shots"]:
        shot_id = int(shot["id"])
        path = config.NARRATION / f"shot_{shot_id:02d}.wav"
        digest = sha256_text(f"{shot['narration']}|{config.TTS_MODEL}|{config.TTS_VOICE}")
        if path.exists() and manifest.get(path.name) == digest:
            print(f"  cached narration {shot_id}")
        else:
            print(f"  speaking shot {shot_id}")
            path.write_bytes(_synthesize(shot["narration"], int(shot["seed"])))
            manifest[path.name] = digest
            write_json(MANIFEST, manifest)
        audio_seconds[shot_id] = _wav_seconds(path)
    rows = _fit_lengths(board, audio_seconds)
    timing = {
        "title_seconds": float(board.get("title_card_seconds", 3)),
        "end_seconds": float(board.get("end_card_seconds", 3.5)),
        "shots": rows,
    }
    timing["total_seconds"] = round(
        timing["title_seconds"] + timing["end_seconds"] + sum(row["seconds"] for row in rows),
        3,
    )
    write_json(TIMING, timing)
    print(f"Narration ready. Planned film length: {timing['total_seconds']:.1f}s")
    return timing
