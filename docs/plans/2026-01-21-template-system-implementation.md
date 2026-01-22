# Template System Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a template-based graphics generation system for logos, social media graphics, brand assets, and decorative patterns with moderate customization and export/project integration.

**Architecture:** JSON template definitions with SVG layers, Python rendering service using cairosvg/svgwrite, FastAPI endpoints, React editor with live preview.

**Tech Stack:** Python (cairosvg, svgwrite), FastAPI, React, TypeScript, Tailwind CSS

---

## Task 1: Add Dependencies

**Files:**
- Modify: `pyproject.toml`

**Step 1: Add cairosvg and svgwrite dependencies**

Add to `[project.dependencies]` section in pyproject.toml:
```toml
"cairosvg>=2.7.0",
"svgwrite>=1.4.0",
```

**Step 2: Install dependencies**

Run: `cd /home/dprevatt/Projects/ReImage/.worktrees/initial-implementation && pip install -e .`
Expected: Successfully installed with new dependencies

**Step 3: Verify imports work**

Run: `python -c "import cairosvg; import svgwrite; print('OK')"`
Expected: `OK`

**Step 4: Commit**

```bash
git add pyproject.toml
git commit -m "deps: add cairosvg and svgwrite for template rendering"
```

---

## Task 2: Create Template Data Models

**Files:**
- Create: `reimage/core/templates.py`
- Create: `tests/core/test_templates.py`

**Step 1: Write failing test for CanvasConfig**

```python
# tests/core/test_templates.py
"""Tests for template system."""
import pytest
from reimage.core.templates import CanvasConfig


def test_canvas_config_defaults():
    """Test CanvasConfig with default background."""
    canvas = CanvasConfig(width=400, height=200)
    assert canvas.width == 400
    assert canvas.height == 200
    assert canvas.background == "#ffffff"


def test_canvas_config_transparent():
    """Test CanvasConfig with transparent background."""
    canvas = CanvasConfig(width=100, height=100, background="transparent")
    assert canvas.background == "transparent"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_templates.py -v`
Expected: FAIL with "cannot import name 'CanvasConfig'"

**Step 3: Write minimal implementation**

```python
# reimage/core/templates.py
"""Template system for graphics generation."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CanvasConfig:
    """Canvas configuration for a template."""
    width: int
    height: int
    background: str = "#ffffff"
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_templates.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add reimage/core/templates.py tests/core/test_templates.py
git commit -m "feat(templates): add CanvasConfig dataclass"
```

---

## Task 3: Add EditableProperty and Layer Models

**Files:**
- Modify: `reimage/core/templates.py`
- Modify: `tests/core/test_templates.py`

**Step 1: Write failing tests for Layer**

Add to `tests/core/test_templates.py`:
```python
from reimage.core.templates import CanvasConfig, Layer, EditableProperty


def test_layer_svg_type():
    """Test SVG layer creation."""
    layer = Layer(
        id="icon",
        type="svg",
        content="<svg></svg>",
        position={"x": 40, "y": 50},
        size={"width": 100, "height": 100},
    )
    assert layer.id == "icon"
    assert layer.type == "svg"
    assert layer.visible is True


def test_layer_text_type():
    """Test text layer creation."""
    layer = Layer(
        id="title",
        type="text",
        content="Hello",
        position={"x": 0, "y": 0},
        style={"fontFamily": "Inter", "fontSize": 24, "fill": "#000000"},
    )
    assert layer.type == "text"
    assert layer.style["fontFamily"] == "Inter"


def test_editable_property_color():
    """Test editable color property."""
    prop = EditableProperty(type="color", default="#3B82F6")
    assert prop.type == "color"
    assert prop.default == "#3B82F6"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_templates.py::test_layer_svg_type -v`
Expected: FAIL with "cannot import name 'Layer'"

**Step 3: Write minimal implementation**

Add to `reimage/core/templates.py`:
```python
from typing import Optional, Dict, Any, List


@dataclass
class EditableProperty:
    """Defines an editable property with constraints."""
    type: str  # "color", "text", "number", "select"
    default: Optional[Any] = None
    min: Optional[float] = None
    max: Optional[float] = None
    options: Optional[List[str]] = None


@dataclass
class Layer:
    """A layer in a template."""
    id: str
    type: str  # "svg" or "text"
    content: str
    position: Dict[str, int]
    size: Optional[Dict[str, int]] = None
    style: Optional[Dict[str, Any]] = None
    visible: bool = True
    editable: Optional[Dict[str, EditableProperty]] = None
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_templates.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add reimage/core/templates.py tests/core/test_templates.py
git commit -m "feat(templates): add Layer and EditableProperty models"
```

---

## Task 4: Add Template Model with Load/Customize

**Files:**
- Modify: `reimage/core/templates.py`
- Modify: `tests/core/test_templates.py`
- Create: `reimage/templates/` directory
- Create: `reimage/templates/manifest.json`
- Create: `reimage/templates/logos/minimal-icon-text.json`

**Step 1: Create template directory structure and sample template**

Create directories:
```bash
mkdir -p reimage/templates/logos
```

Create `reimage/templates/manifest.json`:
```json
{
  "version": "1.0",
  "templates": [
    {
      "id": "minimal-icon-text",
      "category": "logos",
      "file": "logos/minimal-icon-text.json"
    }
  ]
}
```

