from pathlib import Path
import os

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


class Settings:
    ROOT_DIR = ROOT_DIR
    app_name = "NutriVision AI"
    database_url = os.getenv("DATABASE_URL", f"sqlite:///{(ROOT_DIR / 'data' / 'nutrivision.db').as_posix()}")
    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
    demo_mode_default = os.getenv("DEMO_MODE", "true").lower() in {"1", "true", "yes", "on"}
    upload_dir = ROOT_DIR / "app" / "static" / "uploads"
    max_upload_bytes = 5 * 1024 * 1024


settings = Settings()
