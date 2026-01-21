"""End-to-end integration tests."""
from pathlib import Path

import pytest
from PIL import Image

from reimage.storage.project import Project
from reimage.core.convert import convert_image
from reimage.core.background import remove_background
from reimage.core.color import replace_color, to_grayscale, shift_hue
from reimage.core.vectorize import vectorize_image


@pytest.fixture
def sample_image(tmp_path):
    """Create a sample image for testing."""
    # Create a simple image with distinct colors
    img = Image.new("RGB", (100, 100), "red")
    # Add some variety
    for x in range(50, 100):
        for y in range(50, 100):
            img.putpixel((x, y), (0, 0, 255))  # Blue quarter

    path = tmp_path / "sample.png"
    img.save(path)
    return path


def test_full_workflow(tmp_path, sample_image):
    """Test complete image processing workflow.

    This test simulates a real user workflow:
    1. Create a project
    2. Add an image
    3. Remove background
    4. Change colors
    5. Convert to grayscale
    6. Vectorize to SVG
    7. Verify all files exist
    """
    # Step 1: Create a project
    project = Project.create("logo-project", base_path=tmp_path)
    assert project.path.exists()
    assert (project.path / "project.json").exists()

    # Step 2: Add image to project
    added_image = project.add_image(sample_image)
    assert added_image.exists()
    assert added_image.parent == project.originals_path

    # Step 3: Remove background
    bg_removed = project.processed_path / "no_bg.png"
    result = remove_background(added_image, bg_removed)
    assert result.exists()
    img = Image.open(result)
    assert img.mode == "RGBA"  # Has alpha channel

    # Step 4: Replace color (red to green)
    color_replaced = project.processed_path / "color_replaced.png"
    result = replace_color(
        bg_removed, color_replaced,
        from_color="#FF0000",
        to_color="#00FF00",
        tolerance=30,
    )
    assert result.exists()

    # Step 5: Convert to grayscale
    grayscale = project.processed_path / "grayscale.png"
    result = to_grayscale(color_replaced, grayscale)
    assert result.exists()

    # Step 6: Vectorize to SVG
    vectorized = project.processed_path / "logo.svg"
    result = vectorize_image(grayscale, vectorized)
    assert result.exists()

    # Verify SVG content
    svg_content = vectorized.read_text()
    assert "<svg" in svg_content
    assert "</svg>" in svg_content

    # Step 7: Verify all files exist
    assert project.path.exists()
    assert len(project.list_images()) == 1
    assert bg_removed.exists()
    assert color_replaced.exists()
    assert grayscale.exists()
    assert vectorized.exists()


def test_format_conversion_pipeline(tmp_path, sample_image):
    """Test image format conversion pipeline."""
    # Convert PNG -> JPEG -> WebP -> PNG
    jpeg_out = tmp_path / "step1.jpg"
    webp_out = tmp_path / "step2.webp"
    png_out = tmp_path / "step3.png"

    # PNG to JPEG
    convert_image(sample_image, jpeg_out, quality=90)
    assert jpeg_out.exists()
    img = Image.open(jpeg_out)
    assert img.format == "JPEG"

    # JPEG to WebP
    convert_image(jpeg_out, webp_out, quality=85)
    assert webp_out.exists()
    img = Image.open(webp_out)
    assert img.format == "WEBP"

    # WebP to PNG
    convert_image(webp_out, png_out)
    assert png_out.exists()
    img = Image.open(png_out)
    assert img.format == "PNG"


def test_color_operations_pipeline(tmp_path, sample_image):
    """Test color manipulation pipeline."""
    # Apply multiple color operations in sequence

    # Step 1: Shift hue by 120 degrees
    hue_shifted = tmp_path / "hue_shifted.png"
    shift_hue(sample_image, hue_shifted, degrees=120)
    assert hue_shifted.exists()

    # Step 2: Replace a color
    color_replaced = tmp_path / "color_replaced.png"
    replace_color(
        hue_shifted, color_replaced,
        from_color="#00FF00",  # After hue shift
        to_color="#FFFFFF",
        tolerance=50,
    )
    assert color_replaced.exists()

    # Step 3: Convert to grayscale
    grayscale = tmp_path / "grayscale.png"
    to_grayscale(color_replaced, grayscale)
    assert grayscale.exists()

    # Verify final image is grayscale
    img = Image.open(grayscale).convert("RGB")
    pixel = img.getpixel((25, 25))
    assert pixel[0] == pixel[1] == pixel[2]  # R == G == B


def test_project_multi_image_workflow(tmp_path):
    """Test workflow with multiple images in a project."""
    # Create project
    project = Project.create("multi-image-project", base_path=tmp_path)

    # Create and add multiple images
    colors = ["red", "green", "blue"]
    for i, color in enumerate(colors):
        img = Image.new("RGB", (50, 50), color)
        img_path = tmp_path / f"image_{i}.png"
        img.save(img_path)
        project.add_image(img_path)

    # Verify all images were added
    images = project.list_images()
    assert len(images) == 3

    # Process each image
    for img_path in images:
        output = project.processed_path / f"processed_{img_path.name}"
        to_grayscale(img_path, output)
        assert output.exists()

    # Verify processed files
    processed = list(project.processed_path.glob("*.png"))
    assert len(processed) == 3
