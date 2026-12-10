from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    mode = Column(String, nullable=False, default="text")
    status = Column(String, nullable=False, default="draft")
    script = Column(Text, default="")
    aspect_ratio = Column(String, default="16:9")
    voice_name = Column(String)
    language = Column(String)
    export_quality = Column(String, default="1080p")
    render_progress = Column(Integer, default=0)
    storage_path = Column(Text)
    error_message = Column(Text)

    scenes = relationship("Scene", back_populates="project", cascade="all, delete-orphan")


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
