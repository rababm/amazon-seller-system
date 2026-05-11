"""Loader for the Amazon Sponsored Products Placement CSV."""

import logging
from pathlib import Path

import pandas as pd

from src.config import CURRENCY_COLUMN, EXPECTED_CURRENCY
from src.loaders.base_loader import BaseLoader

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "Budget currency",
    "Placement Name",
    "Placement classification",
    "Impressions",
    "Clicks",
    "Total cost",
    "Purchases",
    "Sales",
    "ROAS",
]


class PlacementLoader(BaseLoader):
    """Load and clean the Placement performance CSV.

    Retains only CAD rows; logs a warning for every skipped USD row.  All
    numeric columns are coerced to float at load time.  Empty or missing
    placement classification values are preserved as-is for the analyzer to
    handle.
    """

    def load(self, file_path: Path) -> pd.DataFrame:
        """Load the placement CSV at *file_path*.

        Args:
            file_path: Path to the Placement CSV file.

        Returns:
            CAD-only DataFrame with numeric columns ready for analysis.
        """
        file_name = file_path.name
        dataframe = pd.read_csv(file_path, encoding="utf-8-sig")
        self._validate_not_empty(dataframe, file_name)
        self._validate_columns(dataframe, REQUIRED_COLUMNS, file_name)
        dataframe = self._filter_currency(dataframe, file_name)
        self._validate_not_empty(dataframe, file_name)
        numeric_columns = ["Impressions", "Clicks", "Total cost", "Purchases", "Sales", "ROAS"]
        for column in numeric_columns:
            dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce").fillna(0.0)
        dataframe["Placement classification"] = (
            dataframe["Placement classification"].fillna("").astype(str)
        )
        return dataframe.reset_index(drop=True)

    def _filter_currency(self, dataframe: pd.DataFrame, file_name: str) -> pd.DataFrame:
        """Keep only CAD rows, logging a warning for each non-CAD row dropped.

        Args:
            dataframe: The full loaded DataFrame.
            file_name: Used in warning messages.

        Returns:
            DataFrame containing only CAD rows.
        """
        mask = dataframe[CURRENCY_COLUMN] == EXPECTED_CURRENCY
        skipped = dataframe[~mask]
        for _, row in skipped.iterrows():
            logger.warning(
                "Skipping %s row in '%s': currency='%s'",
                row[CURRENCY_COLUMN],
                file_name,
                row[CURRENCY_COLUMN],
            )
        return dataframe[mask].copy()
