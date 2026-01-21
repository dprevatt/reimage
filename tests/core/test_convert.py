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
