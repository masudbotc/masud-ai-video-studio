from pathlib import Path

import httpx

from app.config import settings


def supabase_configured() -> bool:
    return bool(
        settings.supabase_url
        and settings.supabase_service_role_key
        and settings.storage_bucket
    )


def upload_to_supabase(local_path: Path, object_path: str) -> str | None:
    if not supabase_configured():
        return None

    base_url = settings.supabase_url.rstrip("/")
    response = httpx.post(
        f"{base_url}/storage/v1/object/{settings.storage_bucket}/{object_path}",
        headers={
            "Authorization": f"Bearer {settings.supabase_service_role_key}",
            "apikey": settings.supabase_service_role_key,
            "x-upsert": "true",
            "Content-Type": "video/mp4",
        },
        content=local_path.read_bytes(),
        timeout=120,
    )
    response.raise_for_status()
    return f"{base_url}/storage/v1/object/public/{settings.storage_bucket}/{object_path}"


def create_supabase_signed_url(object_path: str, expires_seconds: int = 3600) -> str | None:
    if not supabase_configured():
        return None

    base_url = settings.supabase_url.rstrip("/")
    response = httpx.post(
        f"{base_url}/storage/v1/object/sign/{settings.storage_bucket}",
        headers={
            "Authorization": f"Bearer {settings.supabase_service_role_key}",
            "apikey": settings.supabase_service_role_key,
            "Content-Type": "application/json",
        },
        json={"expiresIn": expires_seconds, "paths": [object_path]},
        timeout=30,
    )
    response.raise_for_status()
    signed = response.json()
    if isinstance(signed, list) and signed:
        path = signed[0].get("signedURL") or signed[0].get("signedUrl")
        if path:
            return f"{base_url}/storage/v1{path}"
    return None
