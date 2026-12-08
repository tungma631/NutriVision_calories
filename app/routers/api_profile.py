from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import CurrentUser
from ..config import settings
from ..database import get_db
from ..models import AppSetting, UserAISetting, UserProfile, WeightLog
from ..services.ai_settings_service import resolve_ai_credentials
from ..services.gemini_service import test_ai_connection
from ..services.nutrition_service import calculate_targets
from ..services.secret_store import protect_secret

router = APIRouter(prefix="/api/profile", tags=["profile"])


class ProfileInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    age: int = Field(ge=10, le=100)
    gender: Literal["male", "female"]
    height_cm: float = Field(ge=100, le=250)
    weight_kg: float = Field(ge=25, le=300)
    target_weight_kg: float = Field(ge=25, le=300)
    activity_level: Literal["sedentary", "light", "moderate", "active"]
    goal_type: Literal["lose", "maintain", "gain"]


class WeightInput(BaseModel):
    weight_kg: float = Field(ge=25, le=300)


class AISettingsInput(BaseModel):
    api_key: str = Field(min_length=20, max_length=200)
    model_name: str = Field(default="gemini-3.5-flash-lite", min_length=3, max_length=80, pattern=r"^[A-Za-z0-9._-]+$")


def ai_settings_response(db: Session, user_id: int):
    api_key, model_name = resolve_ai_credentials(db, user_id)
    return {
        "configured": bool(api_key),
        "masked_key": f"••••{api_key[-4:]}" if api_key else "",
        "model_name": model_name,
    }


@router.get("")
def get_profile(user: CurrentUser, db: Session = Depends(get_db)):
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    targets = calculate_targets(profile.age, profile.gender, profile.height_cm, profile.weight_kg, profile.activity_level, profile.goal_type)
    return {"profile": profile, "targets": targets}


@router.put("")
def update_profile(payload: ProfileInput, user: CurrentUser, db: Session = Depends(get_db)):
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    for key, value in payload.model_dump().items():
        setattr(profile, key, value)
    targets = calculate_targets(payload.age, payload.gender, payload.height_cm, payload.weight_kg, payload.activity_level, payload.goal_type)
    for key in ("daily_kcal_target", "protein_target_g", "carbs_target_g", "fat_target_g"):
        setattr(profile, key, targets[key])
    db.commit(); db.refresh(profile)
    return {"profile": profile, "targets": targets}


@router.post("/weight")
def log_weight(payload: WeightInput, user: CurrentUser, db: Session = Depends(get_db)):
    weight_kg = payload.weight_kg
    entry = db.scalar(select(WeightLog).where(WeightLog.user_id == user.id, WeightLog.log_date == date.today()))
    if entry: entry.weight_kg = weight_kg
    else: entry = WeightLog(user_id=user.id, log_date=date.today(), weight_kg=weight_kg); db.add(entry)
    db.commit(); return {"ok": True, "weight_kg": weight_kg}


@router.get("/ai-settings")
def get_ai_settings(user: CurrentUser, db: Session = Depends(get_db)):
    return ai_settings_response(db, user.id)


@router.put("/ai-settings")
def set_ai_settings(payload: AISettingsInput, user: CurrentUser, db: Session = Depends(get_db)):
    row = db.scalar(select(UserAISetting).where(UserAISetting.user_id == user.id))
    if not row:
        row = UserAISetting(user_id=user.id)
        db.add(row)
    row.encrypted_api_key = protect_secret(payload.api_key.strip())
    row.model_name = payload.model_name.strip()
    db.commit()
    return ai_settings_response(db, user.id)


@router.delete("/ai-settings")
def clear_ai_settings(user: CurrentUser, db: Session = Depends(get_db)):
    row = db.scalar(select(UserAISetting).where(UserAISetting.user_id == user.id))
    if not row:
        row = UserAISetting(user_id=user.id)
        db.add(row)
    row.encrypted_api_key = ""
    row.model_name = settings.gemini_model
    db.commit()
    return ai_settings_response(db, user.id)


@router.post("/ai-settings/test")
def test_saved_ai_settings(user: CurrentUser, db: Session = Depends(get_db)):
    ok, message = test_ai_connection(db, user.id)
    if not ok:
        raise HTTPException(status_code=400, detail=message)
    return {"ok": True, "message": message}


@router.get("/mode")
def get_mode(user: CurrentUser, db: Session = Depends(get_db)):
    setting = db.get(AppSetting, "demo_mode")
    return {"demo_mode": setting.value == "true"}


class ModeInput(BaseModel):
    demo_mode: bool


@router.put("/mode")
def set_mode(payload: ModeInput, user: CurrentUser, db: Session = Depends(get_db)):
    setting = db.get(AppSetting, "demo_mode") or AppSetting(key="demo_mode", value="true")
    setting.value = str(payload.demo_mode).lower(); db.add(setting); db.commit()
    return {"demo_mode": payload.demo_mode}