Create `reimage/templates/logos/minimal-icon-text.json`:
```json
{
  "id": "minimal-icon-text",
  "name": "Minimal Icon + Text",
  "category": "logos",
  "tags": ["minimal", "modern", "tech"],
  "canvas": {
    "width": 400,
    "height": 200,
    "background": "#ffffff"
  },
  "layers": [
    {
      "id": "icon",
      "type": "svg",
      "content": "<rect width=\"80\" height=\"80\" rx=\"16\" fill=\"currentColor\"/>",
      "position": {"x": 40, "y": 60},
      "size": {"width": 80, "height": 80},
      "visible": true,
      "editable": {
        "fill": {"type": "color", "default": "#3B82F6"}
      }
    },
    {
      "id": "company-name",
      "type": "text",
      "content": "Company",
      "position": {"x": 140, "y": 115},
      "style": {
        "fontFamily": "sans-serif",
        "fontSize": 48,
        "fontWeight": 700,
        "fill": "#1F2937"
      },
      "visible": true,
      "editable": {
        "content": {"type": "text", "default": "Company"},
        "fill": {"type": "color", "default": "#1F2937"},
        "fontSize": {"type": "number", "default": 48, "min": 24, "max": 72}
      }
    }
  ]
}
```

**Step 2: Write failing test for Template.load**

Add to `tests/core/test_templates.py`:
```python
def test_template_load():
    """Test loading a template from file."""
    template = Template.load("minimal-icon-text")
    assert template.id == "minimal-icon-text"
    assert template.name == "Minimal Icon + Text"
    assert template.category == "logos"
    assert len(template.layers) == 2


def test_template_load_not_found():
    """Test loading non-existent template raises error."""
    with pytest.raises(ValueError, match="Template not found"):
        Template.load("nonexistent-template")
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/core/test_templates.py::test_template_load -v`
Expected: FAIL with "cannot import name 'Template'"

**Step 4: Write Template class implementation**

Add to `reimage/core/templates.py`:
```python
import json
from pathlib import Path


def _get_templates_dir() -> Path:
    """Get the templates directory path."""
    return Path(__file__).parent.parent / "templates"


@dataclass
class Template:
    """A graphics template with layers and editable properties."""
    id: str
    name: str
    category: str
    tags: List[str]
    canvas: CanvasConfig
    layers: List[Layer]

    @classmethod
    def load(cls, template_id: str) -> "Template":
        """Load a template by ID."""
        templates_dir = _get_templates_dir()
        manifest_path = templates_dir / "manifest.json"

        if not manifest_path.exists():
            raise ValueError(f"Template manifest not found at {manifest_path}")

        with open(manifest_path) as f:
            manifest = json.load(f)

        # Find template in manifest
        template_entry = None
        for entry in manifest.get("templates", []):
            if entry["id"] == template_id:
                template_entry = entry
                break

        if template_entry is None:
            raise ValueError(f"Template not found: {template_id}")

        # Load template file
        template_path = templates_dir / template_entry["file"]
        with open(template_path) as f:
            data = json.load(f)

        # Parse layers
        layers = []
        for layer_data in data.get("layers", []):
            editable = None
            if "editable" in layer_data:
                editable = {
                    k: EditableProperty(**v) if isinstance(v, dict) else EditableProperty(type="boolean", default=v)
                    for k, v in layer_data["editable"].items()
                }
            layers.append(Layer(
                id=layer_data["id"],
                type=layer_data["type"],
                content=layer_data["content"],
                position=layer_data["position"],
                size=layer_data.get("size"),
                style=layer_data.get("style"),
                visible=layer_data.get("visible", True),
                editable=editable,
            ))

        return cls(
            id=data["id"],
            name=data["name"],
            category=data["category"],
            tags=data.get("tags", []),
            canvas=CanvasConfig(**data["canvas"]),
            layers=layers,
        )

    def customize(self, overrides: Dict[str, Dict[str, Any]]) -> "Template":
        """Create a customized copy of this template.

        Args:
            overrides: Dict mapping layer_id to property overrides.
                       e.g., {"company-name": {"content": "MyBrand", "fill": "#FF0000"}}

        Returns:
            New Template with customizations applied.
        """
        import copy
        new_layers = []
        for layer in self.layers:
            new_layer = copy.deepcopy(layer)
            if layer.id in overrides:
                layer_overrides = overrides[layer.id]
                if "content" in layer_overrides:
                    new_layer.content = layer_overrides["content"]
                if "visible" in layer_overrides:
                    new_layer.visible = layer_overrides["visible"]
                if new_layer.style and any(k in layer_overrides for k in ["fill", "fontSize", "fontFamily", "fontWeight"]):
                    new_layer.style = {**new_layer.style}
                    for key in ["fill", "fontSize", "fontFamily", "fontWeight"]:
                        if key in layer_overrides:
                            new_layer.style[key] = layer_overrides[key]
            new_layers.append(new_layer)

        return Template(
            id=self.id,
            name=self.name,
            category=self.category,
            tags=self.tags,
            canvas=self.canvas,
            layers=new_layers,
        )
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/core/test_templates.py -v`
Expected: All PASS

**Step 6: Commit**

```bash
git add reimage/core/templates.py tests/core/test_templates.py reimage/templates/
git commit -m "feat(templates): add Template model with load and customize"
```

---

## Task 5: Add Template.render_svg Method

