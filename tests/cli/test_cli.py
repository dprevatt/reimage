from typer.testing import CliRunner

from reimage.cli.main import app


runner = CliRunner()


def test_cli_version():
    """CLI shows version."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout
