"""Synthesize three original underscore arrangements."""

from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

import config
from pipeline.common import sha256_text

SCORE = config.OUTPUTS / "score.wav"
SCORE_META = config.OUTPUTS / "score.sha256"


def _write_wav(path: Path, samples: np.ndarray, rate: int = 44100) -> None:
    stereo = np.clip(samples, -1, 1)
    if stereo.ndim == 1:
        stereo = np.column_stack([stereo, stereo])
    pcm = (stereo * 32767).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())


def compose_score(duration: float, rate: int = 44100, variant: int = 0, reprise_at: float = 52) -> np.ndarray:
    """A quiet D-major bed: pad, kalimba-like notes, and a soft pulse."""
    count = int(duration * rate)
    time_axis = np.arange(count) / rate
    pad = np.zeros(count)
    for freq, gain in ((146.83, 0.16), (220.00, 0.10), (293.66, 0.07), (369.99, 0.04)):
        pad += gain * np.sin(2 * math.pi * freq * time_axis)
    pad *= 0.5 + 0.5 * np.sin(2 * math.pi * 0.05 * time_axis)

    melodies = (
        [293.66, 329.63, 369.99, 440.00, 369.99, 329.63, 293.66, 246.94],
        [293.66, 440.00, 369.99, 329.63, 246.94, 293.66],
        [369.99, 329.63, 293.66, 246.94, 293.66, 440.00],
    )
    melody = melodies[variant]
    pluck = np.zeros(count)
    step = int(rate * (0.85, 0.72, 1.05)[variant])
    for index in range(0, count, step):
        freq = melody[(index // step) % len(melody)]
        if index / rate >= reprise_at and (index // step) % 2 == 0:
            freq *= 2
        length = min(int(rate * 0.8), count - index)
        local = np.arange(length) / rate
        envelope = np.exp(-3.4 * local) * np.minimum(1, local / 0.015)
        pluck[index : index + length] += 0.22 * np.sin(2 * math.pi * freq * local) * envelope
        pluck[index : index + length] += 0.08 * np.sin(2 * math.pi * freq * 2 * local) * envelope

    pulse = (0.5 + 0.5 * np.sin(2 * math.pi * 1.27 * time_axis)) ** 8
    shaker = pulse * 0.015 * np.sin(2 * math.pi * 1800 * time_axis)

    mix = pad + pluck + shaker
    fade_in = min(count, int(rate * 1.5))
    fade_out = min(count, int(rate * 2.5))
    mix[:fade_in] *= np.linspace(0, 1, fade_in)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)
    peak = np.max(np.abs(mix)) or 1
    return (mix / peak) * 0.35


def generate_music(board: dict, duration: float) -> Path:
    reprise_at = board["title_card_seconds"]
    for shot in board["shots"]:
        if shot.get("music_cue") == "Gentle reprise":
            break
        reprise_at += shot["duration_seconds"]
    digest = sha256_text(f"{duration:.3f}|{reprise_at}|composed-v2")
    alternatives = [config.OUTPUTS / "score_alt_a.wav", config.OUTPUTS / "score_alt_b.wav"]
    if all(path.exists() for path in [SCORE, SCORE_META, *alternatives]):
        if SCORE_META.read_text(encoding="utf-8") == digest:
            print("  cached score")
            return SCORE
    for variant, destination in enumerate([SCORE, *alternatives]):
        _write_wav(destination, compose_score(duration, variant=variant, reprise_at=reprise_at))
    SCORE_META.write_text(digest, encoding="utf-8")
    return SCORE
