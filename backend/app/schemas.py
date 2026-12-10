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


class ProjectUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    script: str | None = None
    render_progress: int | None = None
    storage_path: str | None = None
    error_message: str | None = None
