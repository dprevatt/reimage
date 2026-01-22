"""Project storage management."""
import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional


@dataclass
class Project:
    """A ReImage project containing images and metadata."""

    name: str
    path: Path
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    palette_id: Optional[str] = None

    @property
    def originals_path(self) -> Path:
        return self.path / "originals"

    @property
    def processed_path(self) -> Path:
        return self.path / "processed"

    @property
    def history_path(self) -> Path:
        return self.path / "history"

    @property
    def metadata_path(self) -> Path:
        return self.path / "project.json"

    @classmethod
    def create(cls, name: str, base_path: Optional[Path] = None) -> "Project":
        """Create a new project.

        Args:
            name: Project name
            base_path: Base directory for projects (default: ~/.reimage/projects)

        Returns:
            New Project instance
        """
        if base_path is None:
            base_path = Path.home() / ".reimage" / "projects"

        base_path = Path(base_path)
        project_path = base_path / name

        if project_path.exists():
            raise ValueError(f"Project already exists: {name}")

        # Create directory structure
        project_path.mkdir(parents=True)
        (project_path / "originals").mkdir()
        (project_path / "processed").mkdir()
        (project_path / "history").mkdir()

        project = cls(name=name, path=project_path)
        project._save_metadata()

        return project

    @classmethod
    def load(cls, name: str, base_path: Optional[Path] = None) -> "Project":
        """Load an existing project.

        Args:
            name: Project name
            base_path: Base directory for projects

        Returns:
            Project instance
        """
        if base_path is None:
            base_path = Path.home() / ".reimage" / "projects"

        project_path = Path(base_path) / name
        metadata_path = project_path / "project.json"

        if not metadata_path.exists():
            raise ValueError(f"Project not found: {name}")

        with open(metadata_path) as f:
            data = json.load(f)

        return cls(
            name=data["name"],
            path=project_path,
            created_at=data["created_at"],
            palette_id=data.get("palette_id"),
        )

    def add_image(self, source_path: Path) -> Path:
        """Add an image to the project.

        Args:
            source_path: Path to source image

        Returns:
            Path to image in project
        """
        source_path = Path(source_path)
        dest_path = self.originals_path / source_path.name

        # Handle duplicate names
        if dest_path.exists():
            stem = source_path.stem
            suffix = source_path.suffix
            counter = 1
            while dest_path.exists():
                dest_path = self.originals_path / f"{stem}_{counter}{suffix}"
                counter += 1

        shutil.copy2(source_path, dest_path)
        return dest_path

    def list_images(self) -> List[Path]:
        """List all original images in project."""
        return list(self.originals_path.glob("*"))

    def _save_metadata(self):
        """Save project metadata to disk."""
        data = {
            "name": self.name,
            "created_at": self.created_at,
            "palette_id": self.palette_id,
        }
        with open(self.metadata_path, "w") as f:
            json.dump(data, f, indent=2)
