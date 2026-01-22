"""Color commands."""
from pathlib import Path

import typer

from reimage.core.color import replace_color, to_grayscale, shift_hue

app = typer.Typer(help="Color operations.")


@app.command()
def replace(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    from_color: str = typer.Option(
        ..., "--from", "-f",
        help="Color to replace (hex, e.g., #FF0000)",
    ),
    to_color: str = typer.Option(
        ..., "--to", "-t",
        help="Replacement color (hex)",
    ),
    tolerance: int = typer.Option(
        0, "--tolerance",
        help="Color matching tolerance (0-255)",
    ),
):
    """Replace a color in an image."""
    try:
        result = replace_color(
            input_path, output_path,
            from_color=from_color, to_color=to_color,
            tolerance=tolerance,
        )
        typer.echo(f"Replaced color: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def grayscale(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
):
    """Convert image to grayscale."""
    try:
        result = to_grayscale(input_path, output_path)
        typer.echo(f"Converted to grayscale: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def hue(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    degrees: float = typer.Option(
        ..., "--degrees", "-d",
        help="Hue shift in degrees (0-360)",
    ),
):
    """Shift the hue of an image."""
    try:
        result = shift_hue(input_path, output_path, degrees=degrees)
        typer.echo(f"Shifted hue: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
