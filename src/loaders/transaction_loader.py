"""Loader for the Amazon Custom Transaction CSV."""

from pathlib import Path

import pandas as pd

from src.config import TRANSACTION_HEADER_START, TRANSACTION_ORDER_TYPE
from src.loaders.base_loader import BaseLoader

REQUIRED_COLUMNS = [
    "type",
    "product sales",
    "selling fees",
    "fba fees",
    "promotional rebates",
    "quantity",
    "total",
]


class TransactionLoader(BaseLoader):
    """Load and clean the Custom Transaction CSV.

    The file begins with several metadata rows before the actual column header.
    This loader detects the header row (the first row whose first field is
    ``date/time``) and skips everything above it.  Only ``Order`` type rows
    are returned; all monetary columns are coerced to float at load time.
    """

    def load(self, file_path: Path) -> pd.DataFrame:
        """Load the transaction CSV at *file_path*.

        Args:
            file_path: Path to the Custom Transaction CSV file.

        Returns:
            Order-only DataFrame with numeric monetary columns.
        """
        file_name = file_path.name
        header_row_index = self._find_header_row(file_path)
        dataframe = pd.read_csv(file_path, skiprows=header_row_index, encoding="utf-8-sig")
        self._validate_not_empty(dataframe, file_name)
        self._validate_columns(dataframe, REQUIRED_COLUMNS, file_name)
        dataframe = dataframe[dataframe["type"] == TRANSACTION_ORDER_TYPE].copy()
        self._validate_not_empty(dataframe, file_name)
        monetary_columns = [
            "product sales",
            "selling fees",
            "fba fees",
            "promotional rebates",
            "total",
        ]
        for column in monetary_columns:
            dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce").fillna(0.0)
        dataframe["quantity"] = pd.to_numeric(dataframe["quantity"], errors="coerce").fillna(0)
        return dataframe.reset_index(drop=True)

    def _find_header_row(self, file_path: Path) -> int:
        """Return the zero-based line index of the actual column header row.

        The transaction file starts with documentation metadata.  The header
        row is the first line whose first CSV field (when stripped of quotes)
        equals the value defined by :data:`~ulili_intelligence.config.TRANSACTION_HEADER_START`.

        Args:
            file_path: Path to the transaction CSV file.

        Returns:
            Zero-based index of the header row to pass to ``skiprows``.
        """
        with file_path.open(encoding="utf-8-sig") as file_handle:
            for index, line in enumerate(file_handle):
                first_field = line.strip().strip('"').split('","')[0].lower()
                if first_field == TRANSACTION_HEADER_START:
                    return index
        return 0
