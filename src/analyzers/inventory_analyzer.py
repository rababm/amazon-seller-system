"""Analyzer for FBA inventory health metrics."""

import pandas as pd

from src.analyzers.base_analyzer import BaseAnalyzer
from src.config import (
    INVENTORY_HEALTHY_MAX_DAYS,
    INVENTORY_RESTOCK_SOON_DAYS,
    INVENTORY_RESTOCK_URGENT_DAYS,
)
from src.exceptions import InsufficientDataError
from src.models.insights import InventoryInsights


class InventoryAnalyzer(BaseAnalyzer):
    """Compute FBA inventory health metrics and assign a health flag.

    Reads ``available``, ``days-of-supply``, ``sell-through``, and
    ``estimated-storage-cost-next-month`` from the inventory DataFrame.
    """

    def analyze(self, dataframe: pd.DataFrame) -> InventoryInsights:
        """Compute inventory metrics for the first (and typically only) SKU row.

        Args:
            dataframe: Cleaned FBA inventory DataFrame.

        Returns:
            :class:`~ulili_intelligence.models.insights.InventoryInsights`.

        Raises:
            InsufficientDataError: When the DataFrame is empty.
        """
        if dataframe.empty:
            raise InsufficientDataError("inventory DataFrame is empty")
        row = dataframe.iloc[0]
        days_of_supply = float(row["days-of-supply"])
        return InventoryInsights(
            available_units=int(row["available"]),
            days_of_supply=days_of_supply,
            sell_through_rate=float(row["sell-through"]),
            estimated_storage_cost_next_month=float(row["estimated-storage-cost-next-month"]),
            health_flag=self._health_flag(days_of_supply),
        )

    def _health_flag(self, days_of_supply: float) -> str:
        """Return the inventory health flag for *days_of_supply*.

        Args:
            days_of_supply: Projected days remaining at current sales velocity.

        Returns:
            ``"restock_urgent"``, ``"restock_soon"``, ``"healthy"``, or
            ``"overstock_risk"``.
        """
        if days_of_supply < INVENTORY_RESTOCK_URGENT_DAYS:
            return "restock_urgent"
        if days_of_supply <= INVENTORY_RESTOCK_SOON_DAYS:
            return "restock_soon"
        if days_of_supply <= INVENTORY_HEALTHY_MAX_DAYS:
            return "healthy"
        return "overstock_risk"
