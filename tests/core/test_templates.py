"""Tests for template system."""
import pytest
from reimage.core.templates import CanvasConfig, Layer, EditableProperty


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
