"""SQLite persistence for local, solo progress."""

from __future__ import annotations

import json
import sqlite3

from flask import Flask, current_app, g

LANGUAGES = ("en", "fr-CA")
DEFAULT_PROGRESS = {
    "language": "en",
    "checkpoint": None,
    "rescued": [],
    "openedDoors": [],
}


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.execute(
            "CREATE TABLE IF NOT EXISTS progress (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
    return g.db


def close_db(_exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)


def load_progress() -> dict:
    progress = dict(DEFAULT_PROGRESS)
    for key, value in get_db().execute("SELECT key, value FROM progress"):
        if key in progress:
            progress[key] = json.loads(value)
    return progress


def save_progress(updates: dict) -> dict:
    conn = get_db()
    with conn:
        for key, value in updates.items():
            conn.execute(
                "INSERT INTO progress (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, json.dumps(value)),
            )
    return load_progress()


def validate_progress(payload: object) -> tuple[dict, list[str]]:
    """Return (clean updates, errors). Unknown keys are rejected."""
    errors: list[str] = []
    if not isinstance(payload, dict):
        return {}, ["Body must be a JSON object."]

    clean: dict = {}
    for key, value in payload.items():
        if key == "language":
            if value not in LANGUAGES:
                errors.append(f"language must be one of {', '.join(LANGUAGES)}.")
            else:
                clean[key] = value
        elif key == "checkpoint":
            if value is None:
                clean[key] = None
            elif (
                isinstance(value, dict)
                and set(value) == {"x", "y"}
                and all(isinstance(value[k], (int, float)) and not isinstance(value[k], bool) for k in value)
            ):
                clean[key] = {"x": float(value["x"]), "y": float(value["y"])}
            else:
                errors.append("checkpoint must be null or {x: number, y: number}.")
        elif key in ("rescued", "openedDoors"):
            if isinstance(value, list) and all(isinstance(v, str) and 0 < len(v) <= 40 for v in value):
                clean[key] = sorted(set(value))
            else:
                errors.append(f"{key} must be a list of short strings.")
        else:
            errors.append(f"Unknown field: {key}.")
    return clean, errors
