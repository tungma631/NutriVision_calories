from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import UserAISetting
from .secret_store import unprotect_secret


def resolve_ai_credentials(db: Session, user_id: int) -> tuple[str, str]:
    row = db.scalar(select(UserAISetting).where(UserAISetting.user_id == user_id))
    if not row:
        return settings.gemini_api_key, settings.gemini_model
    try:
        api_key = unprotect_secret(row.encrypted_api_key)
    except (OSError, ValueError):
        api_key = ""
    return api_key, row.model_name or settings.gemini_model


def ai_key_configured(db: Session, user_id: int) -> bool:
    api_key, _ = resolve_ai_credentials(db, user_id)
    return bool(api_key)
