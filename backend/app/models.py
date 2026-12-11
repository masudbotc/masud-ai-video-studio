from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=False, unique=True, index=True)
    password_hash = Column(String, nullable=False)
    full_name = Column(String)
    plan = Column(String, default="free")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    projects = relationship("Project", back_populates="user")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    name = Column(String, nullable=False)
    mode = Column(String, nullable=False, default="text")
    status = Column(String, nullable=False, default="draft")
    script = Column(Text, default="")
    aspect_ratio = Column(String, default="16:9")
    voice_name = Column(String)
    language = Column(String)
    export_quality = Column(String, default="720p")
    render_progress = Column(Integer, default=0)
    storage_path = Column(Text)
    error_message = Column(Text)

    scenes = relationship("Scene", back_populates="project", cascade="all, delete-orphan")
    user = relationship("User", back_populates="projects")


class Scene(Base):
    __tablename__ = "scenes"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    scene_index = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    duration_seconds = Column(Integer, nullable=False, default=5)
    visual_prompt = Column(Text)
    subtitle_text = Column(Text)
    transition = Column(String, default="cut")

    project = relationship("Project", back_populates="scenes")


class RenderJob(Base):
    __tablename__ = "render_jobs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    kind = Column(String, nullable=False, default="render")
    status = Column(String, nullable=False, default="queued")
    progress = Column(Integer, default=0)
    attempts = Column(Integer, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True))
    finished_at = Column(DateTime(timezone=True))


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String, nullable=False, unique=True, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True))
