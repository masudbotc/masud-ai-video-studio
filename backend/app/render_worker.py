import threading
import time
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models import Project, RenderJob, Scene
from app.services.generation import generate_story, render_mp4
from app.storage import upload_to_supabase
from app.config import settings


def _process_job(job_id: int) -> None:
    db = SessionLocal()
    try:
        job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
        if job is None:
            return
        project = db.query(Project).filter(Project.id == job.project_id).first()
        if project is None:
            job.status = "failed"
            job.error_message = "Project not found"
            job.finished_at = datetime.now(timezone.utc)
            db.commit()
            return

        project.status = "Processing"
        project.render_progress = 5
        job.status = "processing"
        job.progress = 5
        job.started_at = datetime.now(timezone.utc)
        job.attempts = (job.attempts or 0) + 1
        db.commit()

        if job.kind == "auto" and not project.scenes:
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
            db.commit()
        if job.kind == "auto":
            job.progress = 25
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
        if not scenes:
            raise RuntimeError("Generate a storyboard before rendering")

        job.progress = 55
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
            raise RuntimeError(error)

        object_path = f"projects/{project.id}/{output.name}"
        public_url = upload_to_supabase(output, object_path)
        project.storage_path = public_url or f"/storage/videos/{output.name}"
        project.status = "Completed"
        project.render_progress = 100
        project.error_message = None
        job.status = "completed"
        job.progress = 100
        job.finished_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db.rollback()
        db_project = db.query(Project).filter(Project.id == job.project_id).first()
        if db_project:
            db_project.status = "Failed"
            db_project.render_progress = 0
            db_project.error_message = str(exc)
        job.status = "failed"
        job.error_message = str(exc)
        job.finished_at = datetime.now(timezone.utc)
        db.commit()
    finally:
        db.close()


def run_render_worker() -> None:
    while True:
        db = SessionLocal()
        try:
            job = (
                db.query(RenderJob)
                .filter(RenderJob.status == "queued")
                .order_by(RenderJob.id.asc())
                .first()
            )
            if job:
                job.status = "claimed"
                job.progress = 1
                db.commit()
                job_id = job.id
                db.close()
                _process_job(job_id)
                continue
        finally:
            db.close()
        time.sleep(settings.worker_poll_seconds)


def start_render_worker() -> threading.Thread | None:
    if not settings.start_render_worker:
        return None
    db = SessionLocal()
    try:
        db.query(RenderJob).filter(
            RenderJob.status.in_(["claimed", "processing"])
        ).update(
            {"status": "queued", "progress": 0},
            synchronize_session=False,
        )
        db.commit()
    finally:
        db.close()
    worker = threading.Thread(target=run_render_worker, name="render-worker", daemon=True)
    worker.start()
    return worker
