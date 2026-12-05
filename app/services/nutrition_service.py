from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models import NutritionReference

ACTIVITY = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725}
GOAL_ADJUSTMENT = {"lose": -400, "maintain": 0, "gain": 350}


def calculate_targets(age: int, gender: str, height_cm: float, weight_kg: float, activity_level: str, goal_type: str):
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + (5 if gender == "male" else -161)
    tdee = bmr * ACTIVITY[activity_level]
    daily = max(1200, tdee + GOAL_ADJUSTMENT[goal_type])
    return {
        "bmr": round(bmr), "tdee": round(tdee), "daily_kcal_target": round(daily),
        "protein_target_g": round(daily * .30 / 4), "carbs_target_g": round(daily * .45 / 4),
        "fat_target_g": round(daily * .25 / 9), "weekly_kcal_target": round(daily * 7),
        "monthly_kcal_target": round(daily * 30),
    }


def find_reference(db: Session, name: str):
    clean = name.strip().lower()
    exact = db.scalar(select(NutritionReference).where(
        or_(NutritionReference.food_name.ilike(clean), NutritionReference.aliases.ilike(f"%{clean}%"))
    ))
    if exact:
        return exact
    words = [w for w in clean.split() if len(w) > 2]
    for ref in db.scalars(select(NutritionReference)).all():
        haystack = f"{ref.food_name} {ref.aliases}".lower()
        if clean in haystack or (words and sum(w in haystack for w in words) >= max(1, len(words) - 1)):
            return ref
    return None


def calculate_item(ref, grams: float, fallback: dict | None = None):
    if grams <= 0 or grams > 5000:
        raise ValueError("Portion must be between 1g and 5000g")
    data = {
        "kcal": ref.kcal_per_100g, "protein": ref.protein_100g,
        "carbs": ref.carbs_100g, "fat": ref.fat_100g,
    } if ref else fallback or {"kcal": 100, "protein": 5, "carbs": 10, "fat": 4}
    factor = grams / 100
    return {key: round(value * factor, 1) for key, value in data.items()}
