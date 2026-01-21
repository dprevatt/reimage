from pathlib import Path
import pytest
from PIL import Image

from reimage.core.convert import convert_image


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


@pytest.fixture
def tmp_output(tmp_path):
    return tmp_path / "output.jpg"


def test_convert_png_to_jpg(test_image_path, tmp_output):
    """Convert PNG to JPG format."""
    result = convert_image(test_image_path, tmp_output)

    assert result.exists()
    assert result.suffix == ".jpg"

    img = Image.open(result)
    assert img.format == "JPEG"


def test_convert_with_quality(test_image_path, tmp_path):
    """Convert with custom quality setting."""
    output_high = tmp_path / "high.jpg"
    output_low = tmp_path / "low.jpg"

    convert_image(test_image_path, output_high, quality=95)
    convert_image(test_image_path, output_low, quality=10)

    # Higher quality should produce larger file
    assert output_high.stat().st_size > output_low.stat().st_size


def test_convert_to_webp(test_image_path, tmp_path):
    """Convert PNG to WebP format."""
    output = tmp_path / "output.webp"

    result = convert_image(test_image_path, output)

    assert result.exists()
    img = Image.open(result)
    assert img.format == "WEBP"


def test_convert_webp_with_quality(test_image_path, tmp_path):
    """WebP conversion accepts quality setting."""
    output = tmp_path / "output.webp"

    # Just verify quality parameter is accepted and produces valid output
    result = convert_image(test_image_path, output, quality=80)

    assert result.exists()
    img = Image.open(result)
    assert img.format == "WEBP"
