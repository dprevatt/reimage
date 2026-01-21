"""Convert command."""
from pathlib import Path
from typing import Optional

import typer

from reimage.core.convert import convert_image

app = typer.Typer(help="Convert images between formats.")


@app.command()
def convert(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    quality: Optional[int] = typer.Option(
        None, "--quality", "-q",
        help="Quality for lossy formats (1-100)",
    ),
):
    """Convert an image to a different format."""
    try:
        result = convert_image(input_path, output_path, quality=quality)
        typer.echo(f"Converted: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
