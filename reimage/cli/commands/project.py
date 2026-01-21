"""Project commands."""
from pathlib import Path
from typing import Optional

import typer

from reimage.storage.project import Project

app = typer.Typer(help="Project management.")


def get_base_path(base_path: Optional[Path]) -> Path:
    """Get projects base path."""
    if base_path:
        return base_path
    return Path.home() / ".reimage" / "projects"


@app.command()
def create(
    name: str = typer.Argument(..., help="Project name"),
    base_path: Optional[Path] = typer.Option(
        None, "--base-path",
        help="Base directory for projects",
    ),
):
    """Create a new project."""
    try:
        project = Project.create(name, base_path=get_base_path(base_path))
        typer.echo(f"Created project: {project.path}")
    except ValueError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command("list")
def list_projects(
    base_path: Optional[Path] = typer.Option(
        None, "--base-path",
        help="Base directory for projects",
    ),
):
    """List all projects."""
    base = get_base_path(base_path)

    if not base.exists():
        typer.echo("No projects found.")
        return

    projects = [d.name for d in base.iterdir() if d.is_dir()]

    if not projects:
        typer.echo("No projects found.")
        return

    for name in sorted(projects):
        typer.echo(name)
