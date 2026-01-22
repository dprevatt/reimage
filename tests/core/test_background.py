from pathlib import Path
import pytest
from PIL import Image

from reimage.core.background import remove_background


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


def test_remove_background_returns_rgba(test_image_path, tmp_path):
    """Background removal returns image with alpha channel."""
    output = tmp_path / "output.png"

    result = remove_background(test_image_path, output)

    assert result.exists()
    img = Image.open(result)
    assert img.mode == "RGBA"


def test_remove_background_returns_confidence(test_image_path, tmp_path):
    """Background removal returns confidence score."""
    output = tmp_path / "output.png"

    result, confidence = remove_background(test_image_path, output, return_confidence=True)

    assert result.exists()
    assert 0.0 <= confidence <= 1.0


def test_remove_background_with_model(test_image_path, tmp_path):
    """Can specify which model to use."""
    output = tmp_path / "output.png"

    # u2net is the default, should work
    result = remove_background(test_image_path, output, model="u2net")

    assert result.exists()
