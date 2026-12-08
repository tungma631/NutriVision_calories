from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class UserAISetting(Base):
    __tablename__ = "user_ai_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    encrypted_api_key: Mapped[str] = mapped_column(Text, default="")
    model_name: Mapped[str] = mapped_column(String(80), default="gemini-3.5-flash-lite")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UserProfile(Base):
    __tablename__ = "user_profile"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=True)
    name: Mapped[str] = mapped_column(String(80), default="NutriVision User")
    age: Mapped[int] = mapped_column(Integer, default=21)
    gender: Mapped[str] = mapped_column(String(10), default="male")
    height_cm: Mapped[float] = mapped_column(Float, default=172)
    weight_kg: Mapped[float] = mapped_column(Float, default=71)
    target_weight_kg: Mapped[float] = mapped_column(Float, default=65)
    activity_level: Mapped[str] = mapped_column(String(20), default="moderate")
    goal_type: Mapped[str] = mapped_column(String(20), default="lose")
    daily_kcal_target: Mapped[float] = mapped_column(Float, default=2212)
    protein_target_g: Mapped[float] = mapped_column(Float, default=166)
    carbs_target_g: Mapped[float] = mapped_column(Float, default=249)
    fat_target_g: Mapped[float] = mapped_column(Float, default=61)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class NutritionReference(Base):
    __tablename__ = "nutrition_reference"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    food_name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    aliases: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(50), default="Other")
    kcal_per_100g: Mapped[float] = mapped_column(Float)
    protein_100g: Mapped[float] = mapped_column(Float, default=0)
    carbs_100g: Mapped[float] = mapped_column(Float, default=0)
    fat_100g: Mapped[float] = mapped_column(Float, default=0)
    default_unit_name: Mapped[str] = mapped_column(String(30), default="serving")
    grams_per_unit: Mapped[float] = mapped_column(Float, default=100)
    source_name: Mapped[str] = mapped_column(String(100), default="USDA FoodData Central")


class Meal(Base):
    __tablename__ = "meals"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True)
    meal_date: Mapped[date] = mapped_column(Date, index=True)
    meal_type: Mapped[str] = mapped_column(String(20), index=True)
    image_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    note: Mapped[str] = mapped_column(Text, default="")
    total_kcal: Mapped[float] = mapped_column(Float, default=0)
    total_protein: Mapped[float] = mapped_column(Float, default=0)
    total_carbs: Mapped[float] = mapped_column(Float, default=0)
    total_fat: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    items: Mapped[list["MealItem"]] = relationship(back_populates="meal", cascade="all, delete-orphan")


class MealItem(Base):
    __tablename__ = "meal_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meal_id: Mapped[int] = mapped_column(ForeignKey("meals.id", ondelete="CASCADE"), index=True)
    food_name: Mapped[str] = mapped_column(String(120))
    ref_id: Mapped[int | None] = mapped_column(ForeignKey("nutrition_reference.id"), nullable=True)
    portion_grams: Mapped[float] = mapped_column(Float)
    unit_label: Mapped[str] = mapped_column(String(50), default="serving")
    estimated_kcal: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float, default=0)
    carbs_g: Mapped[float] = mapped_column(Float, default=0)
    fat_g: Mapped[float] = mapped_column(Float, default=0)
    source_type: Mapped[str] = mapped_column(String(20), default="DB_MATCH")
    confidence: Mapped[float] = mapped_column(Float, default=1)
    meal: Mapped[Meal] = relationship(back_populates="items")


class MealPlan(Base):
    __tablename__ = "meal_plans"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True)
    plan_date: Mapped[date] = mapped_column(Date, index=True)
    meal_type: Mapped[str] = mapped_column(String(20))
    food_name: Mapped[str] = mapped_column(String(120))
    ref_id: Mapped[int | None] = mapped_column(ForeignKey("nutrition_reference.id"), nullable=True)
    planned_grams: Mapped[float] = mapped_column(Float, default=100)
    planned_kcal: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float, default=0)
    carbs_g: Mapped[float] = mapped_column(Float, default=0)
    fat_g: Mapped[float] = mapped_column(Float, default=0)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)


class WeightLog(Base):
    __tablename__ = "weight_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True)
    log_date: Mapped[date] = mapped_column(Date)
    weight_kg: Mapped[float] = mapped_column(Float)


class ReferenceCase(Base):
    __tablename__ = "reference_cases"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, default="")
    portion_grams: Mapped[float] = mapped_column(Float)
    reference_kcal: Mapped[float] = mapped_column(Float)
    expected_food_name: Mapped[str] = mapped_column(String(120))
    last_estimated_kcal: Mapped[float | None] = mapped_column(Float, nullable=True)
    abs_error_kcal: Mapped[float | None] = mapped_column(Float, nullable=True)
    error_percent: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class AppSetting(Base):
    __tablename__ = "app_settings"
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    value: Mapped[str] = mapped_column(String(255))
