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
