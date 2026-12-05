from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AppSetting, UserProfile, WeightLog
from ..services.nutrition_service import calculate_targets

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


@router.get("")
def get_profile(db: Session = Depends(get_db)):
    profile = db.get(UserProfile, 1)
    targets = calculate_targets(profile.age, profile.gender, profile.height_cm, profile.weight_kg, profile.activity_level, profile.goal_type)
    return {"profile": profile, "targets": targets}


@router.put("")
def update_profile(payload: ProfileInput, db: Session = Depends(get_db)):
    profile = db.get(UserProfile, 1)
    for key, value in payload.model_dump().items():
        setattr(profile, key, value)
    targets = calculate_targets(payload.age, payload.gender, payload.height_cm, payload.weight_kg, payload.activity_level, payload.goal_type)
    for key in ("daily_kcal_target", "protein_target_g", "carbs_target_g", "fat_target_g"):
        setattr(profile, key, targets[key])
    db.commit(); db.refresh(profile)
    return {"profile": profile, "targets": targets}


@router.post("/weight")
def log_weight(payload: WeightInput, db: Session = Depends(get_db)):
    weight_kg = payload.weight_kg
    entry = db.scalar(select(WeightLog).where(WeightLog.log_date == date.today()))
    if entry: entry.weight_kg = weight_kg
    else: entry = WeightLog(log_date=date.today(), weight_kg=weight_kg); db.add(entry)
    db.commit(); return {"ok": True, "weight_kg": weight_kg}


@router.get("/mode")
def get_mode(db: Session = Depends(get_db)):
    setting = db.get(AppSetting, "demo_mode")
    return {"demo_mode": setting.value == "true"}


class ModeInput(BaseModel):
    demo_mode: bool


@router.put("/mode")
def set_mode(payload: ModeInput, db: Session = Depends(get_db)):
    setting = db.get(AppSetting, "demo_mode") or AppSetting(key="demo_mode", value="true")
    setting.value = str(payload.demo_mode).lower(); db.add(setting); db.commit()
    return {"demo_mode": payload.demo_mode}
