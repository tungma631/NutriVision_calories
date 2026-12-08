from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.database import Base, SessionLocal, engine, migrate_legacy_schema
from app.seed import seed_database


if __name__ == "__main__":
    (ROOT / "data").mkdir(exist_ok=True)
    Base.metadata.create_all(engine)
    migrate_legacy_schema()
    with SessionLocal() as session:
        seed_database(session)
    print(f"NutriVision database initialized at {ROOT / 'data' / 'nutrivision.db'}")
