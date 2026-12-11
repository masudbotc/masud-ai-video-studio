import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect

from app.config import settings
from app.database import Base, engine
from app.models import Project, Scene, User
from app.routers import auth, projects
from app.render_worker import start_render_worker

app = FastAPI(title="Masud AI Video Studio API", version="1.0.0")

if settings.environment.lower() == "production" and (
    len(settings.secret_key) < 32
    or settings.secret_key.startswith("generate-a-random-secret")
    or settings.secret_key == "dev-secret-key"
):
    raise RuntimeError("SECRET_KEY must be at least 32 characters in production")

allowed_origins = {
    settings.frontend_url,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
}
allowed_origins.update(
    origin.strip()
    for origin in settings.additional_frontend_origins.split(",")
    if origin.strip()
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(projects.router, prefix="/api")


@app.on_event("startup")
def start_background_worker() -> None:
    start_render_worker()

os.makedirs("storage/videos", exist_ok=True)
Base.metadata.create_all(bind=engine)
project_columns = {
    column["name"] for column in inspect(engine).get_columns("projects")
}
project_migrations = {
    "user_id": "INTEGER REFERENCES users(id)",
    "render_progress": "INTEGER DEFAULT 0",
    "storage_path": "TEXT",
    "error_message": "TEXT",
}
missing_project_columns = {
    name: definition
    for name, definition in project_migrations.items()
    if name not in project_columns
}
if missing_project_columns:
    with engine.begin() as connection:
        for name, definition in missing_project_columns.items():
            connection.exec_driver_sql(
                f"ALTER TABLE projects ADD COLUMN {name} {definition}"
            )


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "masud-ai-video-studio-api"}


@app.get("/api/config/status")
def config_status() -> dict:
    return {
        "demo_mode": settings.enable_demo_mode,
        "real_render_enabled": settings.enable_real_render,
        "ai_generation_enabled": settings.enable_ai_generation,
        "providers": {
            "openai": bool(settings.openai_api_key),
            "gemini": bool(settings.gemini_api_key),
            "pexels": bool(settings.pexels_api_key),
            "tts": settings.default_tts_provider,
            "stock_media": settings.stock_media_provider,
        },
        "message": "Automatic production uses free-quota provider keys when configured; without them it uses script-based scenes and generated backgrounds."
    }
