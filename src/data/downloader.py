### Data downloader module

import os
from datetime import date
from pathlib import Path
from typing import Optional

import pandas as pd
import yfinance as yf
from dotenv import load_dotenv
from fredapi import Fred

from src.config.download import DownloadConfig
from src.config.timeseries import TimeseriesInfo
from src.utils.logger import logger

load_dotenv()


class DataSourceConfig:
    """Configuration for data sources including API keys."""

    def __init__(self) -> None:
        self.yf_url = os.getenv("YF_URL")
        self.yf_api_key = os.getenv("YF_API_KEY")
        self.fr_url = os.getenv("FR_URL")
        self.fr_api_key = os.getenv("FR_API_KEY")
        self.output_dir = Path("data/raw")


def download_timeseries(
    source_name: str,
    timeseries_info: TimeseriesInfo | list[TimeseriesInfo],
    config: DownloadConfig,
    save_file: bool = True,
) -> Optional[str] | dict[str, Optional[str]]:
    """Download single or multiple timeseries from a source.

    Args:
        source_name: Source identifier (YF, FR)
        timeseries_info: Single or list of timeseries information
        config: Download configuration (dates)
        save_file: Whether to save to disk

    Returns:
        Filepath if single saved, dict of filepaths if multiple, None if not saved

    Raises:
        ValueError: If download fails or source is not supported
    """
    source_config = DataSourceConfig()
    start, end = config.get_date_range()

    is_multiple = isinstance(timeseries_info, list)

    if is_multiple:
        ts_list = timeseries_info
    else:
        ts_list = [timeseries_info]

    if source_name == "YF":
        symbols = [ts.symbol for ts in ts_list]
        data = _download_yf(symbols, start, end)

        results = {}

        if len(symbols) == 1:
            ts_info = ts_list[0]
            processed_data = data.stack()
            processed_data.set_index(processed_data.index.get_level_values(0), inplace=True)

            if save_file:
                filepath = _save_timeseries(processed_data, ts_info.name, source_config.output_dir)
                results[ts_info.name] = str(filepath)
            else:
                results[ts_info.name] = None
        else:
            for ts_info in ts_list:
                # get the symbol data out of multilevel columns
                ticker_data = data.xs(ts_info.symbol, level="Ticker", axis=1)
                if save_file:
                    filepath = _save_timeseries(ticker_data, ts_info.name, source_config.output_dir)
                    results[ts_info.name] = str(filepath)
                else:
                    results[ts_info.name] = None

        return results if is_multiple else results[ts_list[0].name]

    elif source_name == "FR":
        symbols = [ts.symbol for ts in ts_list]
        data_dict = _download_fr(symbols, start, end, source_config.fr_api_key)

        results = {}
        for ts_info in ts_list:
            df = data_dict[ts_info.symbol]

            if save_file:
                filepath = _save_timeseries(df, ts_info.name, source_config.output_dir)
                results[ts_info.name] = str(filepath)
            else:
                results[ts_info.name] = None

        return results if is_multiple else results[ts_list[0].name]

    else:
        raise ValueError(f"Unsupported data source: {source_name}")


def _download_yf(symbols: str | list[str], start: date, end: date) -> pd.DataFrame:
    logger.info(f"Downloading Data from YF...")

    data = yf.download(symbols, start=start, end=end)

    if data.empty:
        raise ValueError(f"No data returned for {symbols}")

    logger.info(f"Downloaded {len(data)} rows")
    return data


def _download_fr(
    symbols: str | list[str], start: date, end: date, api_key: str
) -> dict[str, pd.DataFrame]:
    if not api_key:
        raise ValueError("FRED API key not found. Set FR_API_KEY in .env file")

    logger.info(f"Downloading FRED data...")

    fred = Fred(api_key=api_key)

    if isinstance(symbols, str):
        symbols = [symbols]

    results = {}
    for symbol in symbols:
        try:
            series_data = fred.get_series(symbol, observation_start=start, observation_end=end)
            if series_data.empty:
                raise ValueError(f"No data returned for {symbol}")
            # Convert Series to DataFrame with symbol as column name
            df = series_data.to_frame(name=symbol)
            results[symbol] = df
            logger.info(f"Downloaded {len(df)} rows for {symbol}")
        except Exception as e:
            raise ValueError(f"Failed to download {symbol} from FRED: {e}")

    return results


def _save_timeseries(data: pd.DataFrame, ts_name: str, output_dir: Path) -> Path:
    """Save downloaded timeseries to file.

    Args:
        data: DataFrame to save
        ts_name: Name of the timeseries (used as filename)
        output_dir: Directory to save files

    Returns:
        Path to saved file
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    filepath = output_dir / f"{ts_name}.csv"
    data.to_csv(filepath, index=True)

    logger.info(f"Saved to: {filepath}")
    return filepath
