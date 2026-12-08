from datetime import date, datetime, timedelta
from io import BytesIO
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from PIL import Image
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from ..auth import CurrentUser
from ..config import settings
from ..database import get_db
from ..models import AppSetting, Meal, MealItem, NutritionReference, UserProfile, WeightLog
from ..services.export_service import meals_to_csv
from ..services.gemini_service import analyze_image
from ..services.nutrition_service import calculate_item, find_reference

router = APIRouter(prefix="/api/meals", tags=["meals"])
ALLOWED = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


class ItemInput(BaseModel):
    food_name: str = Field(min_length=1, max_length=120)
    ref_id: int | None = None
    portion_grams: float = Field(gt=0, le=5000)
    unit_label: str = Field(default="serving", max_length=50)
    confidence: float = Field(default=.85, ge=0, le=1)
    source_type: Literal["DB_MATCH", "AI_FALLBACK"] = "DB_MATCH"
    per_100g: dict[str, float] | None = None


class MealInput(BaseModel):
    meal_date: date
    meal_type: Literal["breakfast", "lunch", "dinner", "snack"]
    image_path: str | None = None
    note: str = Field(default="", max_length=500)
    items: list[ItemInput] = Field(min_length=1)


def serialize(meal: Meal):
    return {
        "id": meal.id, "meal_date": meal.meal_date.isoformat(), "meal_type": meal.meal_type,
        "image_path": meal.image_path, "note": meal.note, "total_kcal": meal.total_kcal,
        "total_protein": meal.total_protein, "total_carbs": meal.total_carbs, "total_fat": meal.total_fat,
        "created_at": meal.created_at.isoformat(), "items": [
            {"id": i.id, "food_name": i.food_name, "ref_id": i.ref_id, "portion_grams": i.portion_grams,
             "unit_label": i.unit_label, "estimated_kcal": i.estimated_kcal, "protein_g": i.protein_g,
             "carbs_g": i.carbs_g, "fat_g": i.fat_g, "source_type": i.source_type, "confidence": i.confidence}
            for i in meal.items
        ]
    }


def build_meal(payload: MealInput, db: Session, user_id: int, existing: Meal | None = None):
    meal = existing or Meal(user_id=user_id)
    meal.meal_date, meal.meal_type, meal.note = payload.meal_date, payload.meal_type, payload.note
    meal.image_path = payload.image_path or meal.image_path
    if existing: meal.items.clear()
    totals = {"kcal": 0, "protein": 0, "carbs": 0, "fat": 0}
    for raw in payload.items:
        ref = db.get(NutritionReference, raw.ref_id) if raw.ref_id else find_reference(db, raw.food_name)
        nutrition = calculate_item(ref, raw.portion_grams, raw.per_100g)
        item = MealItem(food_name=raw.food_name, ref_id=ref.id if ref else None,
            portion_grams=raw.portion_grams, unit_label=raw.unit_label, estimated_kcal=nutrition["kcal"],
            protein_g=nutrition["protein"], carbs_g=nutrition["carbs"], fat_g=nutrition["fat"],
            source_type="DB_MATCH" if ref else "AI_FALLBACK", confidence=raw.confidence)
        meal.items.append(item)
        for key in totals: totals[key] += nutrition[key]
    meal.total_kcal, meal.total_protein = round(totals["kcal"], 1), round(totals["protein"], 1)
    meal.total_carbs, meal.total_fat = round(totals["carbs"], 1), round(totals["fat"], 1)
    db.add(meal); db.commit(); db.refresh(meal)
    return meal


@router.post("/analyze")
async def analyze(user: CurrentUser, file: UploadFile = File(...), portion_hint: str = Form(""),
                  meal_type: Literal["breakfast", "lunch", "dinner", "snack"] = Form("lunch"),
                  meal_date: date | None = Form(None), demo_mode: bool | None = Form(None),
                  language: Literal["en", "vi"] = Form("en"),
                  db: Session = Depends(get_db)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED: raise HTTPException(400, "Unsupported image type. Use JPG, PNG, or WEBP.")
    data = await file.read()
    if not data: raise HTTPException(400, "The uploaded image is empty.")
    if len(data) > settings.max_upload_bytes: raise HTTPException(400, "Image exceeds the 5 MB limit.")
    try:
        image = Image.open(BytesIO(data)); image.verify()
        image = Image.open(BytesIO(data)).convert("RGB"); image.thumbnail((1600, 1600))
        output = BytesIO(); image.save(output, "JPEG", quality=86, optimize=True); processed = output.getvalue()
    except Exception as exc: raise HTTPException(400, "The file is not a valid image.") from exc
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{datetime.now():%Y%m%d}-{uuid4().hex[:10]}.jpg"
    (settings.upload_dir / filename).write_bytes(processed)
    mode_setting = db.get(AppSetting, "demo_mode")
    force_demo = demo_mode if demo_mode is not None else (mode_setting.value == "true" if mode_setting else True)
    items, used_demo, fallback_reason = analyze_image(db, user.id, processed, "image/jpeg", portion_hint, force_demo, language)
    return {"items": items, "image_path": f"{settings.upload_url}/{filename}", "demo_mode": used_demo,
            "fallback_reason": fallback_reason, "meal_type": meal_type,
            "meal_date": (meal_date or date.today()).isoformat(), "language": language}


@router.post("")
def save_meal(payload: MealInput, user: CurrentUser, db: Session = Depends(get_db)):
    return serialize(build_meal(payload, db, user.id))


@router.get("")
def list_meals(user: CurrentUser, q: str = "", start_date: date | None = None, end_date: date | None = None,
               meal_type: str | None = None, source_type: str | None = None,
               limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db)):
    stmt = select(Meal).options(selectinload(Meal.items)).where(Meal.user_id == user.id).order_by(Meal.meal_date.desc(), Meal.created_at.desc())
    if start_date: stmt = stmt.where(Meal.meal_date >= start_date)
    if end_date: stmt = stmt.where(Meal.meal_date <= end_date)
    if meal_type: stmt = stmt.where(Meal.meal_type == meal_type)
    if q or source_type:
        stmt = stmt.join(MealItem)
        if q: stmt = stmt.where(MealItem.food_name.ilike(f"%{q}%"))
        if source_type: stmt = stmt.where(MealItem.source_type == source_type)
        stmt = stmt.distinct()
    meals = db.scalars(stmt.limit(limit)).unique().all()
    return {"count": len(meals), "meals": [serialize(m) for m in meals]}


