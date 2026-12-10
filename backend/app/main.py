import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.models import Project, Scene
from app.routers import auth, projects

app = FastAPI(title="Masud AI Video Studio API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(projects.router, prefix="/api")

os.makedirs("storage/videos", exist_ok=True)
Base.metadata.create_all(bind=engine)
app.mount("/storage", StaticFiles(directory="storage"), name="storage")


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
