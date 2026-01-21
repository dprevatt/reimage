from pathlib import Path
import pytest

from reimage.storage.project import Project


def test_create_project(tmp_path):
    """Create a new project."""
    projects_dir = tmp_path / "projects"

    project = Project.create("my-logo", base_path=projects_dir)

    assert project.name == "my-logo"
    assert project.path.exists()
    assert (project.path / "project.json").exists()


def test_project_add_image(tmp_path):
    """Add image to project."""
    from PIL import Image

    projects_dir = tmp_path / "projects"
    project = Project.create("my-logo", base_path=projects_dir)

    # Create test image
    img_path = tmp_path / "test.png"
    Image.new("RGB", (100, 100), "red").save(img_path)

    # Add to project
    added = project.add_image(img_path)

    assert added.exists()
    assert added.parent == project.originals_path
