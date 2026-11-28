"""Logging, hashing, Gemini calls, and ffmpeg. Secrets are never written to the log."""

from __future__ import annotations

import hashlib
import json
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import imageio_ffmpeg

import config

_log_lock = threading.Lock()
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def log_call(
    *,
    stage: str,
    model: str,
    parameters: dict,
    seed: int | None,
    latency_ms: float,
    cost_usd: float,
    status: str,
    output: str = "",
    error: str = "",
) -> None:
    row = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stage": stage,
        "model": model,
        "parameters": parameters,
        "seed": seed,
        "latency_ms": round(latency_ms, 1),
        "cost_usd": cost_usd,
        "status": status,
        "output": output,
        "error": error[:500],
    }
    line = json.dumps(row, ensure_ascii=False)
    with _log_lock:
        with config.RUNS_PATH.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")


def gemini_generate(model: str, body: dict, stage: str, seed: int | None, timeout: int = 180) -> dict:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )
    payload = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "x-goog-api-key": config.gemini_api_key()},
    )
    parameters = {"timeout": timeout, "generation": body.get("generationConfig", {})}
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        latency = (time.perf_counter() - started) * 1000
        log_call(
            stage=stage,
            model=model,
            parameters=parameters,
            seed=seed,
            latency_ms=latency,
            cost_usd=0,
            status="error",
            error=f"HTTP {exc.code}: {detail}",
        )
        raise RuntimeError(f"{model} HTTP {exc.code}: {detail[:400]}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        log_call(stage=stage, model=model, parameters=parameters, seed=seed,
                 latency_ms=(time.perf_counter() - started) * 1000, cost_usd=0,
                 status="error", error=type(exc).__name__)
        raise RuntimeError(f"{model} connection failed: {exc}") from exc
    latency = (time.perf_counter() - started) * 1000
    log_call(
        stage=stage,
        model=model,
        parameters=parameters,
        seed=seed,
        latency_ms=latency,
        cost_usd=0,
        status="ok",
    )
    return data


def first_inline(data: dict) -> tuple[str, bytes]:
    import base64

    parts = data["candidates"][0]["content"]["parts"]
    for part in parts:
        inline = part.get("inlineData") or part.get("inline_data")
        if inline and inline.get("data"):
            return inline.get("mimeType") or inline.get("mime_type") or "", base64.b64decode(inline["data"])
    raise RuntimeError("Gemini response did not include media bytes.")


def download(url: str, timeout: int = 180) -> tuple[bytes, float]:
    request = urllib.request.Request(url, headers={"User-Agent": "ai-film-pipeline/1.0"})
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = response.read()
    return data, (time.perf_counter() - started) * 1000


def pollinations_image(prompt: str, seed: int, width: int = 1280, height: int = 768) -> bytes:
    query = urllib.parse.urlencode(
        {
            "width": width,
            "height": height,
            "seed": seed,
            "model": config.FALLBACK_IMAGE_MODEL,
            "nologo": "true",
            "enhance": "false",
            "nofeed": "true",
        }
    )
    url = config.POLLINATIONS_URL.format(prompt=urllib.parse.quote(prompt)) + "?" + query
    last_error = "unknown"
    for attempt in range(1, 4):
        try:
            data, latency = download(url)
        except Exception as exc:
            last_error = str(exc)
            log_call(
                stage="keyframes",
                model=config.FALLBACK_IMAGE_MODEL,
                parameters={"seed": seed, "attempt": attempt, "width": width, "height": height},
                seed=seed,
                latency_ms=0,
                cost_usd=0,
                status="error",
                error=last_error,
            )
            time.sleep(2 * attempt)
            continue
        if data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n":
            log_call(
                stage="keyframes",
                model=config.FALLBACK_IMAGE_MODEL,
                parameters={"seed": seed, "attempt": attempt, "width": width, "height": height},
                seed=seed,
                latency_ms=latency,
                cost_usd=0,
                status="ok",
                output=f"{len(data)} bytes",
            )
            return data
        last_error = f"not an image ({len(data)} bytes)"
        log_call(
            stage="keyframes",
            model=config.FALLBACK_IMAGE_MODEL,
            parameters={"seed": seed, "attempt": attempt},
            seed=seed,
            latency_ms=latency,
            cost_usd=0,
            status="error",
            error=last_error,
        )
        time.sleep(2 * attempt)
    raise RuntimeError(f"Flux image failed for seed {seed}: {last_error}")


def run_ffmpeg(args: list[str]) -> None:
    command = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *args]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {completed.stderr[-1200:]}")


def media_duration(path: Path) -> float:
    completed = subprocess.run(
        [FFMPEG, "-i", str(path), "-hide_banner"],
        capture_output=True,
        text=True,
    )
    text = completed.stderr
    marker = "Duration: "
    if marker not in text:
        raise RuntimeError(f"Could not read duration of {path}")
    stamp = text.split(marker, 1)[1].split(",", 1)[0].strip()
    hours, minutes, seconds = stamp.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
