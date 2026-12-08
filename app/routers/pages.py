from datetime import date
from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..auth import PageUser
from ..config import settings
from ..database import get_db
from ..models import AppSetting, UserProfile
from ..services.ai_settings_service import ai_key_configured

router = APIRouter()
templates = Jinja2Templates(directory=str(settings.ROOT_DIR / "app" / "templates"))


def context(request: Request, db: Session, page: str, user):
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).one()
    demo = db.get(AppSetting, "demo_mode")
    return {"request": request, "active_page": page, "profile": profile, "current_user": user, "ai_configured": ai_key_configured(db, user.id), "demo_mode": demo.value == "true" if demo else True, "today": date.today()}


@router.get("/")
def dashboard(request: Request, user: PageUser, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dashboard.html", context(request, db, "dashboard", user))


@router.get("/scan")
def scan(request: Request, user: PageUser, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "scan.html", context(request, db, "scan", user))


@router.get("/planner")
def planner(request: Request, user: PageUser, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "planner.html", context(request, db, "planner", user))


@router.get("/history")
def history(request: Request, user: PageUser, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "history.html", context(request, db, "history", user))


@router.get("/evaluation")
def evaluation(request: Request, user: PageUser, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "evaluation.html", context(request, db, "evaluation", user))
