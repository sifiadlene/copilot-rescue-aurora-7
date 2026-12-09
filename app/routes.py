"""HTTP routes. No route runs commands or accepts file paths."""

from __future__ import annotations

import json
import sqlite3

from flask import Blueprint, current_app, jsonify, render_template, request

from . import bridge, db

bp = Blueprint("lab", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/api/progress")
def get_progress():
    try:
        return jsonify(db.load_progress())
    except sqlite3.Error as exc:
        return jsonify({"error": "storage_unavailable", "message": str(exc)}), 503


@bp.put("/api/progress")
def put_progress():
    payload = request.get_json(silent=True)
    updates, errors = db.validate_progress(payload)
    if errors:
        return jsonify({"error": "invalid_progress", "messages": errors}), 400
    try:
        return jsonify(db.save_progress(updates))
    except sqlite3.Error as exc:
        return jsonify({"error": "storage_unavailable", "message": str(exc)}), 503


@bp.delete("/api/progress")
def reset_progress():
    conn = db.get_db()
    with conn:
        conn.execute("DELETE FROM progress")
    return jsonify(db.load_progress())


@bp.get("/api/missions")
def missions():
    manifest = (bridge.ROOT / "missions" / "manifest.json").read_text(encoding="utf-8")
    return jsonify(json.loads(manifest))


@bp.get("/api/systems/<name>/status")
def system_status(name: str):
    if name not in bridge.SYSTEMS:
        return jsonify({"error": "unknown_system"}), 404
    status = bridge.system_status(
        name,
        current_app.config["SYSTEMS_DIR"],
        current_app.config["SYSTEM_TIMEOUT_SECONDS"],
    )
    return jsonify(status)
