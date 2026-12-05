from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import api_evaluation, api_meals, api_planner, api_profile, pages
from .seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.ROOT_DIR / "data").mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    with SessionLocal() as db: seed_database(db)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(settings.ROOT_DIR / "app" / "static")), name="static")
app.include_router(pages.router)
app.include_router(api_meals.router)
app.include_router(api_planner.router)
app.include_router(api_profile.router)
app.include_router(api_evaluation.router)