**Files:**
- Modify: `reimage/core/templates.py`
- Modify: `tests/core/test_templates.py`

**Step 1: Write failing test for render_svg**

Add to `tests/core/test_templates.py`:
```python
def test_template_render_svg():
    """Test rendering template to SVG string."""
    template = Template.load("minimal-icon-text")
    svg = template.render_svg()
    assert svg.startswith("<?xml")
    assert 'width="400"' in svg
    assert 'height="200"' in svg
    assert "Company" in svg


def test_template_render_svg_customized():
    """Test rendering customized template."""
    template = Template.load("minimal-icon-text")
    customized = template.customize({
        "company-name": {"content": "MyBrand"}
    })
    svg = customized.render_svg()
    assert "MyBrand" in svg
    assert "Company" not in svg
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_templates.py::test_template_render_svg -v`
Expected: FAIL with "has no attribute 'render_svg'"

**Step 3: Write render_svg implementation**

Add to Template class in `reimage/core/templates.py`:
```python
    def render_svg(self) -> str:
        """Render the template to an SVG string."""
        import svgwrite

        dwg = svgwrite.Drawing(
            size=(f"{self.canvas.width}px", f"{self.canvas.height}px"),
            viewBox=f"0 0 {self.canvas.width} {self.canvas.height}",
        )

        # Add background
        if self.canvas.background != "transparent":
            dwg.add(dwg.rect(
                insert=(0, 0),
                size=(self.canvas.width, self.canvas.height),
                fill=self.canvas.background,
            ))

        # Render layers
        for layer in self.layers:
            if not layer.visible:
                continue

            if layer.type == "svg":
                # Wrap SVG content in a group with position
                fill = "#000000"
                if layer.editable and "fill" in layer.editable:
                    fill = layer.editable["fill"].default

                # Create group for positioning
                g = dwg.g(transform=f"translate({layer.position['x']}, {layer.position['y']})")
                # Parse and add the SVG content with fill applied
                svg_content = layer.content.replace("currentColor", fill)
                g.add(dwg.raw(svg_content))
                dwg.add(g)

            elif layer.type == "text":
                style = layer.style or {}
                text = dwg.text(
                    layer.content,
                    insert=(layer.position["x"], layer.position["y"]),
                    fill=style.get("fill", "#000000"),
                    font_family=style.get("fontFamily", "sans-serif"),
                    font_size=f"{style.get('fontSize', 16)}px",
                    font_weight=style.get("fontWeight", 400),
                )
                dwg.add(text)

        return dwg.tostring()
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/core/test_templates.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add reimage/core/templates.py tests/core/test_templates.py
git commit -m "feat(templates): add render_svg method"
```

---

## Task 6: Add Template.render_png Method

**Files:**
- Modify: `reimage/core/templates.py`
- Modify: `tests/core/test_templates.py`

**Step 1: Write failing test for render_png**

Add to `tests/core/test_templates.py`:
```python
def test_template_render_png():
    """Test rendering template to PNG bytes."""
    template = Template.load("minimal-icon-text")
    png_bytes = template.render_png()
    assert isinstance(png_bytes, bytes)
    assert png_bytes[:8] == b'\x89PNG\r\n\x1a\n'  # PNG magic bytes


def test_template_render_png_scaled():
    """Test rendering PNG at different scale."""
    template = Template.load("minimal-icon-text")
    png_1x = template.render_png(scale=1.0)
    png_2x = template.render_png(scale=2.0)
    # 2x should be larger
    assert len(png_2x) > len(png_1x)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_templates.py::test_template_render_png -v`
Expected: FAIL with "has no attribute 'render_png'"

**Step 3: Write render_png implementation**

Add to Template class in `reimage/core/templates.py`:
```python
    def render_png(self, scale: float = 1.0) -> bytes:
        """Render the template to PNG bytes.

        Args:
            scale: Scale factor (1.0 = original size, 2.0 = 2x resolution)

        Returns:
            PNG image as bytes.
        """
        import cairosvg

        svg_string = self.render_svg()
        output_width = int(self.canvas.width * scale)
        output_height = int(self.canvas.height * scale)

        return cairosvg.svg2png(
            bytestring=svg_string.encode('utf-8'),
            output_width=output_width,
            output_height=output_height,
        )
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/core/test_templates.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add reimage/core/templates.py tests/core/test_templates.py
git commit -m "feat(templates): add render_png method"
```

---

## Task 7: Add TemplateLibrary Class

**Files:**
- Modify: `reimage/core/templates.py`
- Modify: `tests/core/test_templates.py`

**Step 1: Write failing tests for TemplateLibrary**

Add to `tests/core/test_templates.py`:
```python
from reimage.core.templates import TemplateLibrary, TemplateSummary


def test_template_library_list_categories():
    """Test listing template categories."""
    categories = TemplateLibrary.list_categories()
    assert "logos" in categories


def test_template_library_list_templates():
    """Test listing all templates."""
    templates = TemplateLibrary.list_templates()
    assert len(templates) >= 1
    assert all(isinstance(t, TemplateSummary) for t in templates)


def test_template_library_list_templates_by_category():
    """Test listing templates filtered by category."""
    templates = TemplateLibrary.list_templates(category="logos")
    assert all(t.category == "logos" for t in templates)


def test_template_library_search():
    """Test searching templates."""
    results = TemplateLibrary.search("minimal")
    assert len(results) >= 1


def test_template_library_get():
    """Test getting a template by ID."""
    template = TemplateLibrary.get("minimal-icon-text")
    assert template.id == "minimal-icon-text"
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/core/test_templates.py::test_template_library_list_categories -v`
Expected: FAIL with "cannot import name 'TemplateLibrary'"

