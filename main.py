import typer
from src.utils.logger import logger

app = typer.Typer()


@app.command()
def run_pipeline(name: str, number: int):
    print(f"Pipeline is running with arguments: {name} and {number}")
    logger.info("This is the pipeline with logger!")


def main():
    print("Hello from alphaexplore!")


if __name__ == "__main__":
    app()
