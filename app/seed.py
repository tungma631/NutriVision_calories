from datetime import date, timedelta
import json

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import AppSetting, Meal, MealItem, MealPlan, NutritionReference, ReferenceCase, UserProfile, WeightLog
from .services.nutrition_service import calculate_targets

FOODS = [
    ("Grilled Chicken Breast", "chicken breast,grilled chicken", "Protein", 165, 31, 0, 3.6, "fillet", 180, "USDA FoodData Central"),
    ("Steamed White Rice", "white rice,rice,jasmine rice", "Grains", 130, 2.7, 28, .3, "bowl", 150, "USDA FoodData Central"),
    ("Steamed Broccoli", "broccoli", "Vegetables", 35, 2.4, 7.2, .4, "cup", 100, "USDA FoodData Central"),
    ("Rolled Oats", "oatmeal,oats", "Grains", 389, 16.9, 66.3, 6.9, "cup", 60, "USDA FoodData Central"),
    ("Boiled Egg", "egg,eggs,boiled eggs", "Protein", 155, 12.6, 1.1, 10.6, "piece", 50, "USDA FoodData Central"),
    ("Greek Yogurt", "yogurt,greek yoghurt", "Dairy", 97, 9, 3.9, 5, "cup", 170, "USDA FoodData Central"),
    ("Banana", "bananas", "Fruit", 89, 1.1, 22.8, .3, "piece", 118, "USDA FoodData Central"),
    ("Blueberries", "blueberry,berries", "Fruit", 57, .7, 14.5, .3, "cup", 100, "USDA FoodData Central"),
    ("Salmon", "grilled salmon,salmon fillet", "Protein", 208, 20, 0, 13, "fillet", 170, "USDA FoodData Central"),
    ("Beef Pho", "pho,pho bo,beef pho bowl", "Vietnamese", 117, 6.5, 12.7, 3.7, "bowl", 520, "Vietnam NIN"),
    ("Tofu Vegetable Curry", "tofu curry", "Meals", 123, 5.4, 12.8, 6.1, "bowl", 480, "Vietnam NIN"),
    ("Avocado Toast", "avocado egg toast", "Meals", 183, 6.2, 20, 9.4, "serving", 210, "USDA FoodData Central"),
    ("Brown Rice", "brown rice cooked", "Grains", 123, 2.7, 25.6, 1, "bowl", 150, "USDA FoodData Central"),
    ("Quinoa", "cooked quinoa", "Grains", 120, 4.4, 21.3, 1.9, "cup", 185, "USDA FoodData Central"),
    ("Tuna", "canned tuna,tuna fish", "Protein", 132, 28, 0, 1.3, "can", 120, "USDA FoodData Central"),
    ("Beef Stir Fry", "stir fried beef", "Meals", 160, 12, 8, 8, "serving", 450, "USDA FoodData Central"),
    ("Whole Wheat Bread", "toast,bread,sourdough", "Grains", 247, 13, 41, 4.2, "slice", 35, "USDA FoodData Central"),
    ("Avocado", "avocados", "Fruit", 160, 2, 8.5, 14.7, "half", 100, "USDA FoodData Central"),
    ("Turkey Breast", "turkey", "Protein", 135, 30, 0, 1, "serving", 120, "USDA FoodData Central"),
    ("Mixed Greens", "greens,salad", "Vegetables", 20, 2, 3.5, .2, "cup", 85, "USDA FoodData Central"),
]

REFERENCE_CASES = [
    ("Steamed White Rice", 150, 195), ("Boiled Eggs (2 pcs)", 100, 155), ("Beef Pho Bowl", 520, 610),
    ("Grilled Chicken Breast", 180, 297), ("Avocado Toast", 210, 385), ("Rolled Oats", 60, 233),
    ("Salmon Fillet", 170, 354), ("Greek Yogurt", 170, 165), ("Banana", 118, 105), ("Steamed Broccoli", 100, 35),
]

PLAN_NAMES = [
    [("breakfast", "Greek yogurt & berries", 320), ("lunch", "Chicken quinoa bowl", 610), ("dinner", "Salmon & greens", 680)],
    [("breakfast", "Avocado egg toast", 410), ("lunch", "Turkey wrap", 540), ("dinner", "Beef stir fry", 720)],
    [("breakfast", "Protein oatmeal", 380), ("lunch", "Tuna rice bowl", 590), ("dinner", "Chicken pasta", 730)],
    [("breakfast", "Oatmeal & eggs", 420), ("lunch", "Chicken rice bowl", 680), ("dinner", "Tofu vegetable curry", 650)],
    [("breakfast", "Banana pancakes", 440), ("lunch", "Mediterranean bowl", 570), ("dinner", "Grilled white fish", 690)],
    [("breakfast", "Berry smoothie", 350), ("lunch", "Chicken sandwich", 620), ("dinner", "Beef pho bowl", 710)],
    [("breakfast", "Eggs & sourdough", 430), ("lunch", "Salmon poke bowl", 650), ("dinner", "Roast chicken", 700)],
]


