"""Template system for graphics generation."""
from dataclasses import dataclass
from typing import Optional, Dict, Any, List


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
