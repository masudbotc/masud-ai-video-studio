from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, Scene
from app.schemas import ProjectCreate, ProjectUpdate
from app.services.generation import generate_story, render_mp4

router = APIRouter(prefix="/projects")


def serialize_project(project: Project) -> dict:
    return {
        "id": project.id,
        "name": project.name,
        "mode": project.mode,
        "status": project.status,
        "script": project.script,
        "aspect_ratio": project.aspect_ratio,
        "voice_name": project.voice_name,
        "language": project.language,
        "export_quality": project.export_quality,
        "render_progress": project.render_progress,
        "storage_path": project.storage_path,
        "error_message": project.error_message,
        "scenes": [
            {
                "id": scene.id,
                "scene_index": scene.scene_index,
                "title": scene.title,
                "duration": scene.duration_seconds,
                "visual": scene.visual_prompt,
                "caption": scene.subtitle_text,
                "transition": scene.transition,
            }
            for scene in sorted(project.scenes, key=lambda item: item.scene_index)
        ],
    }


@router.get("")
def list_projects(db: Session = Depends(get_db)):
    projects = db.query(Project).order_by(Project.id.desc()).all()
    return {"items": [serialize_project(project) for project in projects]}


@router.post("")
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(
        name=payload.name,
        mode=payload.mode,
        script=payload.script,
        status=payload.status,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.patch("/{project_id}")
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
    return {"deleted": True, "project_id": project_id}


@router.post("/{project_id}/generate")
def generate_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    story = generate_story(project.script or project.name)
    project.status = "Draft"
    project.script = story["script"]
    project.render_progress = 0
    project.error_message = None

    for scene in list(project.scenes):
        db.delete(scene)
    db.flush()

    for index, scene in enumerate(story["scenes"], 1):
        project.scenes.append(Scene(
            scene_index=index,
            title=scene["title"],
            duration_seconds=scene["duration"],
            visual_prompt=scene["visual"],
            subtitle_text=scene["caption"],
        ))

    db.commit()
    db.refresh(project)
    return {"project": serialize_project(project), "summary": story["summary"], "generation": story["status"]}


def run_render(project_id: int):
    db = next(get_db())
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return
        project.status = "Processing"
        project.render_progress = 10
        project.error_message = None
        db.commit()

        scenes = [
            {
                "duration": scene.duration_seconds,
                "caption": scene.subtitle_text or "",
            }
            for scene in sorted(project.scenes, key=lambda item: item.scene_index)
        ]
        if not scenes:
            project.status = "Failed"
            project.error_message = "Generate a storyboard before rendering."
            db.commit()
            return

        project.render_progress = 55
        db.commit()
        output, error = render_mp4(scenes, project.aspect_ratio or "16:9", project.export_quality or "1080p")

        if error:
            project.status = "Failed"
            project.render_progress = 0
            project.error_message = error
        else:
            project.status = "Completed"
            project.render_progress = 100
            project.storage_path = f"/storage/videos/{output.name}"
        db.commit()
    finally:
        db.close()


@router.post("/{project_id}/render")
def render_project(project_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not project.scenes:
        raise HTTPException(status_code=400, detail="Generate a storyboard before rendering")

    project.status = "Queued"
    project.render_progress = 0
    project.error_message = None
    db.commit()
    background_tasks.add_task(run_render, project_id)
    return serialize_project(project)


@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return serialize_project(project)
