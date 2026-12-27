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
    aspect_ratio: Literal["16:9", "9:16", "1:1"] = "16:9"
    language: Literal["English", "Bengali"] = "English"
    voice_name: str | None = None
    export_quality: Literal["720p", "1080p", "4K"] = "720p"


class ProjectUpdate(BaseModel):
    name: str | None = None
    mode: str | None = None
    script: str | None = None
    aspect_ratio: Literal["16:9", "9:16", "1:1"] | None = None
    language: Literal["English", "Bengali"] | None = None
    voice_name: str | None = None
    export_quality: Literal["720p", "1080p", "4K"] | None = None


class SceneInput(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    duration: int = Field(default=6, ge=3, le=30)
    visual: str = Field(default="", max_length=2000)
    caption: str = Field(default="", max_length=500)
    transition: str = Field(default="fade", max_length=30)


class SceneSave(BaseModel):
    scenes: list[SceneInput] = Field(..., min_length=1, max_length=30)