**Step 3: Write TemplateLibrary implementation**

Add to `reimage/core/templates.py`:
```python
@dataclass
class TemplateSummary:
    """Summary info for a template (used in listings)."""
    id: str
    name: str
    category: str
    tags: List[str]


class TemplateLibrary:
    """Browse and search available templates."""

    @staticmethod
    def list_categories() -> List[str]:
        """List all available template categories."""
        templates_dir = _get_templates_dir()
        manifest_path = templates_dir / "manifest.json"

        if not manifest_path.exists():
            return []

        with open(manifest_path) as f:
            manifest = json.load(f)

        categories = set()
        for entry in manifest.get("templates", []):
            categories.add(entry["category"])

        return sorted(categories)

    @staticmethod
    def list_templates(category: Optional[str] = None) -> List[TemplateSummary]:
        """List all templates, optionally filtered by category."""
        templates_dir = _get_templates_dir()
        manifest_path = templates_dir / "manifest.json"

        if not manifest_path.exists():
            return []

        with open(manifest_path) as f:
            manifest = json.load(f)

        results = []
        for entry in manifest.get("templates", []):
            if category and entry["category"] != category:
                continue

            # Load template to get full info
            template_path = templates_dir / entry["file"]
            with open(template_path) as f:
                data = json.load(f)

            results.append(TemplateSummary(
                id=data["id"],
                name=data["name"],
                category=data["category"],
                tags=data.get("tags", []),
            ))

        return results

    @staticmethod
    def search(query: str, tags: Optional[List[str]] = None) -> List[TemplateSummary]:
        """Search templates by query string and optional tags."""
        all_templates = TemplateLibrary.list_templates()
        query_lower = query.lower()

        results = []
        for template in all_templates:
            # Match against name, category, or tags
            if (query_lower in template.name.lower() or
                query_lower in template.category.lower() or
                any(query_lower in tag.lower() for tag in template.tags)):

                # If tags filter specified, check those too
                if tags:
                    if not any(t in template.tags for t in tags):
                        continue

                results.append(template)

        return results

    @staticmethod
    def get(template_id: str) -> Template:
        """Get a template by ID."""
        return Template.load(template_id)
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/core/test_templates.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add reimage/core/templates.py tests/core/test_templates.py
git commit -m "feat(templates): add TemplateLibrary for browsing and searching"
```

---

## Task 8: Create Templates API Router

**Files:**
- Create: `reimage/api/routes/templates.py`
- Create: `tests/api/test_templates_api.py`
- Modify: `reimage/api/main.py`

**Step 1: Write failing tests for API endpoints**

Create `tests/api/test_templates_api.py`:
```python
"""Tests for templates API endpoints."""
import pytest
from fastapi.testclient import TestClient

from reimage.api.main import app

client = TestClient(app)


def test_list_templates():
    """Test listing all templates."""
    response = client.get("/templates")
    assert response.status_code == 200
    data = response.json()
    assert "templates" in data
    assert len(data["templates"]) >= 1


def test_list_categories():
    """Test listing template categories."""
    response = client.get("/templates/categories")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert "logos" in data["categories"]


def test_get_template():
    """Test getting a specific template."""
    response = client.get("/templates/minimal-icon-text")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "minimal-icon-text"
    assert "layers" in data


def test_get_template_not_found():
    """Test getting non-existent template."""
    response = client.get("/templates/nonexistent")
    assert response.status_code == 404


def test_render_template_png():
    """Test rendering template to PNG."""
    response = client.post(
        "/templates/minimal-icon-text/render",
        json={"format": "png", "customizations": {}}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"


def test_render_template_svg():
    """Test rendering template to SVG."""
    response = client.post(
        "/templates/minimal-icon-text/render",
        json={"format": "svg", "customizations": {}}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"


def test_render_template_with_customizations():
    """Test rendering with custom text."""
    response = client.post(
        "/templates/minimal-icon-text/render",
        json={
            "format": "svg",
            "customizations": {
                "company-name": {"content": "TestBrand"}
            }
        }
    )
    assert response.status_code == 200
    assert b"TestBrand" in response.content
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/api/test_templates_api.py -v`
Expected: FAIL with 404 (route not found)

**Step 3: Create the API router**

Create `reimage/api/routes/templates.py`:
```python
"""API routes for template operations."""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from reimage.core.templates import Template, TemplateLibrary, TemplateSummary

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
```

**Step 4: Register the router in main.py**

Add to `reimage/api/main.py` imports:
```python
from reimage.api.routes import templates
```

Add after other router includes:
```python
app.include_router(templates.router)
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/api/test_templates_api.py -v`
Expected: All PASS

**Step 6: Commit**

```bash
git add reimage/api/routes/templates.py tests/api/test_templates_api.py reimage/api/main.py
git commit -m "feat(api): add templates API router"
```

---

## Task 9: Add More Starter Templates

