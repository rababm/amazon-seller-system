"""Loader for the Amazon Business Report CSV."""

from pathlib import Path

import pandas as pd

from src.loaders.base_loader import BaseLoader

REQUIRED_COLUMNS = [
    "(Parent) ASIN",
    "(Child) ASIN",
    "Sessions – Total",
    "Page views – Total",
    "Units ordered",
    "Ordered Product Sales",
]


class BusinessLoader(BaseLoader):
    """Load and clean the Business Report CSV.

    The file has one data row per ASIN with session, page-view, unit, and
    revenue figures.  Numeric columns that contain commas or dollar signs are
    cleaned at load time so that downstream analyzers receive pure floats.
    """

    def load(self, file_path: Path) -> pd.DataFrame:
        """Load the business report CSV at *file_path*.

        Args:
            file_path: Path to the BusinessReport CSV file.

        Returns:
            Cleaned DataFrame with numeric columns ready for analysis.
        """
        file_name = file_path.name
        dataframe = pd.read_csv(file_path, encoding="utf-8-sig", thousands=",")
        self._validate_not_empty(dataframe, file_name)
        self._validate_columns(dataframe, REQUIRED_COLUMNS, file_name)
        dataframe["Ordered Product Sales"] = self._clean_currency_column(
            dataframe["Ordered Product Sales"]
        )
        dataframe["Sessions – Total"] = (
            dataframe["Sessions – Total"]
            .astype(str)
            .str.replace(",", "")
            .astype(float)
        )
        dataframe["Page views – Total"] = (
            dataframe["Page views – Total"]
            .astype(str)
            .str.replace(",", "")
            .astype(float)
        )
        dataframe["Units ordered"] = pd.to_numeric(
            dataframe["Units ordered"], errors="coerce"
        ).fillna(0)
        return dataframe
