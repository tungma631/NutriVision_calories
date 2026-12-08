from datetime import date, timedelta
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..auth import CurrentUser
from ..database import get_db
from ..models import AppSetting, Meal, MealItem, MealPlan, UserProfile
from ..services.gemini_service import suggest_meal_plan

router = APIRouter(prefix="/api/planner", tags=["planner"])


def serialize(plan):
    return {"id": plan.id, "plan_date": plan.plan_date.isoformat(), "meal_type": plan.meal_type, "food_name": plan.food_name,
            "planned_grams": plan.planned_grams, "planned_kcal": plan.planned_kcal, "protein_g": plan.protein_g,
            "carbs_g": plan.carbs_g, "fat_g": plan.fat_g, "is_completed": plan.is_completed}


@router.get("")
def get_plan(user: CurrentUser, start_date: date | None = None, days: int = 7, db: Session = Depends(get_db)):
    start = start_date or (date.today() - timedelta(days=date.today().weekday()))
    plans = db.scalars(select(MealPlan).where(MealPlan.user_id == user.id, MealPlan.plan_date.between(start, start+timedelta(days=days-1))).order_by(MealPlan.plan_date, MealPlan.meal_type)).all()
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    month_start = start.replace(day=1)
    next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
    logged_rows = db.execute(select(Meal.meal_date, func.sum(Meal.total_kcal)).where(Meal.user_id == user.id, Meal.meal_date >= month_start, Meal.meal_date < next_month).group_by(Meal.meal_date)).all()
    return {"start_date": start.isoformat(), "daily_target": profile.daily_kcal_target, "plans": [serialize(p) for p in plans],
            "month": month_start.strftime("%Y-%m"), "month_totals": {row[0].isoformat(): round(row[1], 1) for row in logged_rows}}


class SuggestInput(BaseModel):
    start_date: date | None = None
    language: Literal["en", "vi"] = "en"


@router.post("/suggest")
def suggest(payload: SuggestInput, user: CurrentUser, db: Session = Depends(get_db)):
    start = payload.start_date or (date.today() - timedelta(days=date.today().weekday()))
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    setting = db.get(AppSetting, "demo_mode")
    suggestions, used_demo = suggest_meal_plan(db, user.id, profile.daily_kcal_target, start,
        setting.value == "true" if setting else True, payload.language)
    existing = db.scalars(select(MealPlan).where(MealPlan.user_id == user.id, MealPlan.plan_date.between(start, start+timedelta(days=6)))).all()
    for row in existing: db.delete(row)
    for item in suggestions:
        db.add(MealPlan(user_id=user.id, plan_date=start + timedelta(days=max(0, min(6, int(item.get("day_offset", 0))))),
            meal_type=item.get("meal_type", "lunch"), food_name=item.get("food_name", "Balanced meal"),
            planned_grams=max(1, min(5000, float(item.get("planned_grams", 350)))),
            planned_kcal=max(1, float(item.get("planned_kcal", 500))), protein_g=max(0, float(item.get("protein_g", 0))),
            carbs_g=max(0, float(item.get("carbs_g", 0))), fat_g=max(0, float(item.get("fat_g", 0)))))
    db.commit()
    result = get_plan(user, start, 7, db)
    result["demo_mode"] = used_demo
    result["language"] = payload.language
    return result


class CopyDayInput(BaseModel):
    source_date: date
    target_date: date


@router.post("/copy-day")
def copy_day(payload: CopyDayInput, user: CurrentUser, db: Session = Depends(get_db)):
    if payload.source_date == payload.target_date:
        raise HTTPException(400, "Source and target dates must be different")
    source = db.scalars(select(MealPlan).where(MealPlan.user_id == user.id, MealPlan.plan_date == payload.source_date)).all()
    if not source:
        raise HTTPException(404, "No planned meals found on the source date")
    existing = db.scalars(select(MealPlan).where(MealPlan.user_id == user.id, MealPlan.plan_date == payload.target_date)).all()
    for row in existing:
        db.delete(row)
    for item in source:
        db.add(MealPlan(user_id=user.id, plan_date=payload.target_date, meal_type=item.meal_type, food_name=item.food_name,
            ref_id=item.ref_id, planned_grams=item.planned_grams, planned_kcal=item.planned_kcal,
            protein_g=item.protein_g, carbs_g=item.carbs_g, fat_g=item.fat_g, is_completed=False))
    db.commit()
    return {"ok": True, "copied": len(source), "source_date": payload.source_date, "target_date": payload.target_date}


@router.post("/{plan_id}/eat")
def mark_eaten(plan_id: int, user: CurrentUser, db: Session = Depends(get_db)):
    plan = db.scalar(select(MealPlan).where(MealPlan.id == plan_id, MealPlan.user_id == user.id))
    if not plan: raise HTTPException(404, "Plan item not found")
    if plan.is_completed: return {"ok": True, "plan": serialize(plan)}
    meal = Meal(user_id=user.id, meal_date=plan.plan_date, meal_type=plan.meal_type, note="Created from meal plan", total_kcal=plan.planned_kcal, total_protein=plan.protein_g, total_carbs=plan.carbs_g, total_fat=plan.fat_g)
    meal.items.append(MealItem(food_name=plan.food_name, ref_id=plan.ref_id, portion_grams=plan.planned_grams, unit_label="planned serving", estimated_kcal=plan.planned_kcal, protein_g=plan.protein_g, carbs_g=plan.carbs_g, fat_g=plan.fat_g, source_type="DB_MATCH", confidence=1))
    plan.is_completed = True; db.add(meal); db.commit()
    return {"ok": True, "meal_id": meal.id, "plan": serialize(plan)}