**Files:**
- Modify: `reimage/templates/manifest.json`
- Create: `reimage/templates/logos/monogram-circle.json`
- Create: `reimage/templates/social/instagram-post.json`
- Create: `reimage/templates/brand/app-icon.json`
- Create: `reimage/templates/abstract/gradient-background.json`

**Step 1: Create social and brand directories**

```bash
mkdir -p reimage/templates/social reimage/templates/brand reimage/templates/abstract
```

**Step 2: Create monogram-circle.json**

Create `reimage/templates/logos/monogram-circle.json`:
```json
{
  "id": "monogram-circle",
  "name": "Monogram Circle",
  "category": "logos",
  "tags": ["monogram", "circle", "initial", "minimal"],
  "canvas": {
    "width": 200,
    "height": 200,
    "background": "transparent"
  },
  "layers": [
    {
      "id": "circle-bg",
      "type": "svg",
      "content": "<circle cx=\"100\" cy=\"100\" r=\"90\" fill=\"currentColor\"/>",
      "position": {"x": 0, "y": 0},
      "size": {"width": 200, "height": 200},
      "visible": true,
      "editable": {
        "fill": {"type": "color", "default": "#3B82F6"}
      }
    },
    {
      "id": "monogram",
      "type": "text",
      "content": "A",
      "position": {"x": 100, "y": 130},
      "style": {
        "fontFamily": "sans-serif",
        "fontSize": 96,
        "fontWeight": 700,
        "fill": "#FFFFFF",
        "textAnchor": "middle"
      },
      "visible": true,
      "editable": {
        "content": {"type": "text", "default": "A"},
        "fill": {"type": "color", "default": "#FFFFFF"},
        "fontSize": {"type": "number", "default": 96, "min": 48, "max": 144}
      }
    }
  ]
}
```

**Step 3: Create instagram-post.json**

Create `reimage/templates/social/instagram-post.json`:
```json
{
  "id": "instagram-post",
  "name": "Instagram Post",
  "category": "social",
  "tags": ["instagram", "social", "square", "1080"],
  "canvas": {
    "width": 1080,
    "height": 1080,
    "background": "#F3F4F6"
  },
  "layers": [
    {
      "id": "headline",
      "type": "text",
      "content": "Your Headline",
      "position": {"x": 540, "y": 480},
      "style": {
        "fontFamily": "sans-serif",
        "fontSize": 72,
        "fontWeight": 700,
        "fill": "#1F2937",
        "textAnchor": "middle"
      },
      "visible": true,
      "editable": {
        "content": {"type": "text", "default": "Your Headline"},
        "fill": {"type": "color", "default": "#1F2937"},
        "fontSize": {"type": "number", "default": 72, "min": 36, "max": 120}
      }
    },
    {
      "id": "subtext",
      "type": "text",
      "content": "Add your description here",
      "position": {"x": 540, "y": 580},
      "style": {
        "fontFamily": "sans-serif",
        "fontSize": 36,
        "fontWeight": 400,
        "fill": "#6B7280",
        "textAnchor": "middle"
      },
      "visible": true,
      "editable": {
        "content": {"type": "text", "default": "Add your description here"},
        "fill": {"type": "color", "default": "#6B7280"},
        "fontSize": {"type": "number", "default": 36, "min": 24, "max": 60}
      }
    }
  ]
}
```

**Step 4: Create app-icon.json**

Create `reimage/templates/brand/app-icon.json`:
```json
{
  "id": "app-icon",
  "name": "App Icon",
  "category": "brand",
  "tags": ["app", "icon", "square", "mobile"],
  "canvas": {
    "width": 512,
    "height": 512,
    "background": "#3B82F6"
  },
  "layers": [
    {
      "id": "icon-shape",
      "type": "svg",
      "content": "<rect x=\"156\" y=\"156\" width=\"200\" height=\"200\" rx=\"20\" fill=\"currentColor\"/>",
      "position": {"x": 0, "y": 0},
      "size": {"width": 512, "height": 512},
      "visible": true,
      "editable": {
        "fill": {"type": "color", "default": "#FFFFFF"}
      }
    }
  ]
}
```

**Step 5: Create gradient-background.json**

Create `reimage/templates/abstract/gradient-background.json`:
```json
{
  "id": "gradient-background",
  "name": "Gradient Background",
  "category": "abstract",
  "tags": ["gradient", "background", "colorful"],
  "canvas": {
    "width": 1920,
    "height": 1080,
    "background": "#667eea"
  },
  "layers": [
    {
      "id": "gradient-overlay",
      "type": "svg",
      "content": "<defs><linearGradient id=\"grad\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\"><stop offset=\"0%\" style=\"stop-color:#667eea\"/><stop offset=\"100%\" style=\"stop-color:#764ba2\"/></linearGradient></defs><rect width=\"1920\" height=\"1080\" fill=\"url(#grad)\"/>",
      "position": {"x": 0, "y": 0},
      "size": {"width": 1920, "height": 1080},
      "visible": true,
      "editable": {}
    }
  ]
}
```

**Step 6: Update manifest.json**

Replace `reimage/templates/manifest.json`:
```json
{
  "version": "1.0",
  "templates": [
    {
      "id": "minimal-icon-text",
      "category": "logos",
      "file": "logos/minimal-icon-text.json"
    },
    {
      "id": "monogram-circle",
      "category": "logos",
      "file": "logos/monogram-circle.json"
    },
    {
      "id": "instagram-post",
      "category": "social",
      "file": "social/instagram-post.json"
    },
    {
      "id": "app-icon",
      "category": "brand",
      "file": "brand/app-icon.json"
    },
    {
      "id": "gradient-background",
      "category": "abstract",
      "file": "abstract/gradient-background.json"
    }
  ]
}
```

