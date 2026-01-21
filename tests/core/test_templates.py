"""Tests for template system."""
import pytest
from reimage.core.templates import CanvasConfig, Layer, EditableProperty, Template, TemplateLibrary, TemplateSummary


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


def test_template_customize_content():
    """Test customizing template content."""
    template = Template.load("minimal-icon-text")
    customized = template.customize({
        "company-name": {"content": "MyBrand"}
    })
    # Original should be unchanged
    assert template.layers[1].content == "Company"
    # Customized should have new content
    assert customized.layers[1].content == "MyBrand"


def test_template_customize_style():
    """Test customizing template style properties."""
    template = Template.load("minimal-icon-text")
    customized = template.customize({
        "company-name": {"fill": "#FF0000", "fontSize": 36}
    })
    # Original style unchanged
    assert template.layers[1].style["fill"] == "#1F2937"
    assert template.layers[1].style["fontSize"] == 48
    # Customized style updated
    assert customized.layers[1].style["fill"] == "#FF0000"
    assert customized.layers[1].style["fontSize"] == 36


def test_template_customize_visibility():
    """Test customizing layer visibility."""
    template = Template.load("minimal-icon-text")
    customized = template.customize({
        "icon": {"visible": False}
    })
    assert template.layers[0].visible is True
    assert customized.layers[0].visible is False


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


# TemplateLibrary Tests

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
