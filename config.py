"""
config.py
---------
Central configuration for ArenaMind.

All environment-driven settings live here so the rest of the codebase never
touches os.environ directly. Import `settings` anywhere you need a config
value.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv is optional; if it's missing we just rely on real env vars
    pass

BASE_DIR = Path(__file__).resolve().parent


def _get_bool(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    # --- App metadata ---
    APP_NAME: str = "ArenaMind"
    APP_TAGLINE: str = "AI-Powered Smart Stadium Assistant — FIFA World Cup 2026"
    VERSION: str = "1.0.0"

    # --- Paths ---
    BASE_DIR: Path = BASE_DIR
    DATA_DIR: Path = BASE_DIR / "data"
    REPORTS_DIR: Path = BASE_DIR / "reports"
    STATIC_DIR: Path = BASE_DIR / "static"
    ASSETS_DIR: Path = BASE_DIR / "assets"
    DB_PATH: str = str(BASE_DIR / "data" / "arenamind.db")

    # --- Gemini / Generative AI ---
    GEMINI_API_KEY: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    GEMINI_MODEL: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))

    # --- Voice ---
    ELEVENLABS_API_KEY: str = field(default_factory=lambda: os.getenv("ELEVENLABS_API_KEY", ""))
    USE_ELEVENLABS: bool = field(default_factory=lambda: _get_bool("USE_ELEVENLABS", False))

    # --- Auth ---
    SECRET_KEY: str = field(default_factory=lambda: os.getenv("SECRET_KEY", "arenamind-dev-secret-change-me"))
    SESSION_HOURS: int = 12

    # --- Crowd intelligence ---
    USE_YOLO: bool = field(default_factory=lambda: _get_bool("USE_YOLO", False))
    YOLO_WEIGHTS: str = field(default_factory=lambda: os.getenv("YOLO_WEIGHTS", "yolov8n.pt"))
    STADIUM_CAPACITY: int = field(default_factory=lambda: int(os.getenv("STADIUM_CAPACITY", "80000")))

    # --- FastAPI backend ---
    API_HOST: str = field(default_factory=lambda: os.getenv("API_HOST", "0.0.0.0"))
    API_PORT: int = field(default_factory=lambda: int(os.getenv("API_PORT", "8000")))

    # --- Languages supported by the multilingual assistant ---
    SUPPORTED_LANGUAGES: dict = field(default_factory=lambda: {
        "English": "en",
        "Hindi": "hi",
        "Spanish": "es",
        "French": "fr",
        "Arabic": "ar",
    })

    LOG_LEVEL: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))


settings = Settings()

# Ensure required directories exist at import time
for _d in (settings.DATA_DIR, settings.REPORTS_DIR, settings.STATIC_DIR, settings.ASSETS_DIR):
    _d.mkdir(parents=True, exist_ok=True)
