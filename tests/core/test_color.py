from pathlib import Path
import pytest
from PIL import Image

from reimage.core.color import replace_color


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
