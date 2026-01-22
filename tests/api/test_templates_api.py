"""Tests for templates API endpoints."""
import pytest
from fastapi.testclient import TestClient

from reimage.api.main import app

client = TestClient(app)


def test_list_templates():
    """Test listing all templates."""
    response = client.get("/templates")
    assert response.status_code == 200
    data = response.json()
    assert "templates" in data
    assert len(data["templates"]) >= 1


def test_list_categories():
    """Test listing template categories."""
    response = client.get("/templates/categories")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert "logos" in data["categories"]


def test_get_template():
    """Test getting a specific template."""
    response = client.get("/templates/minimal-icon-text")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "minimal-icon-text"
    assert "layers" in data


def test_get_template_not_found():
    """Test getting non-existent template."""
    response = client.get("/templates/nonexistent")
    assert response.status_code == 404


def test_render_template_png():
    """Test rendering template to PNG."""
    response = client.post(
        "/templates/minimal-icon-text/render",
        json={"format": "png", "customizations": {}}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"


def test_render_template_svg():
    """Test rendering template to SVG."""
    response = client.post(
        "/templates/minimal-icon-text/render",
        json={"format": "svg", "customizations": {}}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"


def test_render_template_with_customizations():
    """Test rendering with custom text."""
    response = client.post(
        "/templates/minimal-icon-text/render",
        json={
            "format": "svg",
            "customizations": {
                "company-name": {"content": "TestBrand"}
            }
        }
    )
    assert response.status_code == 200
    assert b"TestBrand" in response.content


def test_send_to_project(tmp_path, monkeypatch):
    """Test sending rendered template to a project."""
    from pathlib import Path
    from reimage.storage.project import Project

    # Create a test project
    project = Project.create("test-project", base_path=tmp_path)

    # Mock Project.load to use our test project
    original_load = Project.load

    def mock_load(name, base_path=None):
        return original_load(name, base_path=tmp_path)

    monkeypatch.setattr(Project, "load", mock_load)

    response = client.post(
        "/templates/minimal-icon-text/to-project",
        json={
            "project_id": project.name,
            "filename": "logo.png",
            "customizations": {}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "logo.png" in data["path"]

    # Verify file was actually created
    output_path = Path(data["path"])
    assert output_path.exists()
    assert output_path.stat().st_size > 0  # PNG has content
