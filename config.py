"""Project paths and the Gemini key. The key stays in .env and is never printed."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

STORYBOARD_PATH = ROOT / "storyboard.json"
SCHEMA_PATH = ROOT / "schema" / "storyboard.schema.json"
RUNS_PATH = ROOT / "runs.jsonl"

OUTPUTS = ROOT / "outputs"
KEYFRAMES = OUTPUTS / "keyframes"
NARRATION = OUTPUTS / "narration"
SHOTS = OUTPUTS / "shots"
CARDS = OUTPUTS / "cards"

FILM_16X9 = OUTPUTS / "film_16x9.mp4"
FILM_9X16 = OUTPUTS / "film_9x16.mp4"

WIDTH = 1280
HEIGHT = 720
FPS = 24

# Gemini 3.8 Flash TTS is on the free tier and speaks Amharic.
TTS_MODEL = "gemini-3.8-flash-tts"
TTS_VOICE = "Kore"
# Tried in order. On this key the image models currently report free-tier limit 0.
IMAGE_MODELS = ("gemini-2.5-flash-image", "gemini-3.1-flash-image")
MUSIC_MODEL = "lyria-3.5"

# Used when Gemini image quota is closed. Flux, prompted in English.
FALLBACK_IMAGE_MODEL = "flux"
POLLINATIONS_URL = "https://image.pollinations.ai/prompt/{prompt}"


def gemini_api_key() -> str:
    named = os.environ.get("GEMINI_API_KEY", "").strip()
    if named:
        return named
    env_path = ROOT / ".env"
    if not env_path.exists():
        raise RuntimeError("Missing .env. Add GEMINI_API_KEY=... or paste the key on the first line.")
    for line in env_path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        if "=" in text:
            key, value = text.split("=", 1)
            if key.strip() in {"GEMINI_API_KEY", "GOOGLE_API_KEY"} and value.strip():
                return value.strip().strip('"').strip("'")
            continue
        return text
    raise RuntimeError("No Gemini API key found in .env.")
