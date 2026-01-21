"""Background commands."""
from pathlib import Path

import typer

from reimage.core.background import remove_background, SUPPORTED_MODELS

app = typer.Typer(help="Background operations.")


@app.command()
def remove(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    model: str = typer.Option(
        "u2net", "--model", "-m",
        help=f"Model to use: {', '.join(SUPPORTED_MODELS)}",
    ),
    show_confidence: bool = typer.Option(
        False, "--confidence", "-c",
        help="Show confidence score",
    ),
):
    """Remove background from an image."""
    try:
        if show_confidence:
            result, confidence = remove_background(
                input_path, output_path, model=model, return_confidence=True
            )
            typer.echo(f"Removed background: {result}")
            typer.echo(f"Confidence: {confidence:.1%}")
        else:
            result = remove_background(input_path, output_path, model=model)
            typer.echo(f"Removed background: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
