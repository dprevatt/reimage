"""Template system for graphics generation."""
from dataclasses import dataclass


@dataclass
class CanvasConfig:
    """Canvas configuration for a template."""
    width: int
    height: int
    background: str = "#ffffff"
