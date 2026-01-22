from pathlib import Path
import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from reimage.api.main import app


client = TestClient(app)


def test_api_health():
    """API health endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_version():
    """API returns version."""
    response = client.get("/version")

    assert response.status_code == 200
    assert "version" in response.json()


def test_api_convert_image(tmp_path):
    """API converts uploaded image."""
    # Create test image
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/convert",
        files={"file": ("test.png", img_bytes, "image/png")},
        data={"format": "jpeg"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


def test_api_remove_background(tmp_path):
    """API removes background from image."""
    # Create test image
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/bg/remove",
        files={"file": ("test.png", img_bytes, "image/png")},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    # Verify result has alpha channel
    result = Image.open(io.BytesIO(response.content))
    assert result.mode == "RGBA"


def test_api_color_replace(tmp_path):
    """API replaces color in image."""
    # Create test image with red color
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/color/replace",
        files={"file": ("test.png", img_bytes, "image/png")},
        data={
            "from_color": "#FF0000",
            "to_color": "#0000FF",
        },
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    # Verify color was changed
    result = Image.open(io.BytesIO(response.content))
    pixel = result.getpixel((50, 50))
    assert pixel[2] == 255  # Blue channel should be 255


def test_api_color_grayscale(tmp_path):
    """API converts image to grayscale."""
    # Create test image with color
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/color/grayscale",
        files={"file": ("test.png", img_bytes, "image/png")},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    # Verify image is grayscale (R == G == B for any pixel)
    result = Image.open(io.BytesIO(response.content))
    # Convert to RGB to check pixel values
    result_rgb = result.convert("RGB")
    pixel = result_rgb.getpixel((50, 50))
    assert pixel[0] == pixel[1] == pixel[2]  # All channels equal in grayscale


def test_api_color_hue(tmp_path):
    """API shifts hue of image."""
    # Create test image with red color
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/color/hue",
        files={"file": ("test.png", img_bytes, "image/png")},
        data={"degrees": 120},  # Shift red towards green
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    # Verify hue was shifted (red should become more green/cyan)
    result = Image.open(io.BytesIO(response.content))
    pixel = result.convert("RGB").getpixel((50, 50))
    # After 120 degree shift, red should have shifted
    assert pixel != (255, 0, 0)  # Not pure red anymore


def test_api_vectorize(tmp_path):
    """API vectorizes image to SVG."""
    # Create test image
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/vectorize",
        files={"file": ("test.png", img_bytes, "image/png")},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"

    # Verify SVG content
    content = response.content.decode("utf-8")
    assert "<svg" in content
    assert "</svg>" in content


def test_api_project_create(tmp_path):
    """API creates project."""
    response = client.post(
        "/projects",
        json={"name": "test-project", "base_path": str(tmp_path)},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "test-project"
    assert (tmp_path / "test-project" / "project.json").exists()


def test_api_project_list(tmp_path):
    """API lists projects."""
    # Create some projects first
    from reimage.storage.project import Project
    Project.create("project-1", base_path=tmp_path)
    Project.create("project-2", base_path=tmp_path)

    response = client.get(f"/projects?base_path={tmp_path}")

    assert response.status_code == 200
    data = response.json()
    assert "project-1" in data["projects"]
    assert "project-2" in data["projects"]


def test_api_project_get(tmp_path):
    """API gets project details."""
    from reimage.storage.project import Project
    Project.create("my-project", base_path=tmp_path)

    response = client.get(f"/projects/my-project?base_path={tmp_path}")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "my-project"
    assert "created_at" in data


def test_api_project_upload_image(tmp_path):
    """API uploads image to project."""
    from reimage.storage.project import Project
    Project.create("my-project", base_path=tmp_path)

    # Create test image
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        f"/projects/my-project/images?base_path={tmp_path}",
        files={"file": ("test.png", img_bytes, "image/png")},
    )

    assert response.status_code == 200
    data = response.json()
    assert "path" in data
    assert Path(data["path"]).exists()
