"""Abstract base class for all CSV loaders."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from src.exceptions import EmptyDataError, MissingColumnError


class BaseLoader(ABC):
    """Load a CSV file into a validated, cleaned DataFrame.

    Subclasses implement :meth:`load` for file-specific logic such as header
    detection or currency filtering.  The protected helpers here handle
    column validation and monetary string cleaning shared across loaders.
    """

    @abstractmethod
    def load(self, file_path: Path) -> pd.DataFrame:
        """Load *file_path* and return a cleaned, validated DataFrame.

        Args:
            file_path: Absolute path to the CSV file.

        Returns:
            A cleaned, validated pandas DataFrame.
        """

    def _validate_columns(
        self,
        dataframe: pd.DataFrame,
        required_columns: list[str],
        file_name: str,
    ) -> None:
        """Raise :class:`MissingColumnError` for the first absent column.

        Args:
            dataframe: The DataFrame to inspect.
            required_columns: Column names that must be present.
            file_name: Used in the exception message for traceability.
        """
        for column in required_columns:
            if column not in dataframe.columns:
                raise MissingColumnError(column, file_name)

    def _validate_not_empty(self, dataframe: pd.DataFrame, file_name: str) -> None:
        """Raise :class:`EmptyDataError` when *dataframe* has no rows.

        Args:
            dataframe: The DataFrame to check.
            file_name: Used in the exception message for traceability.
        """
        if dataframe.empty:
            raise EmptyDataError(file_name)

    def _clean_currency_column(self, series: pd.Series) -> pd.Series:
        """Strip dollar signs and commas, then coerce to float.

        Args:
            series: A Series whose values may contain '$' and ',' characters.

        Returns:
            A float-typed Series with monetary strings converted to numbers.
        """
        return (
            series.astype(str)
            .str.replace(r"[$,]", "", regex=True)
            .str.strip()
            .replace("", "0")
            .astype(float)
        )
