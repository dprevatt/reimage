"""Projects API routes."""
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from reimage.storage.project import Project

router = APIRouter(prefix="/projects", tags=["projects"])


class ProjectCreate(BaseModel):
    """Request body for creating a project."""
    name: str
    base_path: Optional[str] = None


class ProjectResponse(BaseModel):
    """Response for project details."""
    name: str
    path: str
    created_at: str
    palette_id: Optional[str] = None


class ProjectListResponse(BaseModel):
    """Response for listing projects."""
    projects: list[str]


def get_base_path(base_path: Optional[str]) -> Optional[Path]:
    """Convert base_path string to Path if provided."""
    return Path(base_path) if base_path else None


@router.post("", response_model=ProjectResponse)
async def create_project(data: ProjectCreate):
    """Create a new project.

    Args:
        data: Project creation data
    """
    try:
        project = Project.create(data.name, base_path=get_base_path(data.base_path))
        return ProjectResponse(
            name=project.name,
            path=str(project.path),
            created_at=project.created_at,
            palette_id=project.palette_id,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=ProjectListResponse)
async def list_projects(base_path: Optional[str] = None):
    """List all projects.

    Args:
        base_path: Base directory for projects
    """
    base = get_base_path(base_path)
    if base is None:
        base = Path.home() / ".reimage" / "projects"

    if not base.exists():
        return ProjectListResponse(projects=[])

    projects = [d.name for d in base.iterdir() if d.is_dir()]
    return ProjectListResponse(projects=sorted(projects))


@router.get("/{name}", response_model=ProjectResponse)
async def get_project(name: str, base_path: Optional[str] = None):
    """Get project details.

    Args:
        name: Project name
        base_path: Base directory for projects
    """
    try:
        project = Project.load(name, base_path=get_base_path(base_path))
        return ProjectResponse(
            name=project.name,
            path=str(project.path),
            created_at=project.created_at,
            palette_id=project.palette_id,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
