"""Application factory for the Vehicle Maintenance Tracker."""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask

from .repository import VehicleRepository
from .routes import register_routes


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE = PROJECT_ROOT / "instance" / "vehicles.db"
DEFAULT_SEED_FILE = PROJECT_ROOT / "data" / "seed_data.json"


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure a Flask application instance."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("VEHICLE_TRACKER_SECRET", "development-only-key"),
        DATABASE_PATH=str(DEFAULT_DATABASE),
        SEED_PATH=str(DEFAULT_SEED_FILE),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    repository = VehicleRepository(
        database_path=app.config["DATABASE_PATH"],
        seed_path=app.config["SEED_PATH"],
    )
    repository.initialize()
    app.extensions["vehicle_repository"] = repository

    register_routes(app)
    return app

