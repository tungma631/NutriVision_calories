from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import CurrentUser
from ..database import get_db
from ..models import ReferenceCase
from ..services.evaluation_service import run_benchmark

router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])


def result(db):
    cases = db.scalars(select(ReferenceCase).order_by(ReferenceCase.id)).all()
    mae = sum(c.abs_error_kcal or 0 for c in cases) / len(cases) if cases else 0
    mpe = sum(c.error_percent or 0 for c in cases) / len(cases) if cases else 0
    return {"count": len(cases), "mae": round(mae,1), "mean_percentage_error": round(mpe,1), "cases": [
        {"id": c.id, "code": f"REF-{c.id:02d}", "case_name": c.case_name, "portion_grams": c.portion_grams,
         "reference_kcal": c.reference_kcal, "estimated_kcal": c.last_estimated_kcal, "abs_error_kcal": c.abs_error_kcal,
         "error_percent": c.error_percent} for c in cases]}


@router.get("")
def get_results(user: CurrentUser, db: Session = Depends(get_db)):
    return result(db)


@router.post("/run")
def run(user: CurrentUser, db: Session = Depends(get_db)):
    run_benchmark(db); return result(db)
