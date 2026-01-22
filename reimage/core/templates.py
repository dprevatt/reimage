"""Template system for graphics generation."""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict, Any, List


def _get_templates_dir() -> Path:
    """Get the templates directory path."""
    return Path(__file__).parent.parent / "templates"


@dataclass
class CanvasConfig:
    """Canvas configuration for a template."""
    width: int
    height: int
    background: str = "#ffffff"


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

    def render_svg(self) -> str:
        """Render the template to an SVG string."""
        import svgwrite
        from xml.etree import ElementTree as ET

        # Register SVG namespace to avoid ns0 prefixes
        SVG_NS = "http://www.w3.org/2000/svg"
        ET.register_namespace("", SVG_NS)
        ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
        ET.register_namespace("ev", "http://www.w3.org/2001/xml-events")

        dwg = svgwrite.Drawing(
            size=(self.canvas.width, self.canvas.height),
            viewBox=f"0 0 {self.canvas.width} {self.canvas.height}",
        )

        # Add background
        if self.canvas.background != "transparent":
            dwg.add(dwg.rect(
                insert=(0, 0),
                size=(self.canvas.width, self.canvas.height),
                fill=self.canvas.background,
            ))

        # Collect SVG layers to inject later (svgwrite doesn't support raw SVG)
        svg_layers = []

        # Render layers
        for layer in self.layers:
            if not layer.visible:
                continue

            if layer.type == "svg":
                # Wrap SVG content in a group with position
                fill = "#000000"
                if layer.editable and "fill" in layer.editable:
                    fill = layer.editable["fill"].default

                # Parse and add the SVG content with fill applied
                svg_content = layer.content.replace("currentColor", fill)

                # Store for later injection into the final XML
                svg_layers.append({
                    "position": layer.position,
                    "content": svg_content,
                })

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

        # Get the base SVG and inject raw SVG layers
        root = ET.fromstring(dwg.tostring())

        # Insert SVG layers after background rect (index 2, after defs and rect)
        insert_index = 2
        for svg_layer in svg_layers:
            g = ET.Element(f"{{{SVG_NS}}}g", {
                "transform": f"translate({svg_layer['position']['x']}, {svg_layer['position']['y']})"
            })
            # Add namespace to the raw SVG content for proper parsing
            content = svg_layer["content"]
            if "xmlns" not in content:
                # Handle self-closing tags (/>) and regular tags (>)
                if "/>" in content:
                    content_with_ns = content.replace("/>", f' xmlns="{SVG_NS}"/>', 1)
                else:
                    content_with_ns = content.replace(">", f' xmlns="{SVG_NS}">', 1)
            else:
                content_with_ns = content
            g.append(ET.fromstring(content_with_ns))
            root.insert(insert_index, g)
            insert_index += 1

        # Return with XML declaration
        return '<?xml version="1.0" encoding="utf-8" ?>\n' + ET.tostring(root, encoding="unicode")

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
