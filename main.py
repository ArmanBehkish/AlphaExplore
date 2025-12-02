import typer
from src.cli.commands.download import download_data
from src.cli.commands.delete import delete_data

app = typer.Typer()

app.command(name="download-data")(download_data)
app.command(name="delete-data")(delete_data)


@app.command()
def version():
    """Show version information."""
    typer.echo("AlphaExplore v0.1.0")


if __name__ == "__main__":
    app()
