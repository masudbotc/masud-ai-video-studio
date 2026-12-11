from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Masud AI Video Studio"
    environment: str = "development"
    frontend_url: str = "http://localhost:5173"
    additional_frontend_origins: str = ""
    secret_key: str = "dev-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 120

    database_url: str = "sqlite:///./app.db"
    start_render_worker: bool = True
    worker_poll_seconds: float = 2.0

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ai_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    default_tts_provider: str = "espeak"
    elevenlabs_api_key: str = ""
    google_tts_api_key: str = ""

    stock_media_provider: str = "pexels"
    pexels_api_key: str = ""
    unsplash_access_key: str = ""

    ffmpeg_path: str = "ffmpeg"
    render_service_url: str = ""
    render_api_key: str = ""

    supabase_url: str = ""
    supabase_service_role_key: str = ""
    storage_bucket: str = "videos"
    public_storage_url: str = ""

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""

    enable_demo_mode: bool = True
    enable_real_render: bool = True
    enable_ai_generation: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
