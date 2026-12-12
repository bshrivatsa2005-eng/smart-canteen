"""Application configuration for Smart Canteen."""

import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    """Default configuration for local Windows development."""

    # Load secret key from environment; fallback is strictly for local dev only.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-local-secret-change-me")
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

    # Planned SQLite database path (database creation happens in Phase 4).
    DATABASE_PATH = os.path.join(BASE_DIR, "instance", "smart_canteen.db")
