"""API routes for template operations."""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from reimage.core.templates import Template, TemplateLibrary, TemplateSummary
from reimage.storage.project import Project

router = APIRouter(prefix="/templates", tags=["templates"])


class TemplateSummaryResponse(BaseModel):
    """Template summary for listings."""
    id: str
    name: str
    category: str
    tags: List[str]


class TemplateListResponse(BaseModel):
    """Response for template listing."""
    templates: List[TemplateSummaryResponse]


class CategoriesResponse(BaseModel):
    """Response for category listing."""
    categories: List[str]


class LayerResponse(BaseModel):
    """Layer information."""
    id: str
    type: str
    content: str
    position: Dict[str, int]
    size: Optional[Dict[str, int]] = None
    style: Optional[Dict[str, Any]] = None
    visible: bool
    editable: Optional[Dict[str, Any]] = None


class CanvasResponse(BaseModel):
    """Canvas configuration."""
    width: int
    height: int
    background: str


class TemplateDetailResponse(BaseModel):
    """Full template details."""
    id: str
    name: str
    category: str
    tags: List[str]
    canvas: CanvasResponse
    layers: List[LayerResponse]


class RenderRequest(BaseModel):
    """Request body for rendering a template."""
    format: str = "png"  # "png" or "svg"
    scale: float = 1.0
    customizations: Dict[str, Dict[str, Any]] = {}


class SendToProjectRequest(BaseModel):
    """Request to send rendered template to a project."""
    project_id: str
    filename: str = "template.png"
    customizations: Dict[str, Dict[str, Any]] = {}
    scale: float = 1.0


class SendToProjectResponse(BaseModel):
    """Response after sending to project."""
    success: bool
    path: str
    message: str


@router.get("", response_model=TemplateListResponse)
async def list_templates(category: Optional[str] = None):
    """List all available templates."""
    templates = TemplateLibrary.list_templates(category=category)
    return TemplateListResponse(
        templates=[
            TemplateSummaryResponse(
                id=t.id,
                name=t.name,
                category=t.category,
                tags=t.tags,
            )
            for t in templates
        ]
    )


@router.get("/categories", response_model=CategoriesResponse)
async def list_categories():
    """List all template categories."""
    categories = TemplateLibrary.list_categories()
    return CategoriesResponse(categories=categories)


@router.get("/{template_id}", response_model=TemplateDetailResponse)
async def get_template(template_id: str):
    """Get a specific template by ID."""
    try:
        template = TemplateLibrary.get(template_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return TemplateDetailResponse(
        id=template.id,
        name=template.name,
        category=template.category,
        tags=template.tags,
        canvas=CanvasResponse(
            width=template.canvas.width,
            height=template.canvas.height,
            background=template.canvas.background,
        ),
        layers=[
            LayerResponse(
                id=layer.id,
                type=layer.type,
                content=layer.content,
                position=layer.position,
                size=layer.size,
                style=layer.style,
                visible=layer.visible,
                editable={
                    k: {"type": v.type, "default": v.default, "min": v.min, "max": v.max, "options": v.options}
                    for k, v in (layer.editable or {}).items()
                } if layer.editable else None,
            )
            for layer in template.layers
        ],
    )


@router.post("/{template_id}/render")
async def render_template(template_id: str, request: RenderRequest):
    """Render a template with optional customizations."""
    try:
        template = TemplateLibrary.get(template_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    # Apply customizations
    if request.customizations:
        template = template.customize(request.customizations)

    # Render based on format
    if request.format == "svg":
        svg_content = template.render_svg()
        return Response(
            content=svg_content,
            media_type="image/svg+xml",
        )
    else:  # png
        png_bytes = template.render_png(scale=request.scale)
        return Response(
            content=png_bytes,
            media_type="image/png",
        )


@router.post("/{template_id}/to-project", response_model=SendToProjectResponse)
async def send_to_project(template_id: str, request: SendToProjectRequest):
    """Render a template and add it to a project."""
    try:
        template = TemplateLibrary.get(template_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    # Get the project
    try:
        project = Project.load(request.project_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=f"Project not found: {request.project_id}")

    # Apply customizations and render
    if request.customizations:
        template = template.customize(request.customizations)

    png_bytes = template.render_png(scale=request.scale)

    # Save to project's originals folder
    output_path = project.originals_path / request.filename
    output_path.write_bytes(png_bytes)

    return SendToProjectResponse(
        success=True,
        path=str(output_path),
        message=f"Template saved to {request.filename}",
    )
