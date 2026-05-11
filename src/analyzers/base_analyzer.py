"""Abstract base class for all analyzers."""

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class BaseAnalyzer(ABC):
    """Transform a cleaned DataFrame into a typed insights dataclass.

    Each subclass implements :meth:`analyze` to perform metric computation for
    one domain (traffic, ads, inventory, or financials) and return the
    corresponding dataclass.
    """

    @abstractmethod
    def analyze(self, dataframe: pd.DataFrame) -> Any:
        """Compute domain metrics from *dataframe* and return an insights dataclass.

        Args:
            dataframe: Cleaned DataFrame from the corresponding loader.

        Returns:
            A typed dataclass holding the computed metrics.
        """
