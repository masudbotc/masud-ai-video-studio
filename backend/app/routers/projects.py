import re
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, RenderJob, Scene, User
from app.schemas import ProjectCreate, ProjectUpdate, SceneSave
from app.security import get_current_user
from app.services.generation import generate_story, render_mp4
from app.storage import create_supabase_signed_url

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
def list_projects(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    projects = (
        db.query(Project)
        .filter(Project.user_id == user.id)
        .order_by(Project.id.desc())
        .all()
    )
    return {"items": [serialize_project(project) for project in projects]}


@router.post("")
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = Project(
        user_id=user.id,
        name=payload.name,
        mode=payload.mode,
        script=payload.script,
        status="Draft",
        aspect_ratio=payload.aspect_ratio,
        language=payload.language,
        voice_name=payload.voice_name,
        export_quality=payload.export_quality,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.patch("/{project_id}")
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
    return {"deleted": True, "project_id": project_id}



@router.put("/{project_id}/scenes")
def save_project_scenes(
    project_id: int,
    payload: SceneSave,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for scene in list(project.scenes):
        db.delete(scene)
    db.flush()
    for index, scene in enumerate(payload.scenes, 1):
        project.scenes.append(Scene(
            scene_index=index,
            title=scene.title,
            duration_seconds=scene.duration,
            visual_prompt=scene.visual,
            subtitle_text=scene.caption,
            transition=scene.transition,
        ))
    db.commit()
    db.refresh(project)
    return serialize_project(project)


@router.post("/{project_id}/generate")
def generate_project(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        story = generate_story(project.script or project.name)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Storyboard provider failed: {exc}") from exc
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
                "visual": scene.visual_prompt or "",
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
        output, error = render_mp4(
            scenes,
            project.aspect_ratio or "16:9",
            project.export_quality or "1080p",
            project.script or "",
            project.language,
            project.voice_name,
        )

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


def run_auto_production(project_id: int):
    db = next(get_db())
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return

        project.status = "Processing"
        project.render_progress = 5
        project.error_message = None
        db.commit()

        story = generate_story(project.script or project.name)
        project.script = story["script"]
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
        project.render_progress = 25
        db.commit()

        scenes = [
            {
                "duration": scene.duration_seconds,
                "caption": scene.subtitle_text or "",
                "visual": scene.visual_prompt or "",
            }
            for scene in sorted(project.scenes, key=lambda item: item.scene_index)
        ]
        output, error = render_mp4(
            scenes,
            project.aspect_ratio or "16:9",
            project.export_quality or "1080p",
            project.script or "",
            project.language,
            project.voice_name,
        )
        if error:
            project.status = "Failed"
            project.render_progress = 0
            project.error_message = error
        else:
            project.status = "Completed"
            project.render_progress = 100
            project.storage_path = f"/storage/videos/{output.name}"
        db.commit()
    except Exception as exc:
        db.rollback()
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.status = "Failed"
            project.render_progress = 0
            project.error_message = f"Automatic production failed: {exc}"
            db.commit()
    finally:
        db.close()


@router.post("/{project_id}/render")
def render_project(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not project.scenes:
        raise HTTPException(status_code=400, detail="Generate a storyboard before rendering")

    project.status = "Queued"
    project.render_progress = 0
    project.error_message = None
    db.commit()
    db.add(RenderJob(project_id=project.id, kind="render"))
    db.commit()
    return serialize_project(project)


@router.post("/{project_id}/auto-produce")
def auto_produce(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not (project.script or project.name).strip():
        raise HTTPException(status_code=400, detail="Add a script or project name first")

    project.status = "Queued"
    project.render_progress = 0
    project.error_message = None
    project.storage_path = None
    db.commit()
    db.add(RenderJob(project_id=project.id, kind="auto"))
    db.commit()
    return serialize_project(project)


@router.get("/{project_id}")
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return serialize_project(project)


@router.get("/{project_id}/download")
def download_project_video(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if not project or not project.storage_path:
        raise HTTPException(status_code=404, detail="Rendered video not found")
    if project.storage_path.startswith("http://") or project.storage_path.startswith("https://"):
        object_path = f"projects/{project.id}/{project.storage_path.rsplit('/', 1)[-1]}"
        signed = create_supabase_signed_url(object_path)
        if signed:
            return RedirectResponse(signed)
        raise HTTPException(status_code=503, detail="Cloud storage download is temporarily unavailable")
    video_path = Path("storage/videos") / Path(project.storage_path).name
    if not video_path.is_file():
        raise HTTPException(status_code=404, detail="Rendered video file is missing")
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "-", project.name).strip("-") or "video"
    return FileResponse(video_path, media_type="video/mp4", filename=f"{safe_name}.mp4")
