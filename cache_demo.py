"""Rebuild just shot 8's narration in an isolated copy and audit the cache."""
from pathlib import Path
from shutil import copy2, copytree
import tempfile
from time import perf_counter

import config
from pipeline import narration
from pipeline.common import sha256_text, write_json
from pipeline.validate import load_storyboard

with tempfile.TemporaryDirectory(prefix="sara-cache-") as folder:
    scratch = Path(folder)
    source = config.NARRATION
    audit = config.OUTPUTS / "cache_demo.json"
    config.STORYBOARD_PATH = scratch / "storyboard.json"
    copy2(config.ROOT / "storyboard.json", config.STORYBOARD_PATH)
    config.NARRATION = scratch / "narration"
    copytree(source, config.NARRATION)
    narration.MANIFEST = config.NARRATION / "manifest.json"
    narration.TIMING = scratch / "timing.json"
    board = load_storyboard()
    shot = next(shot for shot in board["shots"] if shot["id"] == 8)
    original = shot["narration"]
    shot["narration"] = "ወራት አለፉ። ትንሹ ችግኝ ትልቅ ዛፍ ሆነ።"
    write_json(config.STORYBOARD_PATH, board)
    before = {path.name: path.stat().st_mtime_ns for path in config.NARRATION.glob("*.wav")}
    start = perf_counter()
    narration.generate_narration(load_storyboard())
    seconds = perf_counter() - start
    after = {path.name: path.stat().st_mtime_ns for path in config.NARRATION.glob("*.wav")}
    changed = [name for name in sorted(before) if before[name] != after[name]]
    if changed != ["shot_08.wav"]:
        raise RuntimeError(f"Unexpected cache changes: {changed}")
    write_json(audit, {
        "original": original,
        "edited": shot["narration"],
        "rewritten": changed,
        "reused": sorted(set(before) - set(changed)),
        "seconds": round(seconds, 2),
        "edited_text_sha256": sha256_text(shot["narration"]),
    })
    print(f"Cache audit passed in {seconds:.2f}s: {changed}")
