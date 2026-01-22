"""Projects API routes."""
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, HTTPException, UploadFile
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


class ImageUploadResponse(BaseModel):
    """Response for image upload."""
    path: str
    filename: str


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


@router.post("/{name}/images", response_model=ImageUploadResponse)
async def upload_image(
    name: str,
    file: UploadFile = File(...),
    base_path: Optional[str] = None,
):
    """Upload an image to a project.

    Args:
        name: Project name
        file: Image file to upload
        base_path: Base directory for projects
    """
    try:
        project = Project.load(name, base_path=get_base_path(base_path))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    # Save uploaded file to temp location first
    content = await file.read()
    with tempfile.NamedTemporaryFile(
        suffix=Path(file.filename).suffix,
        delete=False,
    ) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        # Add to project
        added_path = project.add_image(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)

    return ImageUploadResponse(
        path=str(added_path),
        filename=added_path.name,
    )