def seed_database(db: Session):
    seed_path = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "nutrition_seed.json"
    existing_foods = {name.lower() for name in db.scalars(select(NutritionReference.food_name)).all()}
    if seed_path.exists():
        for item in json.loads(seed_path.read_text(encoding="utf-8")):
            if item["food_name"].lower() not in existing_foods:
                db.add(NutritionReference(**item)); existing_foods.add(item["food_name"].lower())
    for row in FOODS:
        if row[0].lower() not in existing_foods:
            db.add(NutritionReference(food_name=row[0], aliases=row[1], category=row[2], kcal_per_100g=row[3], protein_100g=row[4], carbs_100g=row[5], fat_100g=row[6], default_unit_name=row[7], grams_per_unit=row[8], source_name=row[9]))
            existing_foods.add(row[0].lower())
    if not db.get(UserProfile, 1):
        targets = calculate_targets(21, "male", 172, 71, "moderate", "lose")
        db.add(UserProfile(id=1, name="NutriVision User", age=21, gender="male", height_cm=172, weight_kg=71, target_weight_kg=65, activity_level="moderate", goal_type="lose", **{k: targets[k] for k in ("daily_kcal_target", "protein_target_g", "carbs_target_g", "fat_target_g")}))
    if not db.scalar(select(func.count(ReferenceCase.id))):
        for i, (name, grams, kcal) in enumerate(REFERENCE_CASES, 1):
            expected = "Boiled Egg" if "Egg" in name else "Beef Pho" if "Pho" in name else "Salmon" if "Salmon" in name else name
            db.add(ReferenceCase(id=i, case_name=name, description=f"REF-{i:02d} verified reference", portion_grams=grams, reference_kcal=kcal, expected_food_name=expected))
    if not db.get(AppSetting, "demo_mode"):
        from .config import settings
        db.add(AppSetting(key="demo_mode", value=str(settings.demo_mode_default).lower()))
    db.commit()

    today = date.today()
    if not db.scalar(select(func.count(MealPlan.id))):
        monday = today - timedelta(days=today.weekday())
        for day_index, meals in enumerate(PLAN_NAMES):
            for meal_type, name, kcal in meals:
                db.add(MealPlan(plan_date=monday + timedelta(days=day_index), meal_type=meal_type, food_name=name, planned_grams=350, planned_kcal=kcal, protein_g=round(kcal*.30/4, 1), carbs_g=round(kcal*.45/4, 1), fat_g=round(kcal*.25/9, 1), is_completed=day_index < today.weekday() and meal_type == "breakfast"))
    if not db.scalar(select(func.count(WeightLog.id))):
        for weeks, weight in [(3, 72.4), (2, 72.0), (1, 71.5), (0, 71.1)]:
            db.add(WeightLog(log_date=today - timedelta(days=weeks*7), weight_kg=weight))
    if not db.scalar(select(func.count(Meal.id))):
        samples = [
            (today, "breakfast", "Oatmeal & Eggs", 420, 24, 52, 14),
            (today, "lunch", "Grilled Chicken Rice Bowl", 680, 62, 70, 16),
            (today, "snack", "Greek Yogurt & Banana", 210, 12, 32, 4),
            (today-timedelta(days=1), "dinner", "Beef Pho", 610, 34, 66, 18),
            (today-timedelta(days=1), "lunch", "Salmon Poke Bowl", 680, 39, 72, 22),
        ]
        for d, meal_type, name, kcal, protein, carbs, fat in samples:
            meal = Meal(meal_date=d, meal_type=meal_type, image_path="/static/img/nutrivision-meal.png", note="Seed demo meal", total_kcal=kcal, total_protein=protein, total_carbs=carbs, total_fat=fat)
            meal.items.append(MealItem(food_name=name, portion_grams=300, unit_label="1 serving", estimated_kcal=kcal, protein_g=protein, carbs_g=carbs, fat_g=fat, source_type="DB_MATCH", confidence=.94))
            db.add(meal)
    db.commit()
