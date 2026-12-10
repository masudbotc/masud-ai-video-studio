from typing import Literal

from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: str
    password: str


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=3)
    mode: str = "text"
    script: str = ""
    status: str = "draft"
    aspect_ratio: Literal["16:9", "9:16", "1:1"] = "16:9"
    language: Literal["English", "Bengali"] = "English"
    voice_name: str | None = None
    export_quality: Literal["720p", "1080p", "4K"] = "720p"


class ProjectUpdate(BaseModel):
    name: str | None = None
    mode: str | None = None
    status: str | None = None
    script: str | None = None
    aspect_ratio: Literal["16:9", "9:16", "1:1"] | None = None
    language: Literal["English", "Bengali"] | None = None
    voice_name: str | None = None
    export_quality: Literal["720p", "1080p", "4K"] | None = None
    render_progress: int | None = None
    storage_path: str | None = None
    error_message: str | None = None
