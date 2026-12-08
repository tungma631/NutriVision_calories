from pathlib import Path
import os
import sys

from dotenv import load_dotenv

SOURCE_ROOT = Path(__file__).resolve().parent.parent
FROZEN = bool(getattr(sys, "frozen", False))
ASSET_ROOT = Path(getattr(sys, "_MEIPASS", SOURCE_ROOT))
RUNTIME_OVERRIDE = os.getenv("NUTRIVISION_DATA_DIR", "").strip()
RUNTIME_ROOT = (
    Path(RUNTIME_OVERRIDE).expanduser().resolve()
    if RUNTIME_OVERRIDE
    else (Path(sys.executable).resolve().parent / "NutriVision_Data" if FROZEN else SOURCE_ROOT)
)
load_dotenv(RUNTIME_ROOT / ".env")


class Settings:
    ROOT_DIR = ASSET_ROOT
    runtime_dir = RUNTIME_ROOT
    frozen = FROZEN
    app_name = "NutriVision AI"
    database_url = os.getenv("DATABASE_URL", f"sqlite:///{(RUNTIME_ROOT / 'data' / 'nutrivision.db').as_posix()}")
    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    demo_mode_default = os.getenv("DEMO_MODE", "true").lower() in {"1", "true", "yes", "on"}
    upload_dir = RUNTIME_ROOT / "uploads" if FROZEN else ASSET_ROOT / "app" / "static" / "uploads"
    upload_url = "/uploads"
    max_upload_bytes = 5 * 1024 * 1024
    session_secret = os.getenv("SESSION_SECRET", "nutrivision-local-development-secret").strip()
    session_https_only = os.getenv("SESSION_HTTPS_ONLY", "false").lower() in {"1", "true", "yes", "on"}


settings = Settings()
