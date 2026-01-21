from pathlib import Path
import pytest
from PIL import Image

from reimage.core.color import replace_color, to_grayscale, shift_hue


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


def test_replace_color_exact(test_image_path, tmp_path):
    """Replace exact color in image."""
    output = tmp_path / "output.png"

    # Replace red with blue
    result = replace_color(
        test_image_path,
        output,
        from_color="#FF0000",
        to_color="#0000FF",
    )

    assert result.exists()
    img = Image.open(result)
    # Check that a pixel is now blue
    pixel = img.getpixel((50, 50))
    assert pixel[0] == 0  # R
    assert pixel[2] == 255  # B


@pytest.fixture
def gradient_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red_gradient.png"


def test_replace_color_with_tolerance(gradient_image_path, tmp_path):
    """Replace colors within tolerance range."""
    output = tmp_path / "output.png"

    # Replace red shades (tolerance of 30) with blue
    result = replace_color(
        gradient_image_path,
        output,
        from_color="#FF0000",
        to_color="#0000FF",
        tolerance=30,
    )

    img = Image.open(result)
    # Right side of gradient (255 red) should be blue now
    pixel = img.getpixel((99, 50))
    assert pixel[2] == 255  # B should be 255


def test_to_grayscale(test_image_path, tmp_path):
    """Convert image to grayscale."""
    output = tmp_path / "output.png"

    result = to_grayscale(test_image_path, output)

    assert result.exists()
    img = Image.open(result)
    # Check that R, G, B are equal (grayscale)
    pixel = img.getpixel((50, 50))
    assert pixel[0] == pixel[1] == pixel[2]


def test_shift_hue(test_image_path, tmp_path):
    """Shift hue of image."""
    output = tmp_path / "output.png"

    # Shift hue by 120 degrees (red -> green)
    result = shift_hue(test_image_path, output, degrees=120)

    assert result.exists()
    img = Image.open(result)
    pixel = img.getpixel((50, 50))
    # Red shifted by 120 degrees should be greenish
    assert pixel[1] > pixel[0]  # G > R
