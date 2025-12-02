"""Delete command for removing downloaded data files."""

from pathlib import Path
import typer
from src.utils.logger import logger


def delete_data(
    data_dir: str = typer.Option(
        "data/raw",
        "--data-dir",
        "-d",
        help="Directory to delete files from",
    ),
):
    """Delete all files in specified directory."""
    dir_path = Path(data_dir)

    if not dir_path.exists():
        logger.warning(f"Directory {dir_path} does not exist")
        return

    files = list(dir_path.glob("*"))

    if not files:
        logger.info("No files to delete")
        return

    for file_path in files:
        if file_path.is_file():
            file_path.unlink()
            logger.info(f"Deleted {file_path}")

    logger.info(f"Deleted {len(files)} file(s)")