**Step 7: Run tests to verify templates load**

Run: `pytest tests/core/test_templates.py tests/api/test_templates_api.py -v`
Expected: All PASS

**Step 8: Commit**

```bash
git add reimage/templates/
git commit -m "feat(templates): add starter template library with 5 templates"
```

---

## Task 10: Create Frontend TemplateLibrary Component

**Files:**
- Create: `web/src/components/templates/TemplateLibrary.tsx`
- Create: `web/src/components/templates/index.ts`
- Modify: `web/src/api/client.ts`

**Step 1: Add templates API functions to client**

Add to `web/src/api/client.ts`:
```typescript
// Template types
export interface TemplateSummary {
  id: string;
  name: string;
  category: string;
  tags: string[];
}

export interface TemplateListResponse {
  templates: TemplateSummary[];
}

export interface CategoriesResponse {
  categories: string[];
}

// Template API functions
export async function listTemplates(category?: string): Promise<TemplateSummary[]> {
  const params = category ? { category } : {};
  const response = await api.get<TemplateListResponse>('/templates', { params });
  return response.data.templates;
}

export async function listCategories(): Promise<string[]> {
  const response = await api.get<CategoriesResponse>('/templates/categories');
  return response.data.categories;
}

export async function getTemplatePreviewUrl(templateId: string): string {
  return `/api/templates/${templateId}/render`;
}
```

**Step 2: Create TemplateLibrary component**

Create `web/src/components/templates/TemplateLibrary.tsx`:
```typescript
import { useState, useEffect } from 'react';
import * as api from '../../api/client';
import type { TemplateSummary } from '../../api/client';

interface TemplateLibraryProps {
  onSelectTemplate: (templateId: string) => void;
}

export function TemplateLibrary({ onSelectTemplate }: TemplateLibraryProps) {
  const [templates, setTemplates] = useState<TemplateSummary[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        setLoading(true);
        const [cats, tmpl] = await Promise.all([
          api.listCategories(),
          api.listTemplates(selectedCategory || undefined),
        ]);
        setCategories(cats);
        setTemplates(tmpl);
        setError(null);
      } catch (err) {
        setError('Failed to load templates');
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [selectedCategory]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading templates...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-red-500">{error}</div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Template Library</h2>

      {/* Category Filter */}
      <div className="flex gap-2 mb-6 flex-wrap">
        <button
          onClick={() => setSelectedCategory(null)}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
            selectedCategory === null
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          All
        </button>
        {categories.map((category) => (
          <button
            key={category}
            onClick={() => setSelectedCategory(category)}
            className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-colors ${
              selectedCategory === category
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {category}
          </button>
        ))}
      </div>

      {/* Template Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {templates.map((template) => (
          <button
            key={template.id}
            onClick={() => onSelectTemplate(template.id)}
            className="group bg-white rounded-xl border border-gray-200 overflow-hidden hover:border-blue-500 hover:shadow-lg transition-all text-left"
          >
            {/* Preview */}
            <div className="aspect-video bg-gray-100 flex items-center justify-center">
              <span className="text-gray-400 text-sm">Preview</span>
            </div>

            {/* Info */}
            <div className="p-3">
              <h3 className="font-medium text-gray-800 group-hover:text-blue-600 transition-colors">
                {template.name}
              </h3>
              <p className="text-xs text-gray-500 capitalize mt-1">
                {template.category}
              </p>
              {template.tags.length > 0 && (
                <div className="flex gap-1 mt-2 flex-wrap">
                  {template.tags.slice(0, 3).map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </button>
        ))}
      </div>

      {templates.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          No templates found in this category.
        </div>
      )}
    </div>
  );
}
```

**Step 3: Create index export**

Create `web/src/components/templates/index.ts`:
```typescript
export { TemplateLibrary } from './TemplateLibrary';
```

**Step 4: Verify TypeScript compiles**

Run: `cd web && npm run build`
Expected: Build succeeds

**Step 5: Commit**

```bash
git add web/src/components/templates/ web/src/api/client.ts
git commit -m "feat(frontend): add TemplateLibrary component"
```

---

## Task 11: Create Frontend TemplateEditor Component

**Files:**
- Create: `web/src/components/templates/TemplateEditor.tsx`
- Modify: `web/src/components/templates/index.ts`
- Modify: `web/src/api/client.ts`

**Step 1: Add template detail types and API to client**

Add to `web/src/api/client.ts`:
```typescript
export interface EditableProperty {
  type: string;
  default?: string | number;
  min?: number;
  max?: number;
  options?: string[];
}

export interface TemplateLayer {
  id: string;
  type: string;
  content: string;
  position: { x: number; y: number };
  size?: { width: number; height: number };
  style?: Record<string, string | number>;
  visible: boolean;
  editable?: Record<string, EditableProperty>;
}

export interface TemplateCanvas {
  width: number;
  height: number;
  background: string;
}

export interface TemplateDetail {
  id: string;
  name: string;
  category: string;
  tags: string[];
  canvas: TemplateCanvas;
  layers: TemplateLayer[];
}

export async function getTemplate(templateId: string): Promise<TemplateDetail> {
  const response = await api.get<TemplateDetail>(`/templates/${templateId}`);
  return response.data;
}

export async function renderTemplate(
  templateId: string,
  format: 'png' | 'svg',
  customizations: Record<string, Record<string, string | number>>,
  scale: number = 1.0
): Promise<Blob> {
  const response = await api.post(
    `/templates/${templateId}/render`,
    { format, customizations, scale },
    { responseType: 'blob' }
  );
  return response.data;
}
```

