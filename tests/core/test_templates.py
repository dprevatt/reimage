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
