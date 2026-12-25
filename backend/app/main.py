import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.config import settings
from app.database import Base, engine
from app.models import Project, Scene, User
from app.routers import auth, projects
from app.render_worker import start_render_worker

app = FastAPI(title="Masud AI Video Studio API", version="1.1.0")


def validate_production_settings() -> None:
    if settings.environment.lower() != "production":
        return

    problems = []
    if len(settings.secret_key) < 32 or settings.secret_key.startswith("generate-a-random-secret") or settings.secret_key == "dev-secret-key":
        problems.append("SECRET_KEY must be a unique random value of at least 32 characters")
    if settings.database_url.startswith("sqlite"):
        problems.append("DATABASE_URL must use PostgreSQL in production")
    if not settings.frontend_url.startswith("https://"):
        problems.append("FRONTEND_URL must be an HTTPS origin in production")
    if settings.enable_demo_mode:
        problems.append("ENABLE_DEMO_MODE must be false in production")
    if not (settings.supabase_url and settings.supabase_service_role_key and settings.storage_bucket):
        problems.append("Supabase URL, service-role key, and storage bucket are required for durable production video storage")
    if problems:
        raise RuntimeError("Production configuration is incomplete: " + "; ".join(problems))


validate_production_settings()

allowed_origins = {settings.frontend_url}
if settings.environment.lower() != "production":
    allowed_origins.update({"http://localhost:5173", "http://127.0.0.1:5173"})
allowed_origins.update(
    origin.strip()
    for origin in settings.additional_frontend_origins.split(",")
    if origin.strip()
)
if settings.environment.lower() == "production" and any(
    origin.startswith("http://") for origin in allowed_origins
):
    raise RuntimeError("Production CORS origins must use HTTPS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(allowed_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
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


@app.get("/ready")
def readiness_check() -> dict:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ready", "database": "reachable"}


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
        "message": "Provider availability depends on valid credentials and current provider quotas."
    }
