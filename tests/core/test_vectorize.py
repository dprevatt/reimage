from pathlib import Path
import pytest

from reimage.core.vectorize import vectorize_image


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


def test_vectorize_to_svg(test_image_path, tmp_path):
    """Vectorize PNG to SVG."""
    output = tmp_path / "output.svg"

    result = vectorize_image(test_image_path, output)

    assert result.exists()
    assert result.suffix == ".svg"

    content = result.read_text()
    assert "<svg" in content
    assert "</svg>" in content