**Step 2: Create TemplateEditor component**

Create `web/src/components/templates/TemplateEditor.tsx`:
```typescript
import { useState, useEffect, useCallback } from 'react';
import * as api from '../../api/client';
import type { TemplateDetail } from '../../api/client';

interface TemplateEditorProps {
  templateId: string;
  onBack: () => void;
  onExport?: (blob: Blob, filename: string) => void;
}

type Customizations = Record<string, Record<string, string | number>>;

export function TemplateEditor({ templateId, onBack, onExport }: TemplateEditorProps) {
  const [template, setTemplate] = useState<TemplateDetail | null>(null);
  const [customizations, setCustomizations] = useState<Customizations>({});
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [rendering, setRendering] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load template
  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const tmpl = await api.getTemplate(templateId);
        setTemplate(tmpl);

        // Initialize customizations from defaults
        const initial: Customizations = {};
        for (const layer of tmpl.layers) {
          if (layer.editable) {
            initial[layer.id] = {};
            for (const [key, prop] of Object.entries(layer.editable)) {
              if (prop.default !== undefined) {
                initial[layer.id][key] = prop.default;
              }
            }
          }
        }
        setCustomizations(initial);
        setError(null);
      } catch (err) {
        setError('Failed to load template');
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [templateId]);

  // Update preview when customizations change
  const updatePreview = useCallback(async () => {
    if (!template) return;
    try {
      setRendering(true);
      const blob = await api.renderTemplate(templateId, 'svg', customizations);
      const url = URL.createObjectURL(blob);
      setPreviewUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return url;
      });
    } catch (err) {
      console.error('Preview failed:', err);
    } finally {
      setRendering(false);
    }
  }, [template, templateId, customizations]);

  useEffect(() => {
    updatePreview();
  }, [updatePreview]);

  // Cleanup
  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const updateLayerProperty = (layerId: string, key: string, value: string | number) => {
    setCustomizations((prev) => ({
      ...prev,
      [layerId]: {
        ...(prev[layerId] || {}),
        [key]: value,
      },
    }));
  };

  const handleExport = async (format: 'png' | 'svg') => {
    if (!template) return;
    try {
      const blob = await api.renderTemplate(templateId, format, customizations, format === 'png' ? 2.0 : 1.0);
      const filename = `${template.name.toLowerCase().replace(/\s+/g, '-')}.${format}`;

      if (onExport) {
        onExport(blob, filename);
      } else {
        // Download directly
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Export failed:', err);
      alert('Export failed. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-gray-500">Loading template...</div>
      </div>
    );
  }

  if (error || !template) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-4">
        <div className="text-red-500">{error || 'Template not found'}</div>
        <button onClick={onBack} className="text-blue-600 hover:underline">
          Back to Library
        </button>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b bg-white">
        <div className="flex items-center gap-4">
          <button
            onClick={onBack}
            className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </button>
          <h2 className="text-lg font-semibold text-gray-800">{template.name}</h2>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => handleExport('svg')}
            className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            Export SVG
          </button>
          <button
            onClick={() => handleExport('png')}
            className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Export PNG
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Preview */}
        <div className="flex-1 bg-gray-100 p-6 flex items-center justify-center overflow-auto">
          <div
            className="bg-white shadow-lg"
            style={{
              width: Math.min(template.canvas.width, 800),
              aspectRatio: `${template.canvas.width} / ${template.canvas.height}`,
            }}
          >
            {previewUrl ? (
              <img
                src={previewUrl}
                alt="Template preview"
                className="w-full h-full object-contain"
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-gray-400">
                {rendering ? 'Rendering...' : 'No preview'}
              </div>
            )}
          </div>
        </div>

        {/* Property Panel */}
        <div className="w-80 bg-white border-l overflow-y-auto">
          <div className="p-4">
            <h3 className="font-semibold text-gray-800 mb-4">Properties</h3>

            {template.layers.map((layer) => {
              if (!layer.editable || Object.keys(layer.editable).length === 0) {
                return null;
              }

              return (
                <div key={layer.id} className="mb-6">
                  <h4 className="text-sm font-medium text-gray-600 mb-3 capitalize">
                    {layer.id.replace(/-/g, ' ')}
                  </h4>

                  {Object.entries(layer.editable).map(([key, prop]) => (
                    <div key={key} className="mb-3">
                      <label className="block text-xs text-gray-500 mb-1 capitalize">
                        {key.replace(/([A-Z])/g, ' $1').trim()}
                      </label>

                      {prop.type === 'color' && (
                        <div className="flex gap-2">
                          <input
                            type="color"
                            value={String(customizations[layer.id]?.[key] || prop.default || '#000000')}
                            onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                            className="w-10 h-10 rounded cursor-pointer border"
                          />
                          <input
                            type="text"
                            value={String(customizations[layer.id]?.[key] || prop.default || '')}
                            onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                            className="flex-1 px-2 py-1 border rounded text-sm font-mono"
                          />
                        </div>
                      )}

                      {prop.type === 'text' && (
                        <input
                          type="text"
                          value={String(customizations[layer.id]?.[key] || prop.default || '')}
                          onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                          className="w-full px-3 py-2 border rounded-lg text-sm"
                        />
                      )}

                      {prop.type === 'number' && (
                        <div className="flex items-center gap-2">
                          <input
                            type="range"
                            min={prop.min || 0}
                            max={prop.max || 100}
                            value={Number(customizations[layer.id]?.[key] || prop.default || 0)}
                            onChange={(e) => updateLayerProperty(layer.id, key, Number(e.target.value))}
                            className="flex-1"
                          />
                          <span className="text-sm text-gray-600 w-12 text-right">
                            {customizations[layer.id]?.[key] || prop.default}
                          </span>
                        </div>
                      )}

                      {prop.type === 'select' && prop.options && (
                        <select
                          value={String(customizations[layer.id]?.[key] || prop.default || '')}
                          onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                          className="w-full px-3 py-2 border rounded-lg text-sm"
                        >
                          {prop.options.map((opt) => (
                            <option key={opt} value={opt}>{opt}</option>
                          ))}
                        </select>
                      )}
                    </div>
                  ))}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
```

