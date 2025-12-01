### Timeseries configuration - defines available timeseries for download

from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class TimeseriesInfo(BaseModel):
    """A Timeserie"""

    name: str
    symbol: Optional[str] = Field(None, description="Symbol/ticker")
    description: Optional[str] = Field(None, description="Asset description")


class DataSourceConfig(BaseModel):
    """A Data Source"""

    source_name: str
    timeseries: List[TimeseriesInfo]


class TimeseriesConfig(BaseModel):
    """All available Timeseries"""

    sources: Dict[str, DataSourceConfig]

    def get_all_timeseries_names(self) -> List[str]:
        """Get list of all available timeseries names."""
        names = []
        for source in self.sources.values():
            names.extend([ts.name for ts in source.timeseries])
        return names

    def get_timeseries_by_name(self, name: str) -> tuple[str, TimeseriesInfo]:
        """Get timeseries info and its source by name.

        Returns:
            Tuple of (source_name, TimeseriesInfo)
        """
        for source_name, source in self.sources.items():
            for ts in source.timeseries:
                if ts.name == name:
                    return source_name, ts
        raise ValueError(f"Timeseries '{name}' not found in configuration")


# Manually Set
TIMESERIES_CONFIG = TimeseriesConfig(
    sources={
        "YF": DataSourceConfig(
            source_name="YF",
            timeseries=[
                TimeseriesInfo(name="Apple", symbol="AAPL", description="Apple Inc. stock price"),
                TimeseriesInfo(
                    name="Microsoft", symbol="MSFT", description="Microsoft Corporation stock price"
                ),
                TimeseriesInfo(
                    name="Google", symbol="GOOGL", description="Alphabet Inc. stock price"
                ),
                TimeseriesInfo(name="S&P500", symbol="^GSPC", description="S&P 500 Index"),
                TimeseriesInfo(
                    name="DowJones", symbol="^DJI", description="Dow Jones Industrial Average"
                ),
            ],
        ),
        "FR": DataSourceConfig(
            source_name="FR",
            timeseries=[
                TimeseriesInfo(name="gdp", symbol="GDP", description="US Gross Domestic Product"),
                TimeseriesInfo(
                    name="unemployment", symbol="UNRATE", description="US Unemployment Rate"
                ),
                TimeseriesInfo(
                    name="inflation", symbol="CPIAUCSL", description="Consumer Price Index"
                ),
            ],
        ),
    }
)
