"""ReImage CLI."""
from pathlib import Path

import typer

from reimage import __version__
from reimage.cli.commands import convert, bg, color, project
from reimage.core.vectorize import vectorize_image

app = typer.Typer(
    name="reimage",
    help="Image processing tool for logo creation and refinement.",
    no_args_is_help=True,
)

# Register commands
app.command()(convert.convert)
app.add_typer(bg.app, name="bg")
app.add_typer(color.app, name="color")
app.add_typer(project.app, name="project")


@app.command()
def vectorize(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output SVG path"),
    colors: int = typer.Option(
        6, "--colors", "-c",
        help="Number of colors to preserve (1-8)",
    ),
):
    """Convert raster image to SVG vector format."""
    try:
        result = vectorize_image(input_path, output_path, color_precision=colors)
        typer.echo(f"Vectorized: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


def version_callback(value: bool):
    if value:
        print(f"reimage {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
):
    """ReImage - Image processing for logo creation."""
    pass
