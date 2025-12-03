### Timeseries configuration - defines available timeseries for download

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class TimeseriesInfo(BaseModel):
    """A Timeserie"""

    name: str
    symbol: Optional[str] = Field(None, description="Symbol/ticker")
    description: Optional[str] = Field(None, description="Asset description")
    frequency: str = Field(
        "daily", description="Data frequency (daily, weekly, monthly, quarterly, annual)"
    )


class TimeseriesConfig(BaseModel):
    """All available Timeseries grouped by source."""

    sources: Dict[str, List[TimeseriesInfo]]

    def get_all_timeseries_names(self) -> List[str]:
        """Get list of all available timeseries names."""
        names = []
        for timeseries_list in self.sources.values():
            names.extend([ts.name for ts in timeseries_list])
        return names

    def get_timeseries_by_name(self, name: str) -> tuple[str, TimeseriesInfo]:
        """Get timeseries info and its source by name.

        Returns:
            Tuple of (source_name, TimeseriesInfo)
        """
        for source_name, timeseries_list in self.sources.items():
            for ts in timeseries_list:
                if ts.name == name:
                    return source_name, ts
        raise ValueError(f"Timeseries '{name}' not found in configuration")


# List of TS Options to use from is defined internally
TIMESERIES_CONFIG = TimeseriesConfig(
    sources={
        "YF": [
            TimeseriesInfo(
                name="Apple", symbol="AAPL", description="Apple Inc. stock price", frequency="daily"
            ),
            TimeseriesInfo(
                name="Microsoft",
                symbol="MSFT",
                description="Microsoft Corporation stock price",
                frequency="daily",
            ),
            TimeseriesInfo(
                name="Google",
                symbol="GOOGL",
                description="Alphabet Inc. stock price",
                frequency="daily",
            ),
            TimeseriesInfo(
                name="S&P500", symbol="^GSPC", description="S&P 500 Index", frequency="daily"
            ),
            TimeseriesInfo(
                name="DowJones",
                symbol="^DJI",
                description="Dow Jones Industrial Average",
                frequency="daily",
            ),
        ],
        "FR": [
            TimeseriesInfo(
                name="GDP",
                symbol="GDP",
                description="US Gross Domestic Product",
                frequency="quarterly",
            ),
            TimeseriesInfo(
                name="Treasury10Y",
                symbol="DGS10",
                description="10-Year Treasury Constant Maturity Rate",
                frequency="daily",
            ),
            TimeseriesInfo(
                name="Treasury2Y",
                symbol="DGS2",
                description="2-Year Treasury Constant Maturity Rate",
                frequency="daily",
            ),
            TimeseriesInfo(
                name="Unemployment",
                symbol="UNRATE",
                description="US Unemployment Rate",
                frequency="monthly",
            ),
            TimeseriesInfo(
                name="CPI",
                symbol="CPIAUCSL",
                description="Consumer Price Index for All Urban Consumers",
                frequency="monthly",
            ),
            TimeseriesInfo(
                name="FedFunds",
                symbol="FEDFUNDS",
                description="Federal Funds Effective Rate",
                frequency="monthly",
            ),
        ],
    }
)
