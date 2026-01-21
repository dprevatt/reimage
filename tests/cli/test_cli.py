from pathlib import Path
import pytest
from typer.testing import CliRunner

from reimage.cli.main import app


runner = CliRunner()


def test_cli_version():
    """CLI shows version."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


@pytest.fixture
def test_image(tmp_path):
    """Create a test image."""
    from PIL import Image
    img = Image.new("RGB", (100, 100), color="red")
    path = tmp_path / "input.png"
    img.save(path)
    return path


def test_cli_convert(test_image, tmp_path):
    """CLI converts image format."""
    output = tmp_path / "output.jpg"

    result = runner.invoke(app, [
        "convert",
        str(test_image),
        str(output),
    ])

    assert result.exit_code == 0
    assert output.exists()


def test_cli_bg_remove(test_image, tmp_path):
    """CLI removes background."""
    output = tmp_path / "output.png"

    result = runner.invoke(app, [
        "bg", "remove",
        str(test_image),
        str(output),
    ])

    assert result.exit_code == 0
    assert output.exists()

    from PIL import Image
    img = Image.open(output)
    assert img.mode == "RGBA"
