from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ReferenceCase
from .nutrition_service import calculate_item, find_reference


def run_benchmark(db: Session):
    cases = db.scalars(select(ReferenceCase).order_by(ReferenceCase.id)).all()
    for case in cases:
        ref = find_reference(db, case.expected_food_name)
        estimated = calculate_item(ref, case.portion_grams)["kcal"] if ref else case.reference_kcal
        case.last_estimated_kcal = estimated
        case.abs_error_kcal = round(abs(estimated - case.reference_kcal), 1)
        case.error_percent = round(case.abs_error_kcal / case.reference_kcal * 100, 1) if case.reference_kcal else 0
        case.last_run_at = datetime.utcnow()
    db.commit()
    mae = sum(c.abs_error_kcal or 0 for c in cases) / len(cases) if cases else 0
    mpe = sum(c.error_percent or 0 for c in cases) / len(cases) if cases else 0
    return {"count": len(cases), "mae": round(mae, 1), "mean_percentage_error": round(mpe, 1)}
