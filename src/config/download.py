### Download configuration - runtime parameters for data download.

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class DownloadConfig(BaseModel):
    """Configuration for downloading data (user-specified at runtime)."""

    period: Optional[str] = Field(
        None, description="Relative period (e.g., '10y', '5y', '2y', '1y', '6mo')"
    )
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD), defaults to today")

    interval: str = Field("1d", description="Data interval (1h, 1d, 1wk, 1mo)")

    @field_validator("period")
    @classmethod
    def validate_period(cls, v: Optional[str]) -> Optional[str]:
        """Validate period."""
        if v is None:
            return v

        if not (v.endswith("y") or v.endswith("mo")):
            raise ValueError("Period must end with 'y' (years) or 'mo' (months)")

        num_part = v[:-2] if v.endswith("mo") else v[:-1]
        try:
            int(num_part)
        except ValueError:
            raise ValueError(f"Invalid period format: {v}")

        return v

    @field_validator("start_date", "end_date")
    @classmethod
    def validate_date_format(cls, v: Optional[str]) -> Optional[str]:
        """Validate date (YYYY-MM-DD)."""
        if v is None:
            return v

        try:
            date.fromisoformat(v)
        except ValueError:
            raise ValueError(f"Invalid date format: {v}. Use YYYY-MM-DD")

        return v

    def get_date_range(self) -> tuple[date, date]:
        """Calculate actual start and end dates based on config.

        Priority:
        1. If start_date provided, use it
        2. If period provided, calculate from end date
        3. Default: 5 year from end date

        Returns:
            Tuple of (start_date, end_date)
        """
        if self.end_date:
            end = date.fromisoformat(self.end_date)
        else:
            end = date.today()

        if self.start_date:
            start = date.fromisoformat(self.start_date)
        elif self.period:
            start = self._calculate_start_from_period(end, self.period)
        else:
            # Default: 5 year
            start = date(end.year - 5, end.month, end.day)

        return start, end

    def _calculate_start_from_period(self, end: date, period: str) -> date:
        """Calculate start date from period string.

        Args:
            end: End date
            period: Period string (e.g., '10y', '5y', '6mo')

        Returns:
            Calculated start date
        """
        if period.endswith("mo"):
            months = int(period[:-2])
            year_offset = months // 12
            month_offset = months % 12

            new_year = end.year - year_offset
            new_month = end.month - month_offset

            # Adjust month and year
            if new_month <= 0:
                new_month += 12
                new_year -= 1

            start = date(new_year, new_month, end.day)
        else:
            years = int(period[:-1])
            start = date(end.year - years, end.month, end.day)

        return start
