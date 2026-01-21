"""ReImage CLI."""
import typer

from reimage import __version__
from reimage.cli.commands import convert, bg, color

app = typer.Typer(
    name="reimage",
    help="Image processing tool for logo creation and refinement.",
    no_args_is_help=True,
)

# Register commands
app.command()(convert.convert)
app.add_typer(bg.app, name="bg")
app.add_typer(color.app, name="color")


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
