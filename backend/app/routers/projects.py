from fastapi import APIRouter

router = APIRouter(prefix="/projects")

projects_db = [
    {"id": 1, "name": "Product Launch Reel", "status": "Completed", "mode": "text"},
    {"id": 2, "name": "Marketing Story", "status": "Processing", "mode": "blog"},
    {"id": 3, "name": "YouTube Shorts", "status": "Queued", "mode": "url"},
]


@router.get("")
def list_projects():
    return {"items": projects_db}


@router.post("")
def create_project(payload: dict):
    new_project = {"id": len(projects_db) + 1, **payload}
    projects_db.append(new_project)
    return new_project


@router.patch("/{project_id}")
def update_project(project_id: int, payload: dict):
    for item in projects_db:
        if item["id"] == project_id:
            item.update(payload)
            return item
    return {"error": "Project not found"}


@router.delete("/{project_id}")
def delete_project(project_id: int):
    global projects_db
    projects_db = [item for item in projects_db if item["id"] != project_id]
    return {"deleted": True, "project_id": project_id}
