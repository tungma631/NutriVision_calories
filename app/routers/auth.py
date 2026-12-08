from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..auth import hash_password, verify_password
from ..config import settings
from ..database import get_db
from ..models import Meal, MealPlan, User, UserProfile, WeightLog
from ..services.nutrition_service import calculate_targets

router = APIRouter()
templates = Jinja2Templates(directory=str(settings.ROOT_DIR / "app" / "templates"))


def auth_context(request: Request, mode: str, error: str | None = None, email: str = "", next_url: str = "/"):
    return {"request": request, "mode": mode, "error": error, "email": email, "next_url": next_url}


def safe_next(value: str) -> str:
    parsed = urlsplit(value or "/")
    return value if not parsed.scheme and not parsed.netloc and value.startswith("/") else "/"


@router.get("/login")
def login_page(request: Request, next: str = "/"):
    if request.session.get("user_id"):
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "auth.html", auth_context(request, "login", next_url=safe_next(next)))


@router.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...), next_url: str = Form("/"), db: Session = Depends(get_db)):
    normalized = email.strip().lower()
    user = db.scalar(select(User).where(User.email == normalized))
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(request, "auth.html", auth_context(request, "login", "Invalid email or password.", normalized, safe_next(next_url)), status_code=400)
    request.session.clear()
    request.session["user_id"] = user.id
    return RedirectResponse(safe_next(next_url), status_code=303)


@router.get("/register")
def register_page(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "auth.html", auth_context(request, "register"))


@router.post("/register")
def register(request: Request, name: str = Form(...), email: str = Form(...), password: str = Form(...), confirm_password: str = Form(...), db: Session = Depends(get_db)):
    name, normalized = name.strip(), email.strip().lower()
    error = None
    if len(name) < 2 or len(name) > 80:
        error = "Name must contain 2 to 80 characters."
    elif len(normalized) > 254 or "@" not in normalized:
        error = "Enter a valid email address."
    elif len(password) < 8:
        error = "Password must contain at least 8 characters."
    elif password != confirm_password:
        error = "Passwords do not match."
    elif db.scalar(select(User.id).where(User.email == normalized)):
        error = "An account with this email already exists."
    if error:
        return templates.TemplateResponse(request, "auth.html", auth_context(request, "register", error, normalized), status_code=400)

    user = User(email=normalized, password_hash=hash_password(password))
    db.add(user)
    db.flush()
    legacy_profile = db.scalar(select(UserProfile).where(UserProfile.user_id.is_(None)).order_by(UserProfile.id))
    if legacy_profile:
        legacy_profile.user_id = user.id
        legacy_profile.name = name
        for model in (Meal, MealPlan, WeightLog):
            db.execute(update(model).where(model.user_id.is_(None)).values(user_id=user.id))
    else:
        targets = calculate_targets(21, "male", 172, 71, "moderate", "lose")
        db.add(UserProfile(user_id=user.id, name=name, **{key: targets[key] for key in ("daily_kcal_target", "protein_target_g", "carbs_target_g", "fat_target_g")}))
    db.commit()
    request.session.clear()
    request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
