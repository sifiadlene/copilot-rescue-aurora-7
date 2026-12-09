"""Flask application for the GitHub Copilot space-station rescue lab."""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask

ROOT = Path(__file__).resolve().parent.parent


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_path=str(ROOT / "instance"))
    app.config.update(
        DATABASE=os.environ.get("LAB_DB", str(ROOT / "instance" / "lab.sqlite3")),
        SYSTEMS_DIR=os.environ.get("LAB_SYSTEMS_DIR", str(ROOT / "station" / "systems")),
        SYSTEM_TIMEOUT_SECONDS=2.0,
    )
    if config:
        app.config.update(config)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)

    from . import db, routes

    db.init_app(app)
    app.register_blueprint(routes.bp)
    return app
