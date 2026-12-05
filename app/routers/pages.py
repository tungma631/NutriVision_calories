from datetime import date
from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import AppSetting, UserProfile

router = APIRouter()
templates = Jinja2Templates(directory=str(settings.ROOT_DIR / "app" / "templates"))


def context(request: Request, db: Session, page: str):
    profile = db.get(UserProfile, 1)
    demo = db.get(AppSetting, "demo_mode")
    return {"request": request, "active_page": page, "profile": profile, "demo_mode": demo.value == "true" if demo else True, "today": date.today()}


@router.get("/")
def dashboard(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "dashboard.html", context(request, db, "dashboard"))


@router.get("/scan")
def scan(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "scan.html", context(request, db, "scan"))


@router.get("/planner")
def planner(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "planner.html", context(request, db, "planner"))


@router.get("/history")
def history(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "history.html", context(request, db, "history"))


@router.get("/evaluation")
def evaluation(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "evaluation.html", context(request, db, "evaluation"))
