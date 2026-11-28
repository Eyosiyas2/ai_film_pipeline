"""Validate the storyboard contract before spending time on media generation."""
from __future__ import annotations

import json

from jsonschema import Draft202012Validator

import config


def load_storyboard() -> dict:
    board = json.loads(config.STORYBOARD_PATH.read_text(encoding="utf-8"))
    schema = json.loads(config.SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = [
        f"{error.json_path}: {error.message}"
        for error in validator.iter_errors(board)
    ]
    if not errors:
        ids = [shot["id"] for shot in board["shots"]]
        if len(set(ids)) != len(ids):
            errors.append("Shot IDs must be unique.")
    if errors:
        raise SystemExit("storyboard.json is invalid:\n- " + "\n- ".join(errors))
    return board
