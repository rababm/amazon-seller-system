"""Loader for the FBA Inventory CSV."""

from pathlib import Path

import pandas as pd

from src.loaders.base_loader import BaseLoader

REQUIRED_COLUMNS = [
    "available",
    "days-of-supply",
    "sell-through",
    "estimated-storage-cost-next-month",
]


class InventoryLoader(BaseLoader):
    """Load and clean the FBA Inventory health CSV.

    The file contains one data row per SKU.  All required columns are numeric
    and do not need monetary cleaning.
    """

    def load(self, file_path: Path) -> pd.DataFrame:
        """Load the FBA inventory CSV at *file_path*.

        Args:
            file_path: Path to the FBA_inventory CSV file.

        Returns:
            Cleaned DataFrame with numeric inventory columns.
        """
        file_name = file_path.name
        dataframe = pd.read_csv(file_path, encoding="utf-8-sig")
        self._validate_not_empty(dataframe, file_name)
        self._validate_columns(dataframe, REQUIRED_COLUMNS, file_name)
        for column in REQUIRED_COLUMNS:
            dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce").fillna(0.0)
        return dataframe
