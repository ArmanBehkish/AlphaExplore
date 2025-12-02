"""Download command for fetching timeseries data."""

from pathlib import Path
from typing import Optional

import typer

from src.config.download import DownloadConfig
from src.config.timeseries import TIMESERIES_CONFIG
from src.data.downloader import download_timeseries
from src.utils.logger import logger

available_ts = TIMESERIES_CONFIG.get_all_timeseries_names()
timeseries_help = (
    f"Timeseries to download (space-separated inside quotes). Available: {', '.join(available_ts)}"
)


def download_data(
    timeseries: str = typer.Option(
        ...,
        "--timeseries",
        "-t",
        help=timeseries_help,
    ),
    period: Optional[str] = typer.Option(
        None,
        "--period",
        "-p",
        help="Period to download (e.g., '5y', '1y', '6mo')",
    ),
    start_date: Optional[str] = typer.Option(
        None,
        "--start-date",
        help="Start date in YYYY-MM-DD format",
    ),
    end_date: Optional[str] = typer.Option(
        None,
        "--end-date",
        help="End date in YYYY-MM-DD format (defaults to today)",
    ),
    interval: str = typer.Option(
        "1d",
        "--interval",
        "-i",
        help="Data interval: 1h, 1d, 1wk, 1mo",
    ),
    save_files: str = typer.Option(
        "yes",
        "--save-files",
        help="Save files to disk: yes or no",
    ),
):
    """Download timeseries data from configured sources.

    Examples:
        download-data --timeseries "Apple Microsoft" --period 5y
        download-data --timeseries Apple --start-date 2020-01-01 --interval 1wk
    """
    timeseries_list = timeseries.split()

    if save_files.lower() not in ["yes", "no"]:
        logger.error("--save-files must be 'yes' or 'no'")
        raise typer.Exit(code=1)

    save = save_files.lower() == "yes"

    if end_date and not start_date and not period:
        logger.error("Cannot provide only --end-date. Must provide --start-date or --period")
        raise typer.Exit(code=1)

    valid_intervals = ["1h", "1d", "1wk", "1mo"]
    if interval not in valid_intervals:
        logger.error(f"Invalid interval: {interval}. Must be one of {valid_intervals}")
        raise typer.Exit(code=1)

    available_timeseries = TIMESERIES_CONFIG.get_all_timeseries_names()
    invalid_names = [ts for ts in timeseries_list if ts not in available_timeseries]
    if invalid_names:
        logger.error(f"Invalid timeseries names: {invalid_names}")
        logger.info(f"Available timeseries: {available_timeseries}")
        raise typer.Exit(code=1)

    try:
        config = DownloadConfig(
            period=period,
            start_date=start_date,
            end_date=end_date,
            interval=interval,
        )
    except Exception as e:
        logger.error(f"Invalid configuration: {e}")
        raise typer.Exit(code=1)

    start, end = config.get_date_range()
    logger.info(f"Downloading {len(timeseries_list)} timeseries from {start} to {end}")
    logger.info(f"Interval: {interval}, Save files: {save}")

    by_source = {}
    for ts_name in timeseries_list:
        source_name, ts_info = TIMESERIES_CONFIG.get_timeseries_by_name(ts_name)
        if source_name not in by_source:
            by_source[source_name] = []
        by_source[source_name].append(ts_info)

    total_success = 0
    total_count = len(timeseries_list)

    for source_name, ts_list in by_source.items():
        logger.info(f"\nProcessing {len(ts_list)} timeseries from {source_name}...")

        try:
            results = download_timeseries(source_name, ts_list, config, save)

            for ts_name, filepath in results.items():
                if filepath:
                    if Path(filepath).exists():
                        logger.info(f"✓ {ts_name} saved to {filepath}")
                        total_success += 1
                    else:
                        logger.error(f"✗ {ts_name} failed - file not created")
                elif filepath is None and save:
                    logger.error(f"✗ {ts_name} failed to save")
                else:
                    logger.info(f"✓ {ts_name} downloaded (not saved)")
                    total_success += 1

        except Exception as e:
            logger.error(f"Failed to download from {source_name}: {e}")

    logger.info(f"\nCompleted: {total_success}/{total_count} timeseries downloaded successfully")

    if total_success < total_count:
        raise typer.Exit(code=1)
