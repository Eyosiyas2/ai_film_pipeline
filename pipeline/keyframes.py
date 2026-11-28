"""Character sheet and one keyframe per shot.

Gemini image models are tried once. On this key they report a free-tier limit
of zero, so the stage continues with Flux through Pollinations and caches by
the hash of the prompt and seed.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image

import config
from pipeline.common import first_inline, gemini_generate, pollinations_image, read_json, sha256_text, write_json

MANIFEST = config.KEYFRAMES / "manifest.json"
_gemini_blocked = False


def _prompt(board: dict, scene_prompt: str) -> str:
    return (
        f"{board['style_block']} {board['character_prompt']} "
        f"{scene_prompt} Keep Sara's face, braids, yellow dress, and backpack consistent."
    )


def _save_image(raw: bytes, path: Path) -> None:
    image = Image.open(BytesIO(raw)).convert("RGB")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG")


def _gemini_image(prompt: str, seed: int) -> bytes | None:
    global _gemini_blocked
    if _gemini_blocked:
        return None
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "seed": seed,
            "imageConfig": {"aspectRatio": "16:9"},
        },
    }
    for model in config.IMAGE_MODELS:
        try:
            data = gemini_generate(model, body, stage="keyframes", seed=seed, timeout=120)
            _mime, raw = first_inline(data)
            return raw
        except RuntimeError as exc:
            message = str(exc)
            if "HTTP 429" in message or "limit: 0" in message:
                _gemini_blocked = True
                print(f"  Gemini image quota closed ({model}). Using Flux for the remaining stills.")
                return None
            print(f"  {model} failed: {message[:180]}")
    return None


def _ensure(name: str, prompt: str, seed: int, manifest: dict) -> Path:
    path = config.KEYFRAMES / name
    digest = sha256_text(f"{prompt}|{seed}")
    if path.exists() and path.stat().st_size > 20_000 and manifest.get(name) == digest:
        print(f"  cached {name}")
        return path
    print(f"  generating {name}")
    raw = _gemini_image(prompt, seed)
    if raw is None:
        raw = pollinations_image(prompt, seed)
    _save_image(raw, path)
    manifest[name] = digest
    write_json(MANIFEST, manifest)
    return path


def generate_keyframes(board: dict) -> dict[int, Path]:
    config.KEYFRAMES.mkdir(parents=True, exist_ok=True)
    manifest = read_json(MANIFEST)
    _ensure(
        "character_sara.png",
        _prompt(board, "Full body character reference, standing, facing the camera, simple village background."),
        int(board.get("character_seed", 1000)),
        manifest,
    )
    paths: dict[int, Path] = {}
    for shot in board["shots"]:
        name = f"shot_{int(shot['id']):02d}.png"
        paths[int(shot["id"])] = _ensure(name, _prompt(board, shot["image_prompt"]), int(shot["seed"]), manifest)
    print(f"Keyframes ready: {len(paths)} shots plus the character sheet.")
    return paths
