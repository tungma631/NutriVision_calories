from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .config import settings
from .database import Base, SessionLocal, engine, migrate_legacy_schema
from .routers import api_evaluation, api_meals, api_planner, api_profile, auth, pages
from .seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.runtime_dir / "data").mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    migrate_legacy_schema()
    with SessionLocal() as db: seed_database(db)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=settings.session_secret, same_site="lax", https_only=settings.session_https_only)
app.mount("/uploads", StaticFiles(directory=str(settings.upload_dir), check_dir=False), name="uploads")
app.mount("/static", StaticFiles(directory=str(settings.ROOT_DIR / "app" / "static")), name="static")
app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(api_meals.router)
app.include_router(api_planner.router)
app.include_router(api_profile.router)
app.include_router(api_evaluation.router)