@router.get("/references")
def references(user: CurrentUser, q: str = "", db: Session = Depends(get_db)):
    stmt = select(NutritionReference).order_by(NutritionReference.food_name)
    if q: stmt = stmt.where(or_(NutritionReference.food_name.ilike(f"%{q}%"), NutritionReference.aliases.ilike(f"%{q}%")))
    return [{"id": x.id, "food_name": x.food_name, "unit": x.default_unit_name, "grams_per_unit": x.grams_per_unit,
             "per_100g": {"kcal": x.kcal_per_100g, "protein": x.protein_100g, "carbs": x.carbs_100g, "fat": x.fat_100g}}
            for x in db.scalars(stmt.limit(200)).all()]


@router.get("/dashboard")
def dashboard(user: CurrentUser, period: Literal["day", "week", "month"] = "week", db: Session = Depends(get_db)):
    today = date.today(); profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
    today_meals = db.scalars(select(Meal).options(selectinload(Meal.items)).where(Meal.user_id == user.id, Meal.meal_date == today).order_by(Meal.created_at)).all()
    consumed = sum(m.total_kcal for m in today_meals)
    macros = {"protein": sum(m.total_protein for m in today_meals), "carbs": sum(m.total_carbs for m in today_meals), "fat": sum(m.total_fat for m in today_meals)}
    days = 1 if period == "day" else 7 if period == "week" else 30
    start = today - timedelta(days=days-1)
    if period == "day":
        by_type = {m.meal_type: by_type_value for m in today_meals for by_type_value in [sum(x.total_kcal for x in today_meals if x.meal_type == m.meal_type)]}
        chart = [{"date": today.isoformat(), "label": name.title(), "kcal": round(by_type.get(name, 0), 1), "target": profile.daily_kcal_target * share}
                 for name, share in (("breakfast", .25), ("lunch", .35), ("dinner", .30), ("snack", .10))]
    else:
        rows = db.execute(select(Meal.meal_date, func.sum(Meal.total_kcal)).where(Meal.user_id == user.id, Meal.meal_date >= start).group_by(Meal.meal_date)).all()
        lookup = {r[0]: round(r[1], 1) for r in rows}
        chart = [{"date": (start+timedelta(days=i)).isoformat(), "kcal": lookup.get(start+timedelta(days=i), 0), "target": profile.daily_kcal_target} for i in range(days)]
    weights = db.scalars(select(WeightLog).where(WeightLog.user_id == user.id).order_by(WeightLog.log_date)).all()
    return {"today": {"consumed": round(consumed,1), "remaining": round(max(0, profile.daily_kcal_target-consumed),1), "target": profile.daily_kcal_target,
                       "macros": macros, "meals": [serialize(m) for m in today_meals]}, "targets": {"protein": profile.protein_target_g, "carbs": profile.carbs_target_g, "fat": profile.fat_target_g},
            "chart": chart, "weights": [{"date": w.log_date.isoformat(), "weight": w.weight_kg} for w in weights]}


@router.get("/export")
def export(user: CurrentUser, db: Session = Depends(get_db)):
    meals = db.scalars(select(Meal).options(selectinload(Meal.items)).where(Meal.user_id == user.id).order_by(Meal.meal_date.desc())).all()
    return Response(meals_to_csv(meals), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=nutrivision-meals.csv"})


@router.get("/{meal_id}")
def get_meal(meal_id: int, user: CurrentUser, db: Session = Depends(get_db)):
    meal = db.scalar(select(Meal).options(selectinload(Meal.items)).where(Meal.id == meal_id, Meal.user_id == user.id))
    if not meal: raise HTTPException(404, "Meal not found")
    return serialize(meal)


@router.put("/{meal_id}")
def update_meal(meal_id: int, payload: MealInput, user: CurrentUser, db: Session = Depends(get_db)):
    meal = db.scalar(select(Meal).options(selectinload(Meal.items)).where(Meal.id == meal_id, Meal.user_id == user.id))
    if not meal: raise HTTPException(404, "Meal not found")
    return serialize(build_meal(payload, db, user.id, meal))


@router.delete("/{meal_id}")
def delete_meal(meal_id: int, user: CurrentUser, db: Session = Depends(get_db)):
    meal = db.scalar(select(Meal).where(Meal.id == meal_id, Meal.user_id == user.id))
    if not meal: raise HTTPException(404, "Meal not found")
    db.delete(meal); db.commit(); return {"ok": True}