**Step 3: Update index export**

Update `web/src/components/templates/index.ts`:
```typescript
export { TemplateLibrary } from './TemplateLibrary';
export { TemplateEditor } from './TemplateEditor';
```

**Step 4: Verify TypeScript compiles**

Run: `cd web && npm run build`
Expected: Build succeeds

**Step 5: Commit**

```bash
git add web/src/components/templates/ web/src/api/client.ts
git commit -m "feat(frontend): add TemplateEditor component with live preview"
```

---

## Task 12: Integrate Templates into Main App

**Files:**
- Modify: `web/src/App.tsx`
- Modify: `web/src/components/index.ts`

**Step 1: Export template components from main index**

Add to `web/src/components/index.ts`:
```typescript
export { TemplateLibrary, TemplateEditor } from './templates';
```

**Step 2: Add templates route to App.tsx**

Update `web/src/App.tsx` to include template routes. Add to imports:
```typescript
import { TemplateLibrary, TemplateEditor } from './components';
```

Add state for template editing (in main App component):
```typescript
const [selectedTemplateId, setSelectedTemplateId] = useState<string | null>(null);
```

Add template view conditional (add in the main content area):
```typescript
{/* Template views */}
{location.pathname === '/templates' && !selectedTemplateId && (
  <TemplateLibrary onSelectTemplate={setSelectedTemplateId} />
)}
{location.pathname === '/templates' && selectedTemplateId && (
  <TemplateEditor
    templateId={selectedTemplateId}
    onBack={() => setSelectedTemplateId(null)}
  />
)}
```

Add navigation link to templates in the sidebar or header.

**Step 3: Verify the app compiles and runs**

Run: `cd web && npm run build`
Expected: Build succeeds

**Step 4: Commit**

```bash
git add web/src/App.tsx web/src/components/index.ts
git commit -m "feat(frontend): integrate templates into main app"
```

---

## Task 13: Add Send to Project Feature

**Files:**
- Modify: `reimage/api/routes/templates.py`
- Modify: `tests/api/test_templates_api.py`

**Step 1: Write failing test for send-to-project endpoint**

Add to `tests/api/test_templates_api.py`:
```python
def test_send_to_project(tmp_path, monkeypatch):
    """Test sending rendered template to a project."""
    # Create a test project
    from reimage.storage.project import Project

    # Patch the projects directory
    monkeypatch.setattr("reimage.storage.project.PROJECTS_DIR", tmp_path)

    project = Project.create("test-project")

    response = client.post(
        "/templates/minimal-icon-text/to-project",
        json={
            "project_id": project.name,
            "filename": "logo.png",
            "customizations": {}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "logo.png" in data["path"]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_templates_api.py::test_send_to_project -v`
Expected: FAIL with 404

**Step 3: Add endpoint implementation**

Add to `reimage/api/routes/templates.py`:
```python
from reimage.storage.project import Project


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
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/api/test_templates_api.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add reimage/api/routes/templates.py tests/api/test_templates_api.py
git commit -m "feat(api): add send-to-project endpoint for templates"
```

---

## Task 14: Run Full Test Suite and Verify

**Step 1: Run all tests**

Run: `pytest tests/ -v --tb=short`
Expected: All tests pass

**Step 2: Run type checking (if mypy configured)**

Run: `cd /home/dprevatt/Projects/ReImage/.worktrees/initial-implementation && python -m mypy reimage/ --ignore-missing-imports` (optional)

**Step 3: Build frontend**

Run: `cd web && npm run build`
Expected: Build succeeds with no errors

**Step 4: Final commit if any fixes needed**

```bash
git status
# If clean, no action needed
```

---

## Summary

This plan implements the template system in 14 tasks:

1. **Tasks 1-7**: Backend core (dependencies, models, rendering, library)
2. **Task 8**: API endpoints
3. **Task 9**: Starter template content
4. **Tasks 10-12**: Frontend components and integration
5. **Task 13**: Send-to-project feature
6. **Task 14**: Final verification

Each task is atomic with specific files, tests, and commit points.
